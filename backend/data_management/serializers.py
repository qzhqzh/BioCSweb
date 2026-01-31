from rest_framework import serializers
from .models import UserFile, UserDirectory, ExecutionSpace
from django.contrib.auth.models import User


class UserDirectorySerializer(serializers.ModelSerializer):
    children_count = serializers.SerializerMethodField()
    files_count = serializers.SerializerMethodField()

    class Meta:
        model = UserDirectory
        fields = ['id', 'name', 'parent', 'path', 'is_deleted', 'created_at', 'updated_at', 'children_count', 'files_count']
        read_only_fields = ['created_at', 'updated_at']

    def get_children_count(self, obj):
        return obj.children.filter(is_deleted=False).count()

    def get_files_count(self, obj):
        return obj.files.filter(is_deleted=False).count()


class UserFileSerializer(serializers.ModelSerializer):
    size_display = serializers.ReadOnlyField()
    directory_name = serializers.SerializerMethodField()

    class Meta:
        model = UserFile
        fields = ['id', 'directory', 'filename', 'filepath', 'file_size', 'size_display', 
                  'file_type', 'is_deleted', 'created_at', 'updated_at', 'directory_name']
        read_only_fields = ['created_at', 'updated_at', 'file_size', 'file_type']

    def get_directory_name(self, obj):
        return obj.directory.name if obj.directory else 'root'


class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    directory_id = serializers.IntegerField(required=False, allow_null=True)
    directory = serializers.CharField(required=False, allow_null=True, allow_blank=True)  # 支持 UUID
    filepath = serializers.CharField(required=False, allow_blank=True)
    subdirectory = serializers.CharField(required=False, allow_blank=True)


class DirectoryCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255)
    parent_id = serializers.IntegerField(required=False, allow_null=True)


class ExecutionSpaceSerializer(serializers.ModelSerializer):
    storage_usage_percent = serializers.ReadOnlyField()
    storage_display = serializers.ReadOnlyField()
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = ExecutionSpace
        fields = ['id', 'username', 'workspace_path', 'max_storage', 'used_storage', 
                  'storage_usage_percent', 'storage_display', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at', 'used_storage']
