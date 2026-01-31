from django.db import models
from django.conf import settings
import os


class UserDirectory(models.Model):
    """用户目录模型"""
    DIR_TYPE_UPLOAD = 'upload'
    DIR_TYPE_EXECUTION = 'execution'
    DIR_TYPE_CHOICES = [
        (DIR_TYPE_UPLOAD, '上传目录'),
        (DIR_TYPE_EXECUTION, '执行目录'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='directories')
    name = models.CharField(max_length=255, verbose_name='目录名称')
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='children')
    path = models.CharField(max_length=1024, verbose_name='相对路径')
    source_type = models.CharField(max_length=20, choices=DIR_TYPE_CHOICES, default=DIR_TYPE_UPLOAD, verbose_name='目录来源')
    is_deleted = models.BooleanField(default=False, verbose_name='是否已删除')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_directories'
        unique_together = ['user', 'path', 'source_type']
        ordering = ['path']

    def __str__(self):
        return f"{self.user.username}/{self.path}"


class UserFile(models.Model):
    """用户文件模型"""
    FILE_TYPE_UPLOAD = 'upload'
    FILE_TYPE_EXECUTION = 'execution'
    FILE_TYPE_CHOICES = [
        (FILE_TYPE_UPLOAD, '上传文件'),
        (FILE_TYPE_EXECUTION, '执行结果'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='files')
    directory = models.ForeignKey(UserDirectory, null=True, blank=True, on_delete=models.SET_NULL, related_name='files')
    filename = models.CharField(max_length=255, verbose_name='文件名')
    filepath = models.CharField(max_length=1024, verbose_name='文件路径')
    file_size = models.BigIntegerField(default=0, verbose_name='文件大小(字节)')
    file_type = models.CharField(max_length=100, blank=True, verbose_name='文件类型')
    source_type = models.CharField(max_length=20, choices=FILE_TYPE_CHOICES, default=FILE_TYPE_UPLOAD, verbose_name='文件来源')
    is_deleted = models.BooleanField(default=False, verbose_name='是否已删除')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'user_files'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}/{self.filepath}"

    @property
    def size_display(self):
        """人类可读的文件大小"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"

    def get_file_path(self):
        """获取文件的绝对路径"""
        workspace_root = getattr(settings, 'WORKSPACE_ROOT', os.path.join(settings.BASE_DIR.parent, 'workspace'))
        if self.source_type == UserFile.FILE_TYPE_EXECUTION:
            user_workspace = os.path.join(workspace_root, f"user_{self.user.id}", 'execution')
        else:
            user_workspace = os.path.join(workspace_root, f"user_{self.user.id}", 'upload')
        return os.path.join(user_workspace, self.filepath)


class ExecutionSpace(models.Model):
    """用户执行空间配置"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='execution_space')
    workspace_path = models.CharField(max_length=1024, verbose_name='工作空间路径', help_text='用户的执行目录路径')
    max_storage = models.BigIntegerField(default=1073741824, verbose_name='最大存储空间(字节)', help_text='默认1GB')
    used_storage = models.BigIntegerField(default=0, verbose_name='已使用存储(字节)')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'execution_spaces'

    def __str__(self):
        return f"{self.user.username} - {self.workspace_path}"

    @property
    def storage_usage_percent(self):
        """存储使用百分比"""
        if self.max_storage == 0:
            return 0
        return round((self.used_storage / self.max_storage) * 100, 2)

    @property
    def storage_display(self):
        """存储使用情况显示"""
        def format_size(size):
            for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
                if size < 1024.0:
                    return f"{size:.2f} {unit}"
                size /= 1024.0
            return f"{size:.2f} PB"
        
        return f"{format_size(self.used_storage)} / {format_size(self.max_storage)}"
