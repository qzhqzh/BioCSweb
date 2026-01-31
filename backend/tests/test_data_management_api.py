import pytest
from django.urls import reverse
from rest_framework import status
from data_management.models import Directory, File
from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.api
class TestDataManagementAPI:
    """数据管理 API 测试"""

    def test_get_directory_tree(self, authenticated_client, test_user, test_directory):
        """测试获取目录树 API"""
        url = reverse('data_management:tree')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.data, list)
        assert len(response.data) > 0
        
        # 验证返回的目录结构
        root_dir = response.data[0]
        assert 'id' in root_dir
        assert 'label' in root_dir
        assert 'isLeaf' in root_dir
        assert root_dir['isLeaf'] is False  # 目录不应该是叶子节点

    def test_upload_file_to_uuid_directory(self, authenticated_client, test_directory, cleanup_media_files):
        """测试上传文件到 UUID 目录"""
        url = reverse('data_management:upload')
        
        # 创建测试文件
        file_content = b'This is a test file content'
        test_file = SimpleUploadedFile(
            "test_upload.txt",
            file_content,
            content_type="text/plain"
        )
        
        # 使用 UUID 目录 ID
        data = {
            'file': test_file,
            'directory': str(test_directory.id)  # UUID 格式
        }
        
        response = authenticated_client.post(url, data, format='multipart')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert 'id' in response.data
        assert response.data['name'] == 'test_upload.txt'
        
        # 验证文件被正确关联到目录
        uploaded_file = File.objects.get(id=response.data['id'])
        assert uploaded_file.directory.id == test_directory.id

    def test_upload_file_without_directory(self, authenticated_client, cleanup_media_files):
        """测试上传文件到根目录（不指定目录）"""
        url = reverse('data_management:upload')
        
        test_file = SimpleUploadedFile(
            "root_file.txt",
            b"root content",
            content_type="text/plain"
        )
        
        data = {'file': test_file}
        response = authenticated_client.post(url, data, format='multipart')
        
        assert response.status_code == status.HTTP_201_CREATED
        
        # 验证文件没有关联到目录
        uploaded_file = File.objects.get(id=response.data['id'])
        assert uploaded_file.directory is None

    def test_move_file_to_directory(self, authenticated_client, test_file, test_user):
        """测试移动文件到目录"""
        # 创建目标目录
        target_directory = Directory.objects.create(
            name='目标目录',
            owner=test_user,
            is_root=True
        )
        
        url = reverse('data_management:move')
        data = {
            'file_id': str(test_file.id),
            'target_directory_id': str(target_directory.id)
        }
        
        response = authenticated_client.post(url, data, format='json')
        
        assert response.status_code == status.HTTP_200_OK
        
        # 验证文件已移动
        test_file.refresh_from_db()
        assert test_file.directory.id == target_directory.id

    def test_delete_file(self, authenticated_client, test_file):
        """测试删除文件（软删除）"""
        file_id = test_file.id
        url = reverse('data_management:delete', kwargs={'pk': file_id})
        
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        
        # 验证文件被标记为已删除
        test_file.refresh_from_db()
        assert test_file.is_deleted is True

    def test_get_file_list(self, authenticated_client, test_file):
        """测试获取文件列表"""
        url = reverse('data_management:files')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'results' in response.data
        assert len(response.data['results']) > 0
        
        # 验证返回的文件结构
        file_data = response.data['results'][0]
        assert 'id' in file_data
        assert 'name' in file_data
        assert 'size' in file_data
        assert 'created_at' in file_data

    def test_preview_file(self, authenticated_client, test_file):
        """测试预览文件"""
        url = reverse('data_management:preview', kwargs={'pk': test_file.id})
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response['Content-Type'] == 'text/plain'

    def test_download_file(self, authenticated_client, test_file):
        """测试下载文件"""
        url = reverse('data_management:download', kwargs={'pk': test_file.id})
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'attachment' in response['Content-Disposition']

    def test_unauthorized_access(self, api_client, test_file):
        """测试未授权访问"""
        url = reverse('data_management:files')
        response = api_client.get(url)
        
        # 应该返回 401 或 403
        assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN]

    def test_directory_tree_has_isleaf_property(self, authenticated_client, test_user, test_directory, test_file):
        """测试目录树返回的节点包含 isLeaf 属性"""
        url = reverse('data_management:tree')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        
        # 查找有文件的目录
        def find_directory_with_files(nodes):
            for node in nodes:
                if 'children' in node:
                    for child in node['children']:
                        if child.get('type') == 'file':
                            # 文件节点应该是叶子节点
                            assert child.get('isLeaf') is True
                            return True
                    # 递归检查子节点
                    if find_directory_with_files(node.get('children', [])):
                        return True
            return False
        
        # 目录节点不应该是叶子节点
        for root in response.data:
            if root.get('type') == 'directory':
                assert root.get('isLeaf') is False
