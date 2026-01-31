#!/usr/bin/env python
"""测试邮件发送功能"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biocs.settings')
django.setup()

from accounts.emails import send_registration_email, generate_random_password
from django.contrib.auth import get_user_model

User = get_user_model()

def test_email():
    """测试邮件发送"""
    print("=" * 50)
    print("测试邮件发送功能")
    print("=" * 50)
    
    # 检查邮件配置
    from django.conf import settings
    print(f"\n邮件配置:")
    print(f"  SMTP 服务器: {settings.EMAIL_HOST}:{settings.EMAIL_PORT}")
    print(f"  发件人: {settings.EMAIL_HOST_USER}")
    print(f"  使用 SSL: {settings.EMAIL_USE_SSL}")
    
    # 生成测试密码
    password = generate_random_password()
    print(f"\n生成的测试密码: {password}")
    
    # 获取或创建测试用户
    test_email = "28630707@qq.com"  # 替换为你的测试邮箱
    
    try:
        user = User.objects.get(username='test_user')
        print(f"\n找到测试用户: {user.username}")
    except User.DoesNotExist:
        user = User.objects.create_user(
            username='test_user',
            email=test_email,
            password=password
        )
        print(f"\n创建测试用户: {user.username}")
    
    # 发送测试邮件
    print(f"\n正在发送邮件到 {user.email}...")
    success = send_registration_email(user, password)
    
    if success:
        print("✅ 邮件发送成功！")
    else:
        print("❌ 邮件发送失败！")
    
    print("\n" + "=" * 50)

if __name__ == '__main__':
    test_email()
