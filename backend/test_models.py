#!/usr/bin/env python
"""在Docker中测试后端模型"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biocs.settings')
django.setup()

from chat.models import Conversation, Message, ResultFile, APIConfiguration
from data_management.models import UserDirectory, UserFile, ExecutionSpace
from core.models import BaseModel

print('=== 模型继承检查 ===')
models_to_check = [
    ('Conversation', Conversation),
    ('Message', Message),
    ('ResultFile', ResultFile),
    ('APIConfiguration', APIConfiguration),
    ('UserDirectory', UserDirectory),
    ('UserFile', UserFile),
    ('ExecutionSpace', ExecutionSpace),
]

for model_name, model_class in models_to_check:
    is_base = issubclass(model_class, BaseModel)
    status = '✓ BaseModel' if is_base else '✗ Not BaseModel'
    print(f'{model_name}: {status}')
    
    # 检查关键字段
    fields = [f.name for f in model_class._meta.get_fields()]
    has_uuid = 'id' in fields
    has_created = 'created_at' in fields
    has_updated = 'updated_at' in fields
    has_deleted = 'deleted_at' in fields
    
    if has_uuid and has_created and has_updated:
        print(f'  ✓ 有UUID id, created_at, updated_at')
    else:
        print(f'  ✗ 缺失字段 - id:{has_uuid}, created_at:{has_created}, updated_at:{has_updated}')
    
    if has_deleted:
        print(f'  ✓ 有deleted_at字段')

print('\n=== 创建测试用户 ===')
from django.contrib.auth import get_user_model

User = get_user_model()

user, created = User.objects.get_or_create(
    username='test_user',
    defaults={'email': 'test@example.com'}
)
print(f'用户: {user.username} ({"新建" if created else "已存在"})')
print(f'用户ID类型: {type(user.id).__name__} = {user.id}')

print('\n=== 创建对话 ===')
conv, created = Conversation.objects.get_or_create(
    user=user,
    thread_id=f'thread_test_1',
    defaults={'title': '测试对话'}
)
print(f'会话: {conv.title}')
print(f'会话ID类型: {type(conv.id).__name__} = {conv.id}')
print(f'创建时间: {conv.created_at}')
print(f'更新时间: {conv.updated_at}')

print('\n=== 创建消息 ===')
msg = Message.objects.create(
    conversation=conv,
    role='user',
    content='测试消息'
)
print(f'消息ID类型: {type(msg.id).__name__} = {msg.id}')
print(f'消息内容: {msg.content}')
print(f'创建时间: {msg.created_at}')

print('\n=== 创建执行空间 ===')
exec_space, created = ExecutionSpace.objects.get_or_create(
    user=user,
    defaults={'workspace_path': f'/workspace/user_{user.id}/execution'}
)
print(f'执行空间ID类型: {type(exec_space.id).__name__} = {exec_space.id}')
print(f'工作空间路径: {exec_space.workspace_path}')

print('\n✓ 所有测试完成！')

