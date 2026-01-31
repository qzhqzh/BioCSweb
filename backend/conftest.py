import pytest
import os
import django
from django.conf import settings

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'BioCSweb.settings')
django.setup()


@pytest.fixture
def api_client():
    """创建 Django REST Framework 测试客户端"""
    from rest_framework.test import APIClient
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, django_user_model):
    """创建已认证的测试客户端"""
    user = django_user_model.objects.create_user(
        username='testuser',
        password='testpass123',
        email='test@example.com'
    )
    api_client.force_authenticate(user=user)
    return api_client


@pytest.fixture
def test_user(django_user_model):
    """创建测试用户"""
    return django_user_model.objects.create_user(
        username='testuser',
        password='testpass123',
        email='test@example.com'
    )


@pytest.fixture
def test_directory(test_user):
    """创建测试目录"""
    from data_management.models import Directory
    return Directory.objects.create(
        name='测试目录',
        owner=test_user,
        is_root=True
    )


@pytest.fixture
def test_file(test_user, test_directory):
    """创建测试文件记录"""
    from data_management.models import File
    from django.core.files.uploadedfile import SimpleUploadedFile
    
    uploaded_file = SimpleUploadedFile(
        "test.txt",
        b"test content",
        content_type="text/plain"
    )
    
    return File.objects.create(
        name='test.txt',
        directory=test_directory,
        owner=test_user,
        file=uploaded_file
    )


@pytest.fixture(autouse=True)
def enable_db_access_for_all_tests(db):
    """自动为所有测试启用数据库访问"""
    pass


@pytest.fixture
def cleanup_media_files():
    """测试后清理上传的媒体文件"""
    yield
    
    # 清理测试上传的文件
    import shutil
    from pathlib import Path
    
    media_root = Path(settings.MEDIA_ROOT)
    if media_root.exists() and 'test' in str(media_root):
        shutil.rmtree(media_root, ignore_errors=True)
