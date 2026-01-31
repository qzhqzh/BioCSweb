from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.db.models import Sum
from django.conf import settings
import os
import shutil
from pathlib import Path
from .models import UserFile, UserDirectory, ExecutionSpace
from .serializers import (
    UserFileSerializer, UserDirectorySerializer, ExecutionSpaceSerializer,
    FileUploadSerializer, DirectoryCreateSerializer
)


class UserDirectoryViewSet(viewsets.ModelViewSet):
    """用户目录管理"""
    serializer_class = UserDirectorySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return UserDirectory.objects.filter(user=self.request.user, is_deleted=False)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=['post'])
    def create_directory(self, request):
        """创建新目录"""
        serializer = DirectoryCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        name = serializer.validated_data['name']
        parent_id = serializer.validated_data.get('parent_id')
        
        # 验证目录名称
        import re
        
        # 检查是否为空或只包含空格
        if not name or not name.strip():
            return Response({'error': '目录名称不能为空'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否是非法字符（Windows和Linux的非法字符）
        illegal_chars = r'[<>:"|?*\\/]'
        if re.search(illegal_chars, name):
            return Response({'error': '目录名称包含非法字符，不允许使用 < > : " | ? * \\ / 等字符'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否是保留名称（Windows保留名称）
        reserved_names = ['CON', 'PRN', 'AUX', 'NUL', 'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 
                         'COM6', 'COM7', 'COM8', 'COM9', 'LPT1', 'LPT2', 'LPT3', 'LPT4', 
                         'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9']
        if name.upper() in reserved_names:
            return Response({'error': f'目录名称 "{name}" 是系统保留名称'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查名称长度
        if len(name) > 255:
            return Response({'error': '目录名称过长，最多255个字符'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 构建路径
        if parent_id:
            parent = UserDirectory.objects.get(id=parent_id, user=request.user, source_type=UserDirectory.DIR_TYPE_UPLOAD, is_deleted=False)
            path = f"{parent.path}/{name}"
        else:
            path = name
        
        # 检查是否已存在未删除的目录
        if UserDirectory.objects.filter(user=request.user, path=path, source_type=UserDirectory.DIR_TYPE_UPLOAD, is_deleted=False).exists():
            return Response({'error': '目录已存在'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查是否存在已删除的同名目录，如果存在则恢复
        deleted_directory = UserDirectory.objects.filter(
            user=request.user, 
            path=path, 
            source_type=UserDirectory.DIR_TYPE_UPLOAD,
            is_deleted=True
        ).first()
        
        if deleted_directory:
            # 恢复已删除的目录
            deleted_directory.is_deleted = False
            deleted_directory.parent_id = parent_id
            deleted_directory.save()
            directory = deleted_directory
        else:
            # 创建新的数据库记录
            directory = UserDirectory.objects.create(
                user=request.user,
                name=name,
                parent_id=parent_id,
                path=path,
                source_type=UserDirectory.DIR_TYPE_UPLOAD
            )
        
        # 确保物理目录存在
        user_data_path = self._get_user_upload_path(request.user)
        physical_path = os.path.join(user_data_path, path)
        os.makedirs(physical_path, exist_ok=True)
        
        return Response(UserDirectorySerializer(directory).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['delete'])
    def soft_delete(self, request, pk=None):
        """软删除目录（仅删除数据库记录）"""
        directory = self.get_object()
        directory.is_deleted = True
        directory.save()
        
        # 递归软删除子目录和文件
        self._soft_delete_children(directory)
        
        return Response({'message': '目录已删除'}, status=status.HTTP_200_OK)

    def _soft_delete_children(self, directory):
        """递归软删除子元素"""
        # 软删除文件
        directory.files.update(is_deleted=True)
        
        # 软删除子目录
        for child in directory.children.filter(is_deleted=False):
            child.is_deleted = True
            child.save()
            self._soft_delete_children(child)

    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取上传目录树结构（包含文件）"""
        directories = UserDirectory.objects.filter(
            user=request.user,
            parent__isnull=True,
            source_type=UserDirectory.DIR_TYPE_UPLOAD,
            is_deleted=False
        )
        data = []
        for directory in directories:
            data.append(self._build_tree(directory))
        
        # 添加根目录的文件（仅包含上传文件）
        root_files = UserFile.objects.filter(
            user=request.user, 
            directory__isnull=True, 
            is_deleted=False,
            source_type=UserFile.FILE_TYPE_UPLOAD
        )
        for file in root_files:
            data.append({
                'id': f'file_{file.id}',
                'name': file.filename,
                'path': file.filepath,
                'type': 'file',
                'file_id': file.id,
                'file_size': file.file_size,
                'size_display': file.size_display,
                'file_type': file.file_type,
                'created_at': file.created_at,
                'children': [],  # 文件节点必须是叶子节点，不能有任何子节点
                'isLeaf': True  # 显式标记为叶子节点
            })
        
        return Response(data)

    @action(detail=False, methods=['get'])
    def execution_tree(self, request):
        """获取执行目录树结构（根据execution目录生成，包含执行结果文件）"""
        # 先同步execution目录
        user_workspace = self._get_user_execution_path(request.user)
        self._sync_execution_directory(request.user, user_workspace)
        
        # 获取根级目录（没有父目录的目录，且source_type=execution）
        root_directories = UserDirectory.objects.filter(
            user=request.user,
            parent=None,
            source_type=UserDirectory.DIR_TYPE_EXECUTION,
            is_deleted=False
        ).order_by('name')
        
        # 获取根级文件（没有目录的执行文件）
        root_files = UserFile.objects.filter(
            user=request.user,
            directory=None,
            is_deleted=False,
            source_type=UserFile.FILE_TYPE_EXECUTION
        ).order_by('filename')
        
        # 构建执行文件树
        data = []
        
        # 添加目录
        for directory in root_directories:
            data.append(self._build_execution_tree(directory))
        
        # 添加根级文件
        for file in root_files:
            data.append({
                'id': f'file_{file.id}',
                'name': file.filename,
                'path': file.filepath,
                'type': 'file',
                'file_id': file.id,
                'file_size': file.file_size,
                'size_display': file.size_display,
                'file_type': file.file_type,
                'created_at': file.created_at,
                'children': []
            })
        
        return Response(data)
    
    def _build_execution_tree(self, directory):
        """递归构建执行目录树（包含文件）"""
        children = []
        
        # 添加子目录（只显示执行目录）
        sub_directories = directory.children.filter(is_deleted=False, source_type=UserDirectory.DIR_TYPE_EXECUTION)
        for child in sub_directories:
            children.append(self._build_execution_tree(child))
        
        # 添加执行文件
        files = directory.files.filter(is_deleted=False, source_type=UserFile.FILE_TYPE_EXECUTION)
        for file in files:
            children.append({
                'id': f'file_{file.id}',
                'name': file.filename,
                'path': file.filepath,
                'type': 'file',
                'file_id': file.id,
                'file_size': file.file_size,
                'size_display': file.size_display,
                'file_type': file.file_type,
                'created_at': file.created_at,
                'children': []
            })
        
        return {
            'id': f'dir_{directory.id}',
            'name': directory.name,
            'path': directory.path,
            'type': 'directory',
            'children': children
        }

    def _sync_execution_directory(self, user, user_workspace):
        """同步execution目录文件和目录到数据库"""
        if not os.path.exists(user_workspace):
            return
        
        # 存储已创建的目录，避免重复创建
        created_dirs = {}
        
        import logging
        logger = logging.getLogger(__name__)
            
        for root, dirs, files in os.walk(user_workspace):
            relative_root = os.path.relpath(root, user_workspace)
            if relative_root == '.':
                relative_root = ''
            
            # 同步当前目录（如果不是根目录）
            if relative_root:
                # 标准化路径分隔符为 /
                normalized_path = relative_root.replace(os.sep, '/')
                if normalized_path not in created_dirs:
                    # 获取或创建当前目录及其所有父目录
                    dir_obj = self._ensure_execution_directory_path(user, relative_root, created_dirs)
                    logger.info(f"同步目录: {normalized_path}, dir_obj={dir_obj.id if dir_obj else None}, created_dirs keys={list(created_dirs.keys())}")
            
            # 同步文件
            for filename in files:
                filepath = os.path.join(relative_root, filename) if relative_root else filename
                # 标准化路径分隔符为 /
                filepath = filepath.replace(os.sep, '/')
                full_path = os.path.join(root, filename)
                
                # 检查数据库中是否已存在
                if not UserFile.objects.filter(user=user, filepath=filepath, source_type=UserFile.FILE_TYPE_EXECUTION).exists():
                    file_size = os.path.getsize(full_path)
                    
                    # 获取文件所在的目录
                    directory_obj = None
                    if relative_root:
                        # 标准化路径分隔符
                        lookup_path = relative_root.replace(os.sep, '/')
                        directory_obj = created_dirs.get(lookup_path)
                        logger.info(f"文件 {filename}: lookup_path={lookup_path}, found dir={directory_obj.id if directory_obj else None}")
                    
                    UserFile.objects.create(
                        user=user,
                        directory=directory_obj,
                        filename=filename,
                        filepath=filepath,
                        file_size=file_size,
                        file_type='',
                        source_type=UserFile.FILE_TYPE_EXECUTION
                    )
    
    def _ensure_execution_directory_path(self, user, path, created_dirs):
        """确保目录路径存在，递归创建所有父目录"""
        # 标准化路径分隔符为 /
        path = path.replace(os.sep, '/')
        
        if not path or path in created_dirs:
            return created_dirs.get(path)
        
        # 分割路径
        parts = path.split('/')
        parent_path = None
        parent_obj = None
        
        # 递归创建父目录
        for i in range(len(parts)):
            current_path = '/'.join(parts[:i+1])
            
            if current_path in created_dirs:
                parent_obj = created_dirs[current_path]
                parent_path = current_path
                continue
            
            # 获取或创建当前目录（只查找未删除的，且source_type=execution）
            dir_name = parts[i]
            dir_obj, created = UserDirectory.objects.get_or_create(
                user=user,
                path=current_path,
                source_type=UserDirectory.DIR_TYPE_EXECUTION,
                is_deleted=False,
                defaults={
                    'name': dir_name,
                    'parent': parent_obj
                }
            )
            
            created_dirs[current_path] = dir_obj
            parent_obj = dir_obj
            parent_path = current_path
        
        return created_dirs.get(path)

    def _get_user_data_path(self, user):
        """获取用户数据目录路径"""
        workspace_root = getattr(settings, 'WORKSPACE_ROOT', os.path.join(settings.BASE_DIR.parent, 'workspace'))
        user_workspace = os.path.join(workspace_root, f"user_{user.id}")
        os.makedirs(user_workspace, exist_ok=True)
        return user_workspace
    
    def _get_user_upload_path(self, user):
        """获取用户上传目录路径"""
        user_workspace = self._get_user_data_path(user)
        upload_path = os.path.join(user_workspace, 'upload')
        os.makedirs(upload_path, exist_ok=True)
        return upload_path
    
    def _get_user_execution_path(self, user):
        """获取用户执行目录路径"""
        user_workspace = self._get_user_data_path(user)
        execution_path = os.path.join(user_workspace, 'execution')
        os.makedirs(execution_path, exist_ok=True)
        return execution_path

    def _build_tree(self, directory):
        """递归构建目录树（包含文件）"""
        children = []
        
        # 添加子目录（只显示上传目录，且必须parent指向当前目录）
        sub_directories = directory.children.filter(is_deleted=False, source_type=UserDirectory.DIR_TYPE_UPLOAD)
        for child in sub_directories:
            children.append(self._build_tree(child))
        
        # 添加文件（仅包含当前目录下的上传文件）
        files = directory.files.filter(is_deleted=False, source_type=UserFile.FILE_TYPE_UPLOAD)
        for file in files:
            children.append({
                'id': f'file_{file.id}',
                'name': file.filename,
                'path': file.filepath,
                'type': 'file',
                'file_id': file.id,
                'file_size': file.file_size,
                'size_display': file.size_display,
                'file_type': file.file_type,
                'created_at': file.created_at,
                'children': [],  # 文件节点必须是叶子节点，不能有任何子节点
                'isLeaf': True  # 显式标记为叶子节点
            })
        
        return {
            'id': directory.id,
            'name': directory.name,
            'path': directory.path,
            'type': 'directory',
            'children': children,
            'files_count': len([c for c in children if c.get('type') == 'file']),
            'created_at': directory.created_at
        }

    def _get_user_data_path(self, user):
        """获取用户数据目录路径"""
        workspace_root = getattr(settings, 'WORKSPACE_ROOT', os.path.join(settings.BASE_DIR.parent, 'workspace'))
        user_workspace = os.path.join(workspace_root, f"user_{user.id}")
        os.makedirs(user_workspace, exist_ok=True)
        return user_workspace
    
    def _get_user_upload_path(self, user):
        """获取用户上传目录路径"""
        user_workspace = self._get_user_data_path(user)
        upload_path = os.path.join(user_workspace, 'upload')
        os.makedirs(upload_path, exist_ok=True)
        return upload_path


class UserFileViewSet(viewsets.ModelViewSet):
    """用户文件管理"""
    serializer_class = UserFileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = UserFile.objects.filter(user=self.request.user, is_deleted=False)
        directory_id = self.request.query_params.get('directory_id')
        source_type = self.request.query_params.get('source_type', UserFile.FILE_TYPE_UPLOAD)
        
        # 在preview、download等detail操作中，不过滤source_type，允许访问所有文件
        action_name = self.action if hasattr(self, 'action') else None
        if action_name not in ['preview', 'download', 'soft_delete']:
            queryset = queryset.filter(source_type=source_type)
        
        if directory_id:
            if directory_id == 'root':
                queryset = queryset.filter(directory__isnull=True)
            else:
                queryset = queryset.filter(directory_id=directory_id)
        return queryset

    @action(detail=False, methods=['post'])
    def upload(self, request):
        """上传文件"""
        serializer = FileUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        uploaded_file = serializer.validated_data['file']
        directory_id = serializer.validated_data.get('directory_id')
        directory_uuid = serializer.validated_data.get('directory')  # 支持 UUID 格式
        custom_filepath = serializer.validated_data.get('filepath', '')
        subdirectory = serializer.validated_data.get('subdirectory', '')
        
        # 优先使用 directory UUID，其次使用 directory_id
        if directory_uuid and not directory_id:
            # 如果传入的是 UUID 字符串，尝试查找对应的目录
            try:
                directory = UserDirectory.objects.get(id=directory_uuid, user=request.user, is_deleted=False)
                directory_id = directory.id
            except (UserDirectory.DoesNotExist, ValueError):
                pass
        
        # 获取用户数据目录
        user_data_path = self._get_user_upload_path(request.user)
        
        # 确定文件保存路径
        if subdirectory:
            # 如果指定了子目录（如 attachments），先确保数据库中存在该目录
            directory_obj, created = UserDirectory.objects.get_or_create(
                user=request.user,
                path=subdirectory,
                source_type=UserDirectory.DIR_TYPE_UPLOAD,
                defaults={
                    'name': subdirectory,
                    'parent': None
                }
            )
            directory_id = directory_obj.id
            relative_path = os.path.join(subdirectory, uploaded_file.name)
        elif directory_id:
            directory = UserDirectory.objects.get(id=directory_id, user=request.user, is_deleted=False)
            relative_path = os.path.join(directory.path, uploaded_file.name)
        elif custom_filepath:
            relative_path = custom_filepath
        else:
            relative_path = uploaded_file.name
        
        # 保存物理文件
        full_path = os.path.join(user_data_path, relative_path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        with open(full_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        
        # 获取文件信息
        file_size = os.path.getsize(full_path)
        file_type = uploaded_file.content_type or ''
        
        # 创建数据库记录
        user_file = UserFile.objects.create(
            user=request.user,
            directory_id=directory_id,
            filename=uploaded_file.name,
            filepath=relative_path,
            file_size=file_size,
            file_type=file_type,
            source_type=UserFile.FILE_TYPE_UPLOAD
        )
        
        # 更新执行空间使用量
        self._update_storage_usage(request.user, file_size)
        
        return Response(UserFileSerializer(user_file).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """下载文件"""
        from django.http import FileResponse
        
        user_file = self.get_object()
        file_path = user_file.get_file_path()
        
        if not os.path.exists(file_path):
            return Response({'error': '文件不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        # 返回文件
        response = FileResponse(open(file_path, 'rb'))
        response['Content-Type'] = user_file.file_type or 'application/octet-stream'
        response['Content-Disposition'] = f'inline; filename="{user_file.filename}"'
        return response

    @action(detail=True, methods=['post'])
    def move(self, request, pk=None):
        """移动文件到指定目录"""
        from django.db import transaction
        import logging
        
        logger = logging.getLogger(__name__)
        
        user_file = self.get_object()
        target_directory_id = request.data.get('target_directory')
        
        logger.info(f'[move] start - fileId: {user_file.id}, targetDirId: {target_directory_id}')
        
        try:
            old_directory = user_file.directory
            old_filepath = user_file.filepath
            
            # 获取物理文件路径
            user_data_path = self._get_user_upload_path(request.user)
            old_full_path = os.path.join(user_data_path, old_filepath)
            
            # 处理目标目录
            if target_directory_id:
                # 查找目标目录
                target_dir = UserDirectory.objects.get(
                    id=target_directory_id,
                    user=request.user,
                    is_deleted=False
                )
                # 构建新的相对路径
                new_relative_path = os.path.join(target_dir.path, user_file.filename)
                logger.info(f'[move] found target dir: {target_dir.id}, new path: {new_relative_path}')
            else:
                # 移动到根目录
                new_relative_path = user_file.filename
                logger.info(f'[move] moving to root, new path: {new_relative_path}')
            
            # 检查目标路径是否已存在同名文件
            existing = UserFile.objects.filter(
                user=request.user,
                filepath=new_relative_path,
                is_deleted=False
            ).exclude(id=user_file.id).exists()
            
            if existing:
                logger.warning(f'[move] target path already exists: {new_relative_path}')
                return Response(
                    {'error': '目标位置已存在同名文件'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # 使用事务确保数据库和文件系统一致
            with transaction.atomic():
                # 更新数据库中的文件路径
                user_file.filepath = new_relative_path
                user_file.directory_id = target_directory_id
                user_file.save()
                logger.info(f'[move] database updated - id: {user_file.id}, filepath: {new_relative_path}')
                
                # 移动物理文件
                new_full_path = os.path.join(user_data_path, new_relative_path)
                
                # 确保目标目录存在
                target_dir_path = os.path.dirname(new_full_path)
                if target_dir_path:
                    os.makedirs(target_dir_path, exist_ok=True)
                
                # 移动文件（如果物理文件存在）
                if os.path.exists(old_full_path):
                    import shutil
                    # 如果目标文件已存在，先删除（理论上不会发生，因为上面已检查）
                    if os.path.exists(new_full_path):
                        os.remove(new_full_path)
                    shutil.move(old_full_path, new_full_path)
                    logger.info(f'[move] file moved - from: {old_full_path} to: {new_full_path}')
                    
                    # 清理旧的空目录
                    old_dir_path = os.path.dirname(old_full_path)
                    try:
                        if old_dir_path and old_dir_path != user_data_path:
                            # 只删除空目录
                            os.rmdir(old_dir_path)
                            logger.info(f'[move] cleaned up empty dir: {old_dir_path}')
                    except OSError as e:
                        # 目录非空或其他错误，忽略
                        logger.debug(f'[move] could not remove old dir: {e}')
                else:
                    logger.warning(f'[move] physical file not found: {old_full_path}')
            
            # 刷新对象以确保返回最新数据
            user_file.refresh_from_db()
            logger.info(f'[move] success - file: {user_file.filename}, newDir: {user_file.directory_id}')
            
            return Response({
                'message': '文件移动成功',
                'file': UserFileSerializer(user_file).data
            })
            
        except UserDirectory.DoesNotExist:
            logger.error(f'[move] target directory not found: {target_directory_id}')
            return Response({'error': '目标目录不存在'}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f'[move] error: {str(e)}', exc_info=True)
            # 如果出错，尝试回滚数据库更改
            try:
                user_file.directory = old_directory
                user_file.filepath = old_filepath
                user_file.save()
                logger.info(f'[move] rolled back changes for file: {user_file.id}')
            except:
                pass
            return Response({'error': f'文件移动失败: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def preview(self, request, pk=None):
        """预览文件内容"""
        user_file = self.get_object()
        full_path = user_file.get_file_path()
        
        if not os.path.exists(full_path):
            return Response({'error': '文件不存在'}, status=status.HTTP_404_NOT_FOUND)
        
        # 获取文件大小（MB）
        file_size_mb = user_file.file_size / (1024 * 1024)
        
        # 判断文件类型
        file_ext = os.path.splitext(user_file.filename)[1].lower()
        
        # 图片文件
        image_exts = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg']
        if file_ext in image_exts:
            if file_size_mb > 20:
                return Response({
                    'type': 'image',
                    'can_preview': False,
                    'message': '图片文件大于20MB，无法预览'
                }, status=status.HTTP_200_OK)
            
            # 返回图片URL（使用文件ID）
            return Response({
                'type': 'image',
                'can_preview': True,
                'file_id': user_file.id,
                'file_size': user_file.file_size,
                'size_display': user_file.size_display
            }, status=status.HTTP_200_OK)
        
        # 文本文件（包括生物信息学常见格式）
        text_exts = ['.txt', '.md', '.json', '.xml', '.html', '.css', '.js', '.py', '.java', 
                     '.c', '.cpp', '.h', '.sh', '.yml', '.yaml', '.log', '.csv',
                     '.fa', '.fasta', '.fastq', '.fq']
        # 表格文件（包括生物信息学bed格式）
        table_exts = ['.bed', '.xlsx', '.xls', '.tsv']
        
        if file_ext in text_exts or file_ext in table_exts:
            try:
                with open(full_path, 'r', encoding='utf-8') as f:
                    lines = []
                    for i, line in enumerate(f):
                        if i >= 20:
                            break
                        lines.append(line.rstrip('\n'))
                
                # 判断返回的类型
                file_type = 'table' if file_ext in table_exts else 'text'
                
                return Response({
                    'type': file_type,
                    'can_preview': True,
                    'content': '\n'.join(lines),
                    'total_lines': len(lines),
                    'has_more': len(lines) == 20,
                    'file_ext': file_ext
                }, status=status.HTTP_200_OK)
            except UnicodeDecodeError:
                return Response({
                    'type': 'text',
                    'can_preview': False,
                    'message': '文件编码无法识别'
                }, status=status.HTTP_200_OK)
        
        # 其他文件类型不支持预览
        return Response({
            'type': 'unknown',
            'can_preview': False,
            'message': f'不支持预览 {file_ext} 格式的文件'
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['delete'])
    def soft_delete(self, request, pk=None):
        """软删除文件（仅删除数据库记录）"""
        user_file = self.get_object()
        user_file.is_deleted = True
        user_file.save()
        return Response({'message': '文件已删除'}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def execution_files(self, request):
        """获取执行目录文件列表"""
        queryset = UserFile.objects.filter(
            user=request.user, 
            is_deleted=False,
            source_type=UserFile.FILE_TYPE_EXECUTION
        )
        serializer = UserFileSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def sync(self, request):
        """同步执行目录文件到数据库"""
        user_workspace = self._get_user_execution_path(request.user)
        
        synced_count = 0
        for root, dirs, files in os.walk(user_workspace):
            relative_root = os.path.relpath(root, user_workspace)
            if relative_root == '.':
                relative_root = ''
            
            for filename in files:
                filepath = os.path.join(relative_root, filename) if relative_root else filename
                full_path = os.path.join(root, filename)
                
                # 检查数据库中是否已存在
                if not UserFile.objects.filter(user=request.user, filepath=filepath, source_type=UserFile.FILE_TYPE_EXECUTION).exists():
                    file_size = os.path.getsize(full_path)
                    UserFile.objects.create(
                        user=request.user,
                        filename=filename,
                        filepath=filepath,
                        file_size=file_size,
                        file_type='',
                        source_type=UserFile.FILE_TYPE_EXECUTION
                    )
                    synced_count += 1
        
        # 重新计算执行目录的存储使用量
        execution_files_size = UserFile.objects.filter(
            user=request.user, 
            is_deleted=False,
            source_type=UserFile.FILE_TYPE_EXECUTION
        ).aggregate(total=Sum('file_size'))['total'] or 0
        
        execution_space, _ = ExecutionSpace.objects.get_or_create(user=request.user)
        execution_space.used_storage = execution_files_size
        execution_space.save()
        
        return Response({
            'message': f'同步完成，新增 {synced_count} 个文件',
            'synced_count': synced_count
        })

    def _get_user_data_path(self, user):
        """获取用户数据目录路径"""
        workspace_root = getattr(settings, 'WORKSPACE_ROOT', os.path.join(settings.BASE_DIR.parent, 'workspace'))
        user_workspace = os.path.join(workspace_root, f"user_{user.id}")
        os.makedirs(user_workspace, exist_ok=True)
        return user_workspace
    
    def _get_user_upload_path(self, user):
        """获取用户上传目录路径"""
        user_workspace = self._get_user_data_path(user)
        upload_path = os.path.join(user_workspace, 'upload')
        os.makedirs(upload_path, exist_ok=True)
        return upload_path
    
    def _get_user_execution_path(self, user):
        """获取用户执行目录路径"""
        user_workspace = self._get_user_data_path(user)
        execution_path = os.path.join(user_workspace, 'execution')
        os.makedirs(execution_path, exist_ok=True)
        return execution_path

    def _update_storage_usage(self, user, size_delta):
        """更新存储使用量"""
        execution_space, _ = ExecutionSpace.objects.get_or_create(user=user)
        execution_space.used_storage += size_delta
        execution_space.save()


class ExecutionSpaceViewSet(viewsets.ModelViewSet):
    """执行空间管理"""
    serializer_class = ExecutionSpaceSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_superuser:
            return ExecutionSpace.objects.all()
        return ExecutionSpace.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_space(self, request):
        """获取当前用户的执行空间"""
        space, created = ExecutionSpace.objects.get_or_create(
            user=request.user,
            defaults={
                'workspace_path': f'/workspace/user_{request.user.id}',
                'max_storage': 1073741824  # 1GB
            }
        )
        return Response(ExecutionSpaceSerializer(space).data)

    @action(detail=True, methods=['post'])
    def recalculate_usage(self, request, pk=None):
        """重新计算存储使用量"""
        space = self.get_object()
        total_size = UserFile.objects.filter(
            user=space.user, 
            is_deleted=False
        ).aggregate(total=Sum('file_size'))['total'] or 0
        
        space.used_storage = total_size
        space.save()
        
        return Response(ExecutionSpaceSerializer(space).data)
