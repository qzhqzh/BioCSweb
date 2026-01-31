# Git 快速参考

## 常用命令

### 初始提交

```bash
# 查看状态
git status

# 添加所有文件
git add .

# 使用 commitizen 提交（推荐）
npm run commit

# 或手动提交
git commit -m "feat: 初始化项目"
```

### 日常开发

```bash
# 创建并切换到新分支
git checkout -b feature/new-feature

# 查看更改
git diff

# 提交更改
npm run commit

# 推送到远程
git push origin feature/new-feature
```

### 更新代码

```bash
# 拉取最新代码
git pull origin main

# 变基（推荐）
git pull --rebase origin main
```

### 生成 Changelog

```bash
# 生成 changelog
npm run changelog

# 发布新版本（自动生成 changelog）
npm version patch  # 0.0.1 -> 0.0.2
npm version minor  # 0.1.0 -> 0.2.0
npm version major  # 1.0.0 -> 2.0.0
```

### 查看历史

```bash
# 查看提交历史
git log --oneline --graph --all

# 查看某个文件的历史
git log --follow -- path/to/file

# 查看某次提交的详情
git show <commit-hash>
```

### 回滚操作

```bash
# 撤销工作区的修改
git checkout -- <file>

# 撤销暂存区的文件
git reset HEAD <file>

# 撤销最后一次提交（保留更改）
git reset --soft HEAD~1

# 撤销最后一次提交（丢弃更改）
git reset --hard HEAD~1

# 撤销某次提交（创建新提交）
git revert <commit-hash>
```

### 分支管理

```bash
# 列出所有分支
git branch -a

# 删除本地分支
git branch -d feature/old-feature

# 删除远程分支
git push origin --delete feature/old-feature

# 重命名分支
git branch -m old-name new-name
```

### 标签管理

```bash
# 创建标签
git tag -a v1.0.0 -m "Release version 1.0.0"

# 推送标签
git push origin v1.0.0

# 推送所有标签
git push origin --tags

# 删除标签
git tag -d v1.0.0
git push origin :refs/tags/v1.0.0
```

## Commit Type 速查

| Type | 说明 | 示例 |
|------|------|------|
| feat | 新功能 | `feat(auth): 添加注册功能` |
| fix | Bug 修复 | `fix(chat): 修复消息重复显示` |
| docs | 文档更新 | `docs: 更新 README` |
| style | 代码格式 | `style: 格式化代码` |
| refactor | 重构 | `refactor(api): 重构认证逻辑` |
| perf | 性能优化 | `perf(db): 优化查询性能` |
| test | 测试 | `test(auth): 添加登录测试` |
| build | 构建系统 | `build: 更新依赖` |
| ci | CI 配置 | `ci: 添加 GitHub Actions` |
| chore | 其他 | `chore: 更新 .gitignore` |
| revert | 回滚 | `revert: 回滚提交 abc123` |

## 配置 Git

```bash
# 配置用户信息
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 配置编辑器
git config --global core.editor "code --wait"

# 配置别名
git config --global alias.st status
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.cm commit
git config --global alias.lg "log --oneline --graph --all"

# 配置默认分支名
git config --global init.defaultBranch main
```
