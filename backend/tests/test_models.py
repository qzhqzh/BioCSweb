import pytest
from data_management.models import Directory, File
from django.contrib.auth import get_user_model


User = get_user_model()


@pytest.mark.unit
class TestDirectoryModel:
    """目录模型单元测试"""

    def test_create_directory(self, test_user):
        """测试创建目录"""
        directory = Directory.objects.create(
            name='新目录',
            owner=test_user,
            is_root=True
        )
        
        assert directory.name == '新目录'
        assert directory.owner == test_user
        assert directory.is_root is True
        assert directory.is_deleted is False
        assert str(directory.id)  # UUID 应该可以转换为字符串

    def test_directory_hierarchy(self, test_user):
        """测试目录层级关系"""
        parent = Directory.objects.create(
            name='父目录',
            owner=test_user,
            is_root=True
        )
        
        child = Directory.objects.create(
            name='子目录',
            owner=test_user,
            parent=parent,
            is_root=False
        )
        
        assert child.parent == parent
        assert child in parent.subdirectories.all()

    def test_soft_delete_directory(self, test_directory):
        """测试软删除目录"""
        test_directory.is_deleted = True
        test_directory.save()
        
        test_directory.refresh_from_db()
        assert test_directory.is_deleted is True

    def test_directory_str_representation(self, test_directory):
        """测试目录字符串表示"""
        assert str(test_directory) == test_directory.name


@pytest.mark.unit
class TestFileModel:
    """文件模型单元测试"""

    def test_create_file(self, test_user, test_directory):
        """测试创建文件记录"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        uploaded_file = SimpleUploadedFile(
            "document.pdf",
            b"PDF content",
            content_type="application/pdf"
        )
        
        file = File.objects.create(
            name='document.pdf',
            directory=test_directory,
            owner=test_user,
            file=uploaded_file,
            size=1024
        )
        
        assert file.name == 'document.pdf'
        assert file.directory == test_directory
        assert file.owner == test_user
        assert file.size == 1024
        assert file.is_deleted is False

    def test_file_without_directory(self, test_user):
        """测试创建不关联目录的文件"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        uploaded_file = SimpleUploadedFile(
            "standalone.txt",
            b"content",
            content_type="text/plain"
        )
        
        file = File.objects.create(
            name='standalone.txt',
            owner=test_user,
            file=uploaded_file
        )
        
        assert file.directory is None
        assert file.owner == test_user

    def test_soft_delete_file(self, test_file):
        """测试软删除文件"""
        test_file.is_deleted = True
        test_file.save()
        
        test_file.refresh_from_db()
        assert test_file.is_deleted is True

    def test_file_str_representation(self, test_file):
        """测试文件字符串表示"""
        assert str(test_file) == test_file.name

    def test_move_file_to_different_directory(self, test_file, test_user):
        """测试移动文件到不同目录"""
        new_directory = Directory.objects.create(
            name='新目录',
            owner=test_user,
            is_root=True
        )
        
        original_directory = test_file.directory
        test_file.directory = new_directory
        test_file.save()
        
        test_file.refresh_from_db()
        assert test_file.directory == new_directory
        assert test_file.directory != original_directory


@pytest.mark.integration
class TestFileDirectoryIntegration:
    """文件和目录集成测试"""

    def test_directory_contains_files(self, test_user, test_directory):
        """测试目录包含文件"""
        from django.core.files.uploadedfile import SimpleUploadedFile
        
        # 创建多个文件
        for i in range(3):
            uploaded_file = SimpleUploadedFile(
                f"file{i}.txt",
                b"content",
                content_type="text/plain"
            )
            File.objects.create(
                name=f'file{i}.txt',
                directory=test_directory,
                owner=test_user,
                file=uploaded_file
            )
        
        files = test_directory.files.all()
        assert files.count() == 3

    def test_delete_directory_cascade(self, test_user, test_directory, test_file):
        """测试删除目录时文件的处理"""
        # 注意：根据实际业务逻辑，这可能需要调整
        # 如果是软删除，文件应该保留但标记
        # 如果是级联删除，文件也会被删除
        
        directory_id = test_directory.id
        file_id = test_file.id
        
        # 软删除目录
        test_directory.is_deleted = True
        test_directory.save()
        
        # 验证文件仍然存在
        file = File.objects.get(id=file_id)
        assert file is not None
        assert file.directory.id == directory_id
