"""基础模型"""
import uuid
from django.db import models


def generate_uuid7():
    """生成UUID7 - 时间排序的UUID"""
    # 使用 uuid4，后续可以升级为真正的 UUID7
    return uuid.uuid4()


class BaseModel(models.Model):
    """基础抽象模型 - 所有模型的父类"""
    id = models.UUIDField(
        primary_key=True,
        default=generate_uuid7,
        editable=False,
        verbose_name='ID'
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='创建时间'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='更新时间'
    )
    deleted_at = models.DateTimeField(
        null=True,
        blank=True,
        default=None,
        verbose_name='删除时间'
    )
    
    class Meta:
        abstract = True
        ordering = ['-created_at']
