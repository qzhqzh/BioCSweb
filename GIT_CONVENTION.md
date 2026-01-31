# Git Commit 规范

本项目使用 [Conventional Commits](https://www.conventionalcommits.org/zh-hans/) 规范。

## Commit 消息格式

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type 类型

必须是以下之一：

- **feat**: 新功能
- **fix**: 修复 bug
- **docs**: 仅文档更改
- **style**: 不影响代码含义的更改（空格、格式化、缺少分号等）
- **refactor**: 既不修复 bug 也不添加功能的代码更改
- **perf**: 提高性能的代码更改
- **test**: 添加缺失的测试或纠正现有测试
- **build**: 影响构建系统或外部依赖的更改（npm, docker, vite 等）
- **ci**: 对 CI 配置文件和脚本的更改
- **chore**: 其他不修改 src 或 test 文件的更改
- **revert**: 回滚之前的 commit

### Scope 范围

可选，指定提交影响的范围：

- **auth**: 认证相关
- **chat**: 聊天功能
- **ui**: 用户界面
- **api**: API 接口
- **db**: 数据库
- **docker**: Docker 配置
- **deps**: 依赖更新

### Subject 主题

简短描述，不超过 50 个字符：

- 使用祈使句、现在时："change" 而不是 "changed" 或 "changes"
- 首字母小写
- 结尾不加句号

### Body 正文

可选，详细描述：

- 使用祈使句、现在时
- 包含修改的动机和与之前行为的对比

### Footer 页脚

可选，放置 Breaking Changes 和关闭的 Issue：

- **Breaking Changes**: 以 `BREAKING CHANGE:` 开头
- **Closes**: 关闭的 issue，如 `Closes #123, #456`

## 示例

### 新功能

```
feat(auth): 添加用户登录功能

实现了基于 JWT 的用户登录系统，支持：
- 用户名/密码登录
- Token 自动刷新
- 记住登录状态

Closes #12
```

### 修复 Bug

```
fix(chat): 修复消息发送失败的问题

当网络不稳定时，消息可能发送失败但没有错误提示。
现在添加了重试机制和错误提示。

Fixes #45
```

### 重大变更

```
feat(api): 更改 API 响应格式

BREAKING CHANGE: 登录接口的响应格式已更改，现在返回 { user, tokens } 而不是直接返回 tokens。

迁移指南：
- 旧格式: { access, refresh }
- 新格式: { user: {...}, tokens: { access, refresh } }
```

## 使用 Commitizen

推荐使用 commitizen 工具来标准化提交：

### 安装

```bash
npm install
```

### 提交代码

```bash
# 使用 commitizen
npm run commit

# 或者使用 git cz（如果全局安装了 commitizen）
git cz
```

这将启动交互式提交界面，引导你填写规范的提交信息。

## 生成 Changelog

```bash
# 自动生成 CHANGELOG.md
npm run changelog

# 在版本发布时自动生成
npm version patch  # 补丁版本 0.0.x
npm version minor  # 次版本 0.x.0
npm version major  # 主版本 x.0.0
```

## Git 工作流

### 1. 创建功能分支

```bash
git checkout -b feature/user-profile
```

### 2. 开发并提交

```bash
git add .
npm run commit  # 使用 commitizen
```

### 3. 推送到远程

```bash
git push origin feature/user-profile
```

### 4. 创建 Pull Request

在 GitHub/GitLab 上创建 PR，等待代码审查。

### 5. 合并到主分支

审查通过后合并到 main/master 分支。

## 分支命名规范

- **feature/**: 新功能分支，如 `feature/chat-ui`
- **fix/**: 修复分支，如 `fix/login-error`
- **docs/**: 文档分支，如 `docs/api-guide`
- **refactor/**: 重构分支，如 `refactor/auth-service`
- **test/**: 测试分支，如 `test/chat-integration`

## 版本号规范

遵循语义化版本（SemVer）：

- **主版本号（MAJOR）**: 不兼容的 API 修改
- **次版本号（MINOR）**: 向下兼容的功能新增
- **修订号（PATCH）**: 向下兼容的问题修正

示例：`1.2.3`
- 1: 主版本
- 2: 次版本  
- 3: 修订号
