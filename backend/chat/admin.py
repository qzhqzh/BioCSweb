"""Chat app admin"""
from django.contrib import admin
from .models import Conversation, Message, ResultFile, APIConfiguration

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'thread_id', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('title', 'thread_id', 'user__username')
    ordering = ('-updated_at',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('conversation', 'role', 'content_preview', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('content', 'conversation__thread_id')
    ordering = ('-created_at',)
    
    def content_preview(self, obj):
        return obj.content[:100]
    content_preview.short_description = '内容预览'

@admin.register(ResultFile)
class ResultFileAdmin(admin.ModelAdmin):
    list_display = ('name', 'file_type', 'size', 'created_at')
    list_filter = ('file_type', 'created_at')
    search_fields = ('name', 'path')

@admin.register(APIConfiguration)
class APIConfigurationAdmin(admin.ModelAdmin):
    list_display = ('name', 'api_url', 'is_active', 'timeout', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'api_url')
