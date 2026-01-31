"""Chat app views"""
import uuid
import requests
from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.conf import settings
from django.shortcuts import get_object_or_404
from .models import Conversation, Message, ResultFile, APIConfiguration
from .serializers import (
    ConversationSerializer,
    ConversationListSerializer,
    MessageSerializer,
    SendMessageSerializer,
    APIConfigurationSerializer
)

class ConversationViewSet(viewsets.ModelViewSet):
    """对话视图集"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ConversationListSerializer
        return ConversationSerializer
    
    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        # 生成唯一的 thread_id
        thread_id = f"{self.request.user.username}_{uuid.uuid4().hex[:8]}"
        serializer.save(user=self.request.user, thread_id=thread_id)
    
    @action(detail=True, methods=['post'])
    def update_title(self, request, pk=None):
        """更新对话标题"""
        conversation = self.get_object()
        title = request.data.get('title')
        if title:
            conversation.title = title
            conversation.save()
            return Response({'message': '标题更新成功'})
        return Response({'error': '标题不能为空'}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request):
    """发送消息并调用 BioCS AI API"""
    serializer = SendMessageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    
    question = serializer.validated_data['question']
    conversation_id = serializer.validated_data.get('conversation_id')
    
    # 获取或创建对话
    if conversation_id:
        conversation = get_object_or_404(
            Conversation,
            id=conversation_id,
            user=request.user
        )
    else:
        # 创建新对话
        thread_id = f"{request.user.username}_{uuid.uuid4().hex[:8]}"
        conversation = Conversation.objects.create(
            user=request.user,
            thread_id=thread_id,
            title=question[:50]  # 使用问题的前50个字符作为标题
        )
    
    # 保存用户消息
    user_message = Message.objects.create(
        conversation=conversation,
        role='user',
        content=question
    )
    
    try:
        # 获取活动的 API 配置
        api_config = APIConfiguration.objects.filter(is_active=True).first()
        api_url = api_config.api_url if api_config else settings.BIOCS_AI_API_URL
        timeout = api_config.timeout if api_config else settings.BIOCS_AI_API_TIMEOUT
        headers = api_config.headers if api_config else {'Content-Type': 'application/json'}
        
        # 调用 BioCS AI API
        payload = {
            'question': question,
            'thread_id': conversation.thread_id
        }
        
        response = requests.post(
            api_url,
            json=payload,
            headers=headers,
            timeout=timeout
        )
        response.raise_for_status()
        
        # 解析响应
        result = response.json()
        
        # 保存助手回复
        assistant_message = Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=result.get('report', '')
        )
        
        # 保存结果文件
        result_files = result.get('result_files', [])
        for file_data in result_files:
            ResultFile.objects.create(
                message=assistant_message,
                path=file_data.get('path', ''),
                name=file_data.get('name', ''),
                file_type=file_data.get('type', ''),
                size=file_data.get('size', 0),
                relative_path=file_data.get('relative_path', '')
            )
        
        # 返回响应
        return Response({
            'conversation_id': conversation.id,
            'thread_id': conversation.thread_id,
            'user_message': MessageSerializer(user_message).data,
            'assistant_message': MessageSerializer(assistant_message).data,
            'success': result.get('success', False),
            'current_step': result.get('current_step', ''),
            'status_message': result.get('status_message', '')
        })
        
    except requests.RequestException as e:
        # API 调用失败
        error_message = f"API 调用失败: {str(e)}"
        assistant_message = Message.objects.create(
            conversation=conversation,
            role='assistant',
            content=f"抱歉，处理您的请求时出现错误：{error_message}"
        )
        
        return Response({
            'error': error_message,
            'conversation_id': conversation.id,
            'user_message': MessageSerializer(user_message).data,
            'assistant_message': MessageSerializer(assistant_message).data,
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class APIConfigurationViewSet(viewsets.ModelViewSet):
    """API配置视图集"""
    queryset = APIConfiguration.objects.all()
    serializer_class = APIConfigurationSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=True, methods=['post'])
    def set_active(self, request, pk=None):
        """设置为活动配置"""
        # 将所有配置设为非活动
        APIConfiguration.objects.update(is_active=False)
        # 设置当前配置为活动
        config = self.get_object()
        config.is_active = True
        config.save()
        return Response({'message': '配置已激活'})
