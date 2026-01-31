"""邮件发送工具"""
import secrets
import string
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone


def generate_random_password(length=12):
    """生成随机密码"""
    characters = string.ascii_letters + string.digits + "!@#$%^&*"
    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


def send_registration_email(user, password):
    """发送注册成功邮件（包含初始密码）"""
    subject = 'BioCS - 账号注册成功'
    message = f"""
亲爱的 {user.username}，

欢迎注册 BioCS AI 智能助手！

您的账号信息如下：
用户名: {user.username}
初始密码: {password}

请在首次登录后及时修改密码。

登录地址: http://localhost:5173/login

如有任何问题，请联系我们。

---
BioCS 团队
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"发送注册邮件失败: {e}")
        return False


def send_password_reset_email(user, new_password):
    """发送密码重置邮件"""
    subject = 'BioCS - 密码重置成功'
    message = f"""
亲爱的 {user.username}，

您的密码已成功重置。

新密码: {new_password}

请及时登录并修改密码。

登录地址: http://localhost:5173/login

如果这不是您的操作，请立即联系我们。

---
BioCS 团队
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"发送密码重置邮件失败: {e}")
        return False


def send_password_change_notification(user):
    """发送密码修改通知邮件"""
    subject = 'BioCS - 密码修改通知'
    change_time = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
    message = f"""
亲爱的 {user.username}，

您的账号密码已被修改。

修改时间: {change_time}

如果这不是您的操作，请立即联系我们。

---
BioCS 团队
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"发送密码修改通知邮件失败: {e}")
        return False


def send_registration_confirmation_email(user):
    """发送注册成功确认邮件"""
    subject = 'BioCS - 欢迎加入'
    message = f"""
亲爱的 {user.username}，

感谢您注册 BioCS AI 智能助手！

您的账号已成功创建，您可以开始使用我们的服务了。

登录地址: http://localhost:5173/login

如有任何问题或建议，欢迎随时联系我们。

---
BioCS 团队
"""
    
    try:
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"发送注册确认邮件失败: {e}")
        return False
