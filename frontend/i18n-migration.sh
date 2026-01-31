#!/bin/bash
#  i18n 整合脚本 - 将前端所有硬编码中文替换为翻译键

# 说明：此脚本展示了如何使用 sed 或其他工具批量替换硬编码中文
# 实际替换应该在 IDE 中进行以确保准确性

# 硬编码中文替换映射表

# 登录页面 (LoginView.vue) - 已完成 ✓
# 还需要：
# - 表单验证消息使用 i18n 动态生成

# 注册页面 (RegisterView.vue) - 待处理
# [第4行] "注册 BioCS" -> $t('pages.register')
# [第5行] "创建您的 AI 助手账号" -> $t('pages.register') + subtitle
# [第12行] "用户名" -> $t('auth.username')
# [第39行] "初始密码将发送到您的邮箱" -> $t('auth.registerSuccess')
# [第47行] "注册" -> $t('auth.register')
# [第55行] "立即登录" -> $t('auth.login')

# 重置密码页面 (ResetPasswordView.vue) - 待处理

# 聊天页面 (ChatView.vue) - 待处理
# [第4行] "数据管理" -> $t('nav.dataManagement')
# [第6行] "新建对话" -> $t('chat.newConversation')
# 等等...

# 数据管理页面 (DataManagementView.vue) - 待处理

# 个人资料页面 (ProfileView.vue) - 待处理

echo "i18n 整合进行中..."
echo "请按照上述映射表在 IDE 中进行替换"
echo "或使用其他自动化工具"
