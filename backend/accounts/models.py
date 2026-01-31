"""Accounts app models"""
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


def generate_uuid7():
    """生成UUID7 - 时间排序的UUID"""
    # 使用 uuid4，后续可以升级为真正的 UUID7
    return uuid.uuid4()


class User(AbstractUser):
    """自定义用户模型"""
    id = models.UUIDField(
        primary_key=True,
        default=generate_uuid7,
        editable=False,
        verbose_name='ID'
    )
    email = models.EmailField(unique=True, verbose_name='邮箱')
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True, verbose_name='头像')
    bio = models.TextField(max_length=500, blank=True, verbose_name='个人简介')
    # 注: AbstractUser已经有date_joined字段（相当于created_at）
    # 添加deleted_at以支持软删除
    deleted_at = models.DateTimeField(null=True, blank=True, default=None, verbose_name='删除时间')
    
    class Meta:
        db_table = 'users'
        verbose_name = '用户'
        verbose_name_plural = '用户'
        swappable = 'AUTH_USER_MODEL'
    
    def __str__(self):
        return self.username
