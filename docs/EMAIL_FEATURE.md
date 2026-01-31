# 邮件功能说明

## 功能概述

BioCS 系统集成了完整的邮件通知功能，用于用户账号管理和密码安全。

## 功能特性

### 1. 用户注册自动发送初始密码

- 用户注册时只需提供**用户名**和**邮箱**
- 系统自动生成**12位强密码**（包含大小写字母、数字和特殊字符）
- 初始密码通过邮件发送到注册邮箱
- 用户使用邮件中的密码首次登录后，可在个人资料页修改密码

**安全优势**：
- 避免用户设置弱密码
- 确保初始密码强度符合安全标准
- 密码通过加密邮件传输，不在前端明文传递

### 2. 密码重置功能

- 在登录页面点击"忘记密码？"
- 输入注册邮箱
- 系统生成新的随机密码并发送到邮箱
- 使用新密码登录后可在个人资料页修改

**安全特性**：
- 不会透露邮箱是否存在（防止用户枚举攻击）
- 新密码立即生效，旧密码失效
- 发送密码修改通知邮件

### 3. 修改密码功能

- 登录后在个人资料页面修改密码
- 需要验证当前密码
- 新密码至少8位
- 修改成功后发送通知邮件

## 邮件配置

### SMTP 服务器配置

使用 163 邮箱 SMTP 服务：

```
SMTP 服务器: smtp.163.com
端口: 465
加密方式: SSL
```

### 环境变量配置

在 `backend/.env` 文件中配置（此文件不会提交到 Git）：

```env
EMAIL_HOST=smtp.163.com
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=biocs26@163.com
EMAIL_HOST_PASSWORD=你的授权码
```

**注意**：
- `EMAIL_HOST_PASSWORD` 是邮箱的**授权码**，不是邮箱登录密码
- 163 邮箱授权码获取：邮箱设置 → 账户 → POP3/SMTP/IMAP → 开启服务 → 获取授权码

### 配置模板

参考 `backend/.env.example` 文件获取配置模板：

```env
EMAIL_HOST=smtp.163.com
EMAIL_PORT=465
EMAIL_USE_SSL=True
EMAIL_HOST_USER=your-email@163.com
EMAIL_HOST_PASSWORD=your-email-authorization-code
```

## API 接口

### 1. 用户注册

**端点**: `POST /api/auth/register/`

**请求体**:
```json
{
  "username": "testuser",
  "email": "user@example.com"
}
```

**响应**:
```json
{
  "message": "注册成功！初始密码已发送到您的邮箱"
}
```

### 2. 密码重置

**端点**: `POST /api/auth/reset-password/`

**请求体**:
```json
{
  "email": "user@example.com"
}
```

**响应**:
```json
{
  "message": "新密码已发送到您的邮箱"
}
```

### 3. 修改密码

**端点**: `POST /api/auth/change-password/`

**请求头**: 需要 JWT Token 认证

**请求体**:
```json
{
  "old_password": "currentpassword",
  "new_password": "newpassword123"
}
```

**响应**:
```json
{
  "message": "密码修改成功"
}
```

## 邮件模板

### 注册欢迎邮件

```
主题: 欢迎注册 BioCS AI 助手

您好！

感谢您注册 BioCS AI 助手。您的账号已创建成功！

用户名: [username]
初始密码: [password]

请使用以上信息登录系统。为了您的账号安全，建议首次登录后立即修改密码。

祝您使用愉快！

BioCS 团队
```

### 密码重置邮件

```
主题: BioCS 密码重置

您好！

您的密码已重置成功。

用户名: [username]
新密码: [password]

请使用新密码登录系统，并及时修改为您自己的密码。

如果这不是您本人的操作，请立即联系管理员。

BioCS 团队
```

### 密码修改通知

```
主题: BioCS 密码修改通知

您好！

您的账号密码已在 [时间] 被修改。

用户名: [username]

如果这不是您本人的操作，请立即联系管理员。

BioCS 团队
```

## 测试

### 测试邮件发送

使用提供的测试脚本：

```bash
# 在 Docker 容器中运行
docker exec biocsweb-backend-1 python test_email.py

# 或者在容器内运行
docker exec -it biocsweb-backend-1 bash
python test_email.py
```

### 修改测试邮箱

编辑 `backend/test_email.py`，修改测试邮箱地址：

```python
test_email = "your-test-email@example.com"  # 改为你的测试邮箱
```

## 故障排除

### 邮件发送失败

1. **检查网络连接**
   - 确保服务器可以访问 smtp.163.com:465

2. **检查授权码**
   - 确认使用的是授权码，而不是邮箱登录密码
   - 授权码在 163 邮箱设置中获取

3. **检查环境变量**
   ```bash
   docker exec biocsweb-backend-1 python -c "from django.conf import settings; print(f'Host: {settings.EMAIL_HOST}'); print(f'User: {settings.EMAIL_HOST_USER}')"
   ```

4. **查看详细错误**
   - 检查 Django 日志
   - 在 settings.py 中临时启用 EMAIL_BACKEND 调试：
     ```python
     EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # 输出到控制台
     ```

### 邮件收不到

1. **检查垃圾邮件文件夹**
   - 邮件可能被误判为垃圾邮件

2. **检查邮箱地址**
   - 确认邮箱地址拼写正确

3. **等待延迟**
   - SMTP 发送可能有几分钟延迟

## 安全建议

1. **不要将 .env 文件提交到 Git**
   - `.env` 已在 `.gitignore` 中配置
   - 仅提交 `.env.example` 作为配置模板

2. **定期更换授权码**
   - 建议每季度更换一次邮箱授权码

3. **使用强密码策略**
   - 系统生成的密码默认12位，包含大小写字母、数字和特殊字符
   - 可在 `accounts/emails.py` 中调整密码生成规则

4. **监控邮件发送**
   - 监控异常的邮件发送频率
   - 防止邮件发送被滥用

## 源码位置

- **邮件工具函数**: `backend/accounts/emails.py`
- **注册视图**: `backend/accounts/views.py` - `RegisterView`
- **密码重置视图**: `backend/accounts/views.py` - `reset_password_view`
- **密码修改视图**: `backend/accounts/views.py` - `change_password_view`
- **前端注册页面**: `frontend/src/views/RegisterView.vue`
- **前端密码重置页面**: `frontend/src/views/ResetPasswordView.vue`
- **前端个人资料页**: `frontend/src/views/ProfileView.vue`
- **测试脚本**: `backend/test_email.py`

## 后续改进

- [ ] 添加邮件发送队列（使用 Celery）
- [ ] 邮件模板使用 HTML 格式
- [ ] 支持多语言邮件
- [ ] 邮件发送失败重试机制
- [ ] 邮件发送日志记录
