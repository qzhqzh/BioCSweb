"""Chat app models"""
from django.db import models
from django.contrib.auth import get_user_model
from core.models import BaseModel

User = get_user_model()
# 导入 UserFile 用于附件关联
from data_management.models import UserFile

class Conversation(BaseModel):
    """对话会话"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations', verbose_name='用户')
    title = models.CharField(max_length=255, default='新对话', verbose_name='标题')
    thread_id = models.CharField(max_length=100, unique=True, verbose_name='线程ID')
    
    class Meta:
        db_table = 'conversations'
        verbose_name = '对话'
        verbose_name_plural = '对话'
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.title}"

class Message(BaseModel):
    """消息"""
    ROLE_CHOICES = [
        ('user', '用户'),
        ('assistant', '助手'),
    ]
    
    conversation = models.ForeignKey(
        Conversation, 
        on_delete=models.CASCADE, 
        related_name='messages',
        verbose_name='对话'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, verbose_name='角色')
    content = models.TextField(verbose_name='内容')
    # 添加附件字段
    attachments = models.ManyToManyField(
        UserFile,
        blank=True,
        related_name='messages',
        verbose_name='附件'
    )
    
    class Meta:
        db_table = 'messages'
        verbose_name = '消息'
        verbose_name_plural = '消息'
        ordering = ['created_at']
    
    def __str__(self):
        return f"{self.conversation.thread_id} - {self.role}"

class ResultFile(BaseModel):
    """结果文件"""
    message = models.ForeignKey(
        Message,
        on_delete=models.CASCADE,
        related_name='result_files',
        verbose_name='消息'
    )
    path = models.TextField(verbose_name='文件路径')
    name = models.CharField(max_length=255, verbose_name='文件名')
    file_type = models.CharField(max_length=50, verbose_name='文件类型')
    size = models.BigIntegerField(verbose_name='文件大小')
    relative_path = models.CharField(max_length=255, verbose_name='相对路径')
    
    class Meta:
        db_table = 'result_files'
        verbose_name = '结果文件'
        verbose_name_plural = '结果文件'
        ordering = ['created_at']
    
    def __str__(self):
        return self.name

class APIConfiguration(BaseModel):
    """API配置"""
    name = models.CharField(max_length=100, unique=True, verbose_name='配置名称')
    api_url = models.URLField(verbose_name='API地址')
    timeout = models.IntegerField(default=300, verbose_name='超时时间(秒)')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    headers = models.JSONField(default=dict, blank=True, verbose_name='请求头')
    
    class Meta:
        db_table = 'api_configurations'
        verbose_name = 'API配置'
        verbose_name_plural = 'API配置'
    
    def __str__(self):
        return self.name
