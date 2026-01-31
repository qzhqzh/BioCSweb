#!/usr/bin/env python
"""设置管理员密码"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biocs.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

try:
    admin = User.objects.get(username='admin')
    admin.set_password('admin123')
    admin.save()
    print('✓ 管理员密码已设置为: admin123')
except User.DoesNotExist:
    print('✗ 管理员用户不存在')
