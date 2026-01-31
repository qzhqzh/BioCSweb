"""Accounts app serializers"""
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'avatar', 'bio', 'created_at')
        read_only_fields = ('id', 'created_at')

class UserRegistrationSerializer(serializers.ModelSerializer):
    """用户注册序列化器（密码由系统生成并发送到邮箱）"""
    
    class Meta:
        model = User
        fields = ('username', 'email')
    
    def validate_email(self, value):
        """验证邮箱是否已被使用"""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("该邮箱已被注册")
        return value

class UserUpdateSerializer(serializers.ModelSerializer):
    """用户更新序列化器"""
    class Meta:
        model = User
        fields = ('email', 'avatar', 'bio')
