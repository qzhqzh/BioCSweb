#!/usr/bin/env python
"""后端API测试脚本"""
import requests
import json
from django.contrib.auth import get_user_model
import os
import sys
import django

# 设置 Django 设置
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biocs.settings')
sys.path.insert(0, 'd:\\projects\\BioCSweb\\backend')
django.setup()

from django.contrib.auth.models import User
from chat.models import Conversation, Message
from data_management.models import UserDirectory, UserFile, ExecutionSpace
from accounts.models import UserProfile
from core.models import BaseModel

def test_models():
    """测试模型是否正确继承BaseModel"""
    print("=== 测试模型继承 ===")
    
    # 检查所有模型是否都继承自BaseModel
    models_to_check = [
        ('Conversation', Conversation),
        ('Message', Message),
        ('UserDirectory', UserDirectory),
        ('UserFile', UserFile),
        ('ExecutionSpace', ExecutionSpace),
    ]
    
    for model_name, model_class in models_to_check:
        is_base = issubclass(model_class, BaseModel)
        print(f"{model_name}: {'✓ 继承BaseModel' if is_base else '✗ 未继承BaseModel'}")
        
        # 检查字段
        fields = [f.name for f in model_class._meta.get_fields()]
        has_id = 'id' in fields
        has_created_at = 'created_at' in fields
        has_updated_at = 'updated_at' in fields
        has_deleted_at = 'deleted_at' in fields
        
        print(f"  - id: {'✓' if has_id else '✗'}")
        print(f"  - created_at: {'✓' if has_created_at else '✗'}")
        print(f"  - updated_at: {'✓' if has_updated_at else '✗'}")
        print(f"  - deleted_at: {'✓' if has_deleted_at else '✗'}")
    
    print()

def test_user_creation():
    """测试用户创建"""
    print("=== 测试用户创建 ===")
    
    try:
        # 创建测试用户
        user, created = User.objects.get_or_create(
            username='test_user',
            defaults={'email': 'test@example.com'}
        )
        print(f"用户: {user.username} ({'新建' if created else '已存在'})")
        print(f"用户ID类型: {type(user.id).__name__}")
        
        # 创建用户配置文件
        profile, created = UserProfile.objects.get_or_create(user=user)
        print(f"用户配置: {'✓' if profile else '✗'}")
        
        # 创建执行空间
        exec_space, created = ExecutionSpace.objects.get_or_create(
            user=user,
            defaults={'workspace_path': f'/workspace/user_{user.id}/execution'}
        )
        print(f"执行空间: {'✓' if exec_space else '✗'}")
        print(f"执行空间ID类型: {type(exec_space.id).__name__}")
        print()
        
        return user
    except Exception as e:
        print(f"✗ 错误: {e}")
        print()
        return None

def test_conversation_creation(user):
    """测试会话创建"""
    print("=== 测试会话创建 ===")
    
    try:
        conv, created = Conversation.objects.get_or_create(
            user=user,
            thread_id=f'thread_{user.id}_1',
            defaults={'title': '测试对话'}
        )
        print(f"会话: {conv.title} ({'新建' if created else '已存在'})")
        print(f"会话ID类型: {type(conv.id).__name__}")
        print(f"会话created_at: {conv.created_at}")
        print(f"会话updated_at: {conv.updated_at}")
        print()
        
        return conv
    except Exception as e:
        print(f"✗ 错误: {e}")
        print()
        return None

def test_message_creation(user, conversation):
    """测试消息创建"""
    print("=== 测试消息创建 ===")
    
    try:
        message = Message.objects.create(
            conversation=conversation,
            role='user',
            content='测试消息'
        )
        print(f"消息ID类型: {type(message.id).__name__}")
        print(f"消息内容: {message.content}")
        print(f"消息created_at: {message.created_at}")
        print()
        
        return message
    except Exception as e:
        print(f"✗ 错误: {e}")
        print()
        return None

def test_file_creation(user):
    """测试文件创建"""
    print("=== 测试文件创建 ===")
    
    try:
        # 创建上传目录
        upload_dir, created = UserDirectory.objects.get_or_create(
            user=user,
            path='attachments',
            source_type='upload',
            defaults={'name': '附件'}
        )
        print(f"上传目录: {upload_dir.name} ({'新建' if created else '已存在'})")
        print(f"目录ID类型: {type(upload_dir.id).__name__}")
        
        # 创建文件
        user_file = UserFile.objects.create(
            user=user,
            directory=upload_dir,
            filename='test_file.txt',
            filepath='attachments/test_file.txt',
            file_size=1024,
            file_type='text/plain',
            source_type='upload'
        )
        print(f"文件ID类型: {type(user_file.id).__name__}")
        print(f"文件名: {user_file.filename}")
        print()
        
        return user_file
    except Exception as e:
        print(f"✗ 错误: {e}")
        print()
        return None

def test_attachment_association(message, user_file):
    """测试附件关联"""
    print("=== 测试附件关联 ===")
    
    try:
        message.attachments.add(user_file)
        print(f"附件已关联: {message.attachments.count()} 个")
        
        # 验证关联
        attachments = message.attachments.all()
        for att in attachments:
            print(f"  - {att.filename} (ID类型: {type(att.id).__name__})")
        print()
    except Exception as e:
        print(f"✗ 错误: {e}")
        print()

if __name__ == '__main__':
    print("开始测试后端...\n")
    
    test_models()
    user = test_user_creation()
    
    if user:
        conversation = test_conversation_creation(user)
        
        if conversation:
            message = test_message_creation(user, conversation)
            
        user_file = test_file_creation(user)
        
        if message and user_file:
            test_attachment_association(message, user_file)
    
    print("测试完成！")
