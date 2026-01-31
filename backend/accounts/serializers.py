"""Accounts app serializers"""
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'avatar', 'bio', 'date_joined', 'is_active', 'is_superuser')
        read_only_fields = ('id', 'date_joined')

class UserRegistrationSerializer(serializers.ModelSerializer):
    """用户注册序列化器（密码由系统生成并发送到邮箱）"""
    
    class Meta:
        model = User
        fields = ('username', 'email')
        extra_kwargs = {
            'username': {
                'error_messages': {
                    'unique': '该用户名已被注册'
                }
            },
            'email': {
                'error_messages': {
                    'unique': '该邮箱已被注册'
                }
            }
        }
    
    def validate_username(self, value):
        """验证用户名是否已被使用"""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("该用户名已被注册")
        return value
    
    def validate_email(self, value):
        """验证邮箱是否已被使用"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value

class UserUpdateSerializer(serializers.ModelSerializer):
    """用户更新序列化器"""
    class Meta:
        model = User
        fields = ('email', 'avatar', 'bio')


class AdminUserSerializer(serializers.ModelSerializer):
    """管理员用户序列化器"""
    class Meta:
        model = User
        fields = (
            'id', 'username', 'email', 'is_active', 'is_staff', 'is_superuser',
            'avatar', 'bio', 'date_joined'
        )
        read_only_fields = ('id', 'date_joined')


class AdminUserCreateSerializer(serializers.ModelSerializer):
    """管理员创建用户序列化器"""
    class Meta:
        model = User
        fields = ('username', 'email')

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("该用户名已被注册")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value
