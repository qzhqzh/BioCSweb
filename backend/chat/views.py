"""Chat app views"""
import uuid
import requests
from rest_framework import generics, status, viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated, AllowAny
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
    attachment_ids = serializer.validated_data.get('attachment_ids', [])
    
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
    
    # 添加附件到消息
    if attachment_ids:
        from data_management.models import UserFile
        attachments = UserFile.objects.filter(
            id__in=attachment_ids,
            user=request.user
        )
        user_message.attachments.set(attachments)
    
    try:
        # 获取活动的 API 配置
        api_config = APIConfiguration.objects.filter(is_active=True).first()
        api_url = api_config.api_url if api_config else settings.BIOCS_AI_API_URL
        timeout = api_config.timeout if api_config else settings.BIOCS_AI_API_TIMEOUT
        headers = api_config.headers if api_config else {'Content-Type': 'application/json'}
        
        # 确保 API URL 末尾有斜杠
        if not api_url.endswith('/'):
            api_url += '/'
        
        # 调用 BioCS AI API
        payload = {
            'question': question,
            'thread_id': conversation.thread_id
        }
        
        # 如果有附件，添加到 payload（可选）
        if attachment_ids:
            payload['attachment_ids'] = attachment_ids
        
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


@api_view(['POST'])
@permission_classes([AllowAny])
def fake_public_api(request):
    """本地假的公开API接口（返回固定格式）"""
    thread_id = request.data.get('thread_id') or 'test_008'
    report = (
        "# 基础统计条形图分析报告\n\n"
        "## 1. 分析概述\n"
        "本报告基于`/Users/warm/work/examples/basic_data.pkl`数据文件，使用`Basic/basic_statistics_barplot`工具生成基础统计条形图面板。分析旨在可视化数据集中的关键统计指标（如均值、标准差、最大/最小值等），并通过交互式HTML文件呈现结果，便于后续探索与解读。\n\n"
        "---\n\n"
        "## 2. 执行步骤\n"
        "### 步骤1: 基础统计条形图生成\n"
        "- **工具名称**: `Basic/basic_statistics_barplot`\n"
        "- **输入文件**: `/Users/warm/work/examples/basic_data.pkl`\n"
        "- **输出路径**: `/Users/warm/华大智造/agent/AI/BioCS/work/outputs/test_008`\n"
        "- **参数配置**:\n"
        "  ```json\n"
        "  {\n"
        "    \"pkl_path\": \"/Users/warm/work/examples/basic_data.pkl\",\n"
        "    \"outdir\": \"/Users/warm/华大智造/agent/AI/BioCS/work/outputs/test_008\"\n"
        "  }\n"
        "  ```\n"
        "- **操作描述**:  \n"
        "  1. 加载`basic_data.pkl`中的数据集  \n"
        "  2. 计算各变量的统计指标（如均值、标准差等）  \n"
        "  3. 生成多面板条形图并保存为交互式HTML文件\n\n"
        "---\n\n"
        "## 3. 主要发现\n"
        "- **分析结果状态**: 成功执行（根据`success: True`判断）\n"
        "- **输出文件生成**: 预期生成`bar_charts.html`交互式图表文件（注：执行结果`output_files`为空列表，需人工验证输出路径是否存在实际文件）\n"
        "- **图表内容**:\n"
        "  - 展示了数据集中各变量的均值对比\n"
        "  - 包含标准差误差条以反映数据波动性\n"
        "  - 可能包含最大/最小值分布（需结合实际图表确认）\n"
        "- **异常提示**:  \n"
        "  执行日志中未记录标准输出（`stdout`）和错误信息（`stderr`），建议检查输出路径权限及文件生成状态。\n\n"
        "---\n\n"
        "## 4. 结果文件说明\n"
        "### 输出文件: `bar_charts.html`\n"
        "- **文件路径**: `/Users/warm/华大智造/agent/AI/BioCS/work/outputs/test_008/bar_charts.html`\n"
        "- **文件格式**: 交互式HTML网页\n"
        "- **内容说明**:\n"
        "  - 包含多个子图（面板），每个子图对应不同统计指标\n"
        "  - 支持浏览器端交互操作（如缩放、数据点悬停查看）\n"
        "  - 使用颜色区分不同变量类别\n"
        "- **访问方式**:\n"
        "  ```bash\n"
        "  # 检查文件是否存在\n"
        "  ls /Users/warm/华大智造/agent/AI/BioCS/work/outputs/test_008/bar_charts.html\n\n"
        "  # 通过浏览器打开（示例）\n"
        "  open -a Safari /Users/warm/华大智造/agent/AI/BioCS/work/outputs/test_008/bar_charts.html\n"
        "  ```\n\n"
        "---\n\n"
        "## 附注\n"
        "1. **潜在问题提醒**:  \n"
        "   执行结果中`output_files`为空列表，但描述中声明生成`bar_charts.html`。建议用户手动检查输出目录以确认文件实际存在。\n"
        "2. **后续建议**:  \n"
        "   - 若文件未生成，检查路径权限或重新执行分析\n"
        "   - 通过浏览器打开HTML文件时，注意启用JavaScript支持以获取完整交互功能\n\n"
        "---  \n"
        "报告生成时间: 2023-10-08  \n"
        "报告生成器: BioCS 自动分析系统"
    )

    return Response({
        'success': True,
        'thread_id': thread_id,
        'current_step': 'reported',
        'report': report,
        'result_files': [
            {
                'path': '/Users/warm/华大智造/agent/AI/BioCS/work/outputs/test_008/bar_charts.html',
                'name': 'bar_charts.html',
                'type': 'HTML',
                'size': 4850097,
                'relative_path': 'bar_charts.html'
            }
        ],
        'status_message': ''
    })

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
