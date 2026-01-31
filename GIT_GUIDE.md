# Git 和 Changelog 使用指南

## 快速开始

### 1. 日常提交代码

使用 Commitizen 交互式提交（推荐）：

```bash
# 添加更改的文件
git add .

# 使用交互式提交工具
npm run commit
```

这将启动交互式界面，按照提示选择：
1. **Type**: 选择提交类型（feat, fix, docs 等）
2. **Scope**: 输入影响范围（auth, chat, ui 等，可选）
3. **Subject**: 简短描述（不超过 50 字符）
4. **Body**: 详细描述（可选）
5. **Breaking Changes**: 是否有破坏性更改（可选）
6. **Issues**: 关闭的 issue（可选）

### 2. 手动提交（遵循规范）

```bash
git add .
git commit -m "feat(auth): 添加用户登录功能"
```

### 3. 查看提交历史

```bash
# 简洁视图
git log --oneline

# 图形化视图
git log --oneline --graph --all

# 查看最近 5 次提交
git log --oneline -5
```

### 4. 生成 Changelog

```bash
# 手动生成
npm run changelog

# 发布新版本时自动生成
npm version patch  # 0.1.0 -> 0.1.1
npm version minor  # 0.1.0 -> 0.2.0
npm version major  # 1.0.0 -> 2.0.0
```

## 提交类型说明

### feat - 新功能

为用户添加新功能。

```bash
git commit -m "feat(chat): 添加消息搜索功能"
git commit -m "feat(ui): 添加深色模式"
```

### fix - Bug 修复

修复用户遇到的问题。

```bash
git commit -m "fix(auth): 修复登录超时问题"
git commit -m "fix(chat): 修复消息发送失败不重试"
```

### docs - 文档

只修改文档，不涉及代码。

```bash
git commit -m "docs: 更新 API 文档"
git commit -m "docs(readme): 添加安装说明"
```

### style - 代码格式

不影响代码功能的格式调整。

```bash
git commit -m "style: 统一代码缩进"
git commit -m "style(frontend): 格式化 Vue 组件"
```

### refactor - 重构

既不是新功能也不是 bug 修复的代码改动。

```bash
git commit -m "refactor(auth): 重构认证逻辑"
git commit -m "refactor(api): 简化 API 调用"
```

### perf - 性能优化

提升性能的代码修改。

```bash
git commit -m "perf(db): 优化数据库查询"
git commit -m "perf(chat): 减少消息列表渲染时间"
```

### test - 测试

添加或修改测试代码。

```bash
git commit -m "test(auth): 添加登录单元测试"
git commit -m "test: 增加测试覆盖率"
```

### build - 构建

影响构建系统或依赖的更改。

```bash
git commit -m "build: 升级 Vue 到 3.4"
git commit -m "build(docker): 优化镜像大小"
```

### ci - CI/CD

修改 CI 配置文件或脚本。

```bash
git commit -m "ci: 添加 GitHub Actions"
git commit -m "ci: 配置自动部署"
```

### chore - 其他

不修改 src 或 test 的其他更改。

```bash
git commit -m "chore: 更新 .gitignore"
git commit -m "chore(deps): 更新依赖"
```

## 实际场景示例

### 场景 1: 开发新功能

```bash
# 1. 创建功能分支
git checkout -b feature/message-search

# 2. 开发并提交
git add .
npm run commit
# 选择: feat
# Scope: chat
# Subject: 添加消息搜索功能
# Body: 用户可以通过关键词搜索历史消息

# 3. 推送到远程
git push origin feature/message-search
```

### 场景 2: 修复 Bug

```bash
# 1. 创建修复分支
git checkout -b fix/login-timeout

# 2. 修复并提交
git add .
git commit -m "fix(auth): 修复登录超时导致无法自动刷新 token 的问题

当用户登录超过 24 小时后，token 过期但 refresh token 仍然有效时，
系统没有自动刷新 token，导致用户需要重新登录。

现在添加了自动刷新逻辑。

Fixes #42"

# 3. 推送并创建 PR
git push origin fix/login-timeout
```

### 场景 3: 更新文档

```bash
git add README.md
git commit -m "docs: 更新部署文档，添加 Docker 部署说明"
```

### 场景 4: 重构代码

```bash
git add backend/chat/
git commit -m "refactor(chat): 重构消息处理逻辑

将消息处理逻辑从视图层移到服务层，提高代码可维护性和可测试性。

- 创建 MessageService 类
- 将业务逻辑从 views.py 移到 services.py
- 添加单元测试"
```

### 场景 5: 发布新版本

```bash
# 1. 确保所有改动已提交
git status

# 2. 发布补丁版本（bug 修复）
npm version patch
# 自动执行：生成 changelog -> 提交 -> 创建 tag

# 3. 推送到远程
git push origin master --tags

# 或发布次版本（新功能）
npm version minor

# 或发布主版本（破坏性更改）
npm version major
```

## 分支管理

### 主要分支

- **master/main**: 生产分支，始终保持可部署状态
- **develop**: 开发分支，包含最新开发代码

### 临时分支

- **feature/**: 功能分支，如 `feature/user-avatar`
- **fix/**: 修复分支，如 `fix/login-bug`
- **hotfix/**: 紧急修复，如 `hotfix/security-patch`

### 工作流程

```bash
# 1. 从 master 创建功能分支
git checkout master
git pull origin master
git checkout -b feature/new-feature

# 2. 开发并提交
# ... 多次提交 ...

# 3. 保持与 master 同步
git checkout master
git pull origin master
git checkout feature/new-feature
git rebase master

# 4. 推送到远程
git push origin feature/new-feature

# 5. 创建 Pull Request（在 GitHub/GitLab）

# 6. 合并后删除分支
git checkout master
git pull origin master
git branch -d feature/new-feature
```

## Changelog 格式

生成的 CHANGELOG.md 将按照以下格式：

```markdown
# Changelog

## [1.1.0] - 2026-02-01

### Features
- **auth**: 添加用户登录功能 (abc123)
- **chat**: 添加消息搜索 (def456)

### Bug Fixes
- **chat**: 修复消息发送失败 (ghi789)

### Performance
- **db**: 优化查询性能 (jkl012)

## [1.0.0] - 2026-01-31

### Features
- 初始版本发布
```

## 常见问题

### Q: 如何修改上一次提交？

```bash
# 修改提交信息
git commit --amend -m "新的提交信息"

# 添加遗漏的文件到上一次提交
git add forgotten_file.txt
git commit --amend --no-edit
```

### Q: 如何撤销提交？

```bash
# 撤销提交但保留更改
git reset --soft HEAD~1

# 撤销提交并丢弃更改
git reset --hard HEAD~1

# 创建反向提交（推荐用于已推送的提交）
git revert HEAD
```

### Q: 提交格式检查失败怎么办？

确保提交消息符合以下格式：

```
<type>(<scope>): <subject>
```

示例：
```bash
✅ 正确: feat(auth): 添加登录功能
❌ 错误: add login
❌ 错误: feat: 添加登录功能。  # 不要句号
❌ 错误: Feat(auth): 添加登录  # type 必须小写
```

### Q: 如何查看某个文件的修改历史？

```bash
# 查看文件的提交历史
git log -- path/to/file

# 查看文件的每次修改内容
git log -p -- path/to/file

# 查看谁修改了这个文件
git blame path/to/file
```

## 团队协作最佳实践

1. **提交前先拉取**: `git pull --rebase`
2. **频繁小提交**: 每个提交只做一件事
3. **清晰的提交信息**: 让别人能理解你做了什么
4. **代码审查**: 通过 Pull Request 进行代码审查
5. **保持 master 稳定**: 不直接在 master 上开发
6. **及时更新文档**: 功能更改后及时更新文档
7. **使用 tag**: 每个发布版本打一个 tag

## 相关文档

- [GIT_CONVENTION.md](GIT_CONVENTION.md) - 完整的 Git 提交规范
- [GIT_QUICK_REF.md](GIT_QUICK_REF.md) - Git 命令速查表
- [CHANGELOG.md](CHANGELOG.md) - 项目变更日志
