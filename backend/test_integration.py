#!/usr/bin/env python
"""后端模型验证测试"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biocs.settings')
django.setup()

from django.contrib.auth import get_user_model
from chat.models import Conversation, Message
from data_management.models import UserDirectory, UserFile, ExecutionSpace

User = get_user_model()

print('=== 后端模型验证测试 ===\n')

# 1. 创建测试用户
print('1. 创建测试用户')
user, created = User.objects.get_or_create(
    username='integration_test_user',
    defaults={'email': 'integration@test.com'}
)
print(f'✓ 用户: {user.username} ({"新建" if created else "已存在"})')
print(f'✓ 用户ID: {user.id}')

# 2. 创建执行空间
print('\n2. 创建执行空间')
exec_space, created = ExecutionSpace.objects.get_or_create(
    user=user,
    defaults={'workspace_path': f'/workspace/user_{user.id}/execution'}
)
print(f'✓ 执行空间ID: {exec_space.id}')
print(f'✓ 工作空间: {exec_space.workspace_path}')

# 3. 创建对话
print('\n3. 创建对话')
conv, created = Conversation.objects.get_or_create(
    user=user,
    thread_id='integration_test_conv',
    defaults={'title': '集成测试对话'}
)
print(f'✓ 对话ID: {conv.id}')
print(f'✓ 对话标题: {conv.title}')
print(f'✓ 创建时间: {conv.created_at}')

# 4. 创建消息
print('\n4. 创建消息')
msg1 = Message.objects.create(
    conversation=conv,
    role='user',
    content='第一条消息'
)
print(f'✓ 消息1 ID: {msg1.id}')
print(f'✓ 消息1 内容: {msg1.content}')

msg2 = Message.objects.create(
    conversation=conv,
    role='assistant',
    content='第二条消息'
)
print(f'✓ 消息2 ID: {msg2.id}')

# 5. 创建目录
print('\n5. 创建文件目录')
upload_dir, created = UserDirectory.objects.get_or_create(
    user=user,
    path='attachments',
    source_type='upload',
    defaults={'name': '附件目录'}
)
print(f'✓ 目录ID: {upload_dir.id}')
print(f'✓ 目录路径: {upload_dir.path}')

# 6. 创建文件
print('\n6. 创建文件')
file1 = UserFile.objects.create(
    user=user,
    directory=upload_dir,
    filename='test_file.txt',
    filepath='attachments/test_file.txt',
    file_size=1024,
    file_type='text/plain',
    source_type='upload'
)
print(f'✓ 文件1 ID: {file1.id}')
print(f'✓ 文件1 名称: {file1.filename}')

file2 = UserFile.objects.create(
    user=user,
    directory=upload_dir,
    filename='test_image.jpg',
    filepath='attachments/test_image.jpg',
    file_size=2048,
    file_type='image/jpeg',
    source_type='upload'
)
print(f'✓ 文件2 ID: {file2.id}')

# 7. 关联附件
print('\n7. 关联消息附件')
msg1.attachments.add(file1)
msg1.attachments.add(file2)
print(f'✓ 消息1 有 {msg1.attachments.count()} 个附件')

attachments = list(msg1.attachments.all())
for att in attachments:
    print(f'  - {att.filename} (ID: {att.id})')

# 8. 验证UUID ID格式
print('\n8. 验证UUID ID格式')
import uuid
models_to_check = [
    ('Conversation', conv.id),
    ('Message', msg1.id),
    ('UserDirectory', upload_dir.id),
    ('UserFile', file1.id),
    ('ExecutionSpace', exec_space.id),
]

for model_name, model_id in models_to_check:
    is_uuid = isinstance(model_id, uuid.UUID)
    uuid_version = str(model_id).split('-')[0][:4] if is_uuid else 'N/A'
    status = '✓' if is_uuid else '✗'
    print(f'{status} {model_name}: {model_id} (是UUID: {is_uuid})')

# 9. 验证时间戳
print('\n9. 验证时间戳字段')
print(f'✓ Conversation created_at: {conv.created_at}')
print(f'✓ Conversation updated_at: {conv.updated_at}')
print(f'✓ Conversation deleted_at: {conv.deleted_at}')
print(f'✓ Message created_at: {msg1.created_at}')

# 10. 查询测试
print('\n10. 查询和过滤')
user_convs = Conversation.objects.filter(user=user)
print(f'✓ 该用户的对话数: {user_convs.count()}')

user_msgs = Message.objects.filter(conversation=conv)
print(f'✓ 该对话的消息数: {user_msgs.count()}')

msg_with_attachments = Message.objects.filter(attachments__isnull=False).distinct()
print(f'✓ 有附件的消息数: {msg_with_attachments.count()}')

print('\n✓ 所有测试完成！')

