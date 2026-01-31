"""Chat app serializers"""
from rest_framework import serializers
from .models import Conversation, Message, ResultFile, APIConfiguration

class ResultFileSerializer(serializers.ModelSerializer):
    """结果文件序列化器"""
    class Meta:
        model = ResultFile
        fields = ('id', 'path', 'name', 'file_type', 'size', 'relative_path', 'created_at')

class MessageSerializer(serializers.ModelSerializer):
    """消息序列化器"""
    result_files = ResultFileSerializer(many=True, read_only=True)
    attachments = serializers.SerializerMethodField()
    
    class Meta:
        model = Message
        fields = ('id', 'role', 'content', 'result_files', 'attachments', 'created_at')
    
    def get_attachments(self, obj):
        """获取消息附件"""
        attachments = obj.attachments.all()
        return [
            {
                'id': att.id,
                'name': att.filename,
                'size': att.file_size,
                'path': att.filepath,
                'file_type': att.file_type
            }
            for att in attachments
        ]

class ConversationSerializer(serializers.ModelSerializer):
    """对话序列化器"""
    messages = MessageSerializer(many=True, read_only=True)
    message_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = ('id', 'title', 'thread_id', 'message_count', 'messages', 'created_at', 'updated_at')
        read_only_fields = ('thread_id', 'created_at', 'updated_at')
    
    def get_message_count(self, obj):
        return obj.messages.count()

class ConversationListSerializer(serializers.ModelSerializer):
    """对话列表序列化器"""
    message_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = ('id', 'title', 'thread_id', 'message_count', 'last_message', 'updated_at')
    
    def get_message_count(self, obj):
        return obj.messages.count()
    
    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        return {
            'content': last_msg.content[:100] if last_msg else '',
            'created_at': last_msg.created_at if last_msg else None
        }

class SendMessageSerializer(serializers.Serializer):
    """发送消息序列化器"""
    question = serializers.CharField(required=True)
    conversation_id = serializers.CharField(required=False, allow_blank=True)  # UUID or string
    attachment_ids = serializers.ListField(
        child=serializers.CharField(),  # UUID or string
        required=False,
        default=[]
    )

class APIConfigurationSerializer(serializers.ModelSerializer):
    """API配置序列化器"""
    class Meta:
        model = APIConfiguration
        fields = '__all__'
