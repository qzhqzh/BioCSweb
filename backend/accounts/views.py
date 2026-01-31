"""Accounts app views"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model, authenticate
from django.db.models import Q
from .serializers import (
    UserSerializer, 
    UserRegistrationSerializer,
    UserUpdateSerializer,
    AdminUserSerializer,
    AdminUserCreateSerializer
)
from .emails import (
    generate_random_password,
    send_registration_email,
    send_registration_confirmation_email,
    send_password_reset_email,
    send_password_change_notification
)

User = get_user_model()

class CustomTokenObtainPairView(TokenObtainPairView):
    """自定义登录视图，返回用户信息和 token"""
    permission_classes = (AllowAny,)
    
    def post(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')
        
        # 先尝试用用户名认证
        user = authenticate(username=username, password=password)
        
        # 如果失败，尝试用邮箱认证
        if user is None:
            try:
                user_obj = User.objects.get(email=username)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        
        if user is None:
            return Response(
                {'error': '用户名或密码错误'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_200_OK)

class RegisterView(generics.CreateAPIView):
    """用户注册"""
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserRegistrationSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            # 构造用户友好的错误消息
            errors = serializer.errors
            
            # 提取第一个错误字段的错误信息
            error_message = None
            if 'email' in errors:
                error_msg = errors['email'][0] if isinstance(errors['email'], list) else errors['email']
                # 映射 Django 默认错误消息到中文
                if '具有' in str(error_msg) and '已存在' in str(error_msg):
                    error_message = '该邮箱已被注册'
                else:
                    error_message = str(error_msg)
            elif 'username' in errors:
                error_msg = errors['username'][0] if isinstance(errors['username'], list) else errors['username']
                # 映射 Django 默认错误消息到中文
                if '已存在一位使用该名字的用户' in str(error_msg):
                    error_message = '该用户名已被注册'
                else:
                    error_message = str(error_msg)
            else:
                error_message = '注册失败，请检查输入的信息'
            
            return Response(
                {'error': error_message, 'details': errors},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 生成随机密码
        random_password = generate_random_password()
        
        # 创建用户（使用随机密码）
        user = User.objects.create_user(
            username=serializer.validated_data['username'],
            email=serializer.validated_data['email'],
            password=random_password
        )
        
        # 发送注册邮件（包含初始密码）
        email_sent = send_registration_email(user, random_password)
        
        # 发送注册成功确认邮件
        send_registration_confirmation_email(user)
        
        # 生成 JWT tokens
        refresh = RefreshToken.for_user(user)
        
        response_data = {
            'user': UserSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            },
            'message': '注册成功！初始密码已发送到您的邮箱，请查收。' if email_sent else '注册成功！但邮件发送失败，请联系管理员获取初始密码。'
        }
        
        return Response(response_data, status=status.HTTP_201_CREATED)

class UserProfileView(generics.RetrieveUpdateAPIView):
    """获取和更新用户信息"""
    serializer_class = UserSerializer
    permission_classes = (IsAuthenticated,)
    
    def get_object(self):
        return self.request.user
    
    def get_serializer_class(self):
        if self.request.method == 'PUT' or self.request.method == 'PATCH':
            return UserUpdateSerializer
        return UserSerializer


class AdminUserListCreateView(generics.ListCreateAPIView):
    """管理员用户列表与创建"""
    permission_classes = (IsAdminUser,)
    queryset = User.objects.all().order_by('-id')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return AdminUserCreateSerializer
        return AdminUserSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search) | Q(email__icontains=search)
            )
        return queryset

    def perform_create(self, serializer):
        random_password = generate_random_password()
        user = User.objects.create_user(
            username=serializer.validated_data['username'],
            email=serializer.validated_data['email'],
            password=random_password
        )
        send_registration_email(user, random_password)
        send_registration_confirmation_email(user)
        return user

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = self.perform_create(serializer)
        return Response(AdminUserSerializer(user).data, status=status.HTTP_201_CREATED)


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """管理员用户详情与更新"""
    permission_classes = (IsAdminUser,)
    queryset = User.objects.all()
    serializer_class = AdminUserSerializer


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_disable_user_view(request, user_id):
    """管理员禁用/启用用户"""
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

    is_active = request.data.get('is_active')
    if is_active is None:
        return Response({'error': '请提供 is_active 参数'}, status=status.HTTP_400_BAD_REQUEST)

    if isinstance(is_active, str):
        is_active = is_active.lower() in ('true', '1', 'yes')

    user.is_active = bool(is_active)
    user.save()
    return Response({'message': '用户状态已更新', 'is_active': user.is_active}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_reset_password_view(request, user_id):
    """管理员重置用户密码并发送邮件"""
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'error': '用户不存在'}, status=status.HTTP_404_NOT_FOUND)

    new_password = generate_random_password()
    user.set_password(new_password)
    user.save()

    email_sent = send_password_reset_email(user, new_password)
    if email_sent:
        return Response({'message': '新密码已发送到用户邮箱'}, status=status.HTTP_200_OK)
    return Response({'error': '邮件发送失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """用户登出"""
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            # 简单的登出，只需清除客户端的 token
            # 不需要服务端黑名单（除非配置了 simplejwt 的黑名单功能）
            pass
        return Response({'message': '登出成功'}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password_view(request):
    """重置密码（通过邮箱）"""
    email = request.data.get('email')
    
    if not email:
        return Response(
            {'error': '请提供邮箱地址'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        # 为了安全，不透露用户是否存在
        return Response(
            {'message': '如果该邮箱存在，重置密码邮件已发送'},
            status=status.HTTP_200_OK
        )
    
    # 生成新密码
    new_password = generate_random_password()
    user.set_password(new_password)
    user.save()
    
    # 发送密码重置邮件
    email_sent = send_password_reset_email(user, new_password)
    
    if email_sent:
        return Response(
            {'message': '新密码已发送到您的邮箱'},
            status=status.HTTP_200_OK
        )
    else:
        # 如果邮件发送失败，回滚密码
        return Response(
            {'error': '邮件发送失败，请稍后重试'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password_view(request):
    """修改密码"""
    old_password = request.data.get('old_password')
    new_password = request.data.get('new_password')
    
    if not old_password or not new_password:
        return Response(
            {'error': '请提供旧密码和新密码'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = request.user
    
    # 验证旧密码
    if not user.check_password(old_password):
        return Response(
            {'error': '旧密码不正确'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 验证新密码强度
    if len(new_password) < 8:
        return Response(
            {'error': '新密码长度至少为 8 个字符'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # 设置新密码
    user.set_password(new_password)
    user.save()
    
    # 发送密码修改通知
    send_password_change_notification(user)
    
    return Response(
        {'message': '密码修改成功'},
        status=status.HTTP_200_OK
    )
