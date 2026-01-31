# 🚀 多语言国际化部署指南

## 快速启动

### 方法1: Docker Compose（推荐）

```bash
# 在项目根目录执行
docker-compose up --build

# 如果容器已存在，强制重建
docker-compose up --build --force-recreate

# 重启前端容器以应用新依赖
docker-compose restart frontend
```

### 方法2: 本地开发

```bash
# 进入前端目录
cd frontend

# 安装依赖（包括新添加的 vue-i18n）
npm install

# 启动开发服务器
npm run dev

# 应用将运行在 http://localhost:5173
```

## 验证安装

### 步骤1: 检查依赖

```bash
# 查看 package.json 中是否包含 vue-i18n
npm list | grep vue-i18n

# 或者直接查看
cat package.json | grep vue-i18n
```

应该看到: `"vue-i18n": "^9.13.1"`

### 步骤2: 访问应用

打开浏览器访问 `http://localhost:5173`

### 步骤3: 测试语言切换

1. 登录到应用
2. 导航到聊天页面 (ChatView)
3. 在左侧侧边栏找到语言选择器
4. 点击语言选择器，选择 "English"
5. 验证页面文本是否改变为英文
6. 刷新页面，验证语言设置是否被保持

## 文件结构验证

应该看到以下文件已创建：

```bash
# 检查 i18n 文件
ls -la frontend/src/i18n/
# 应该包含: index.ts, locales/zh.ts, locales/en.ts

# 检查组件文件
ls -la frontend/src/components/Language*
# 应该包含: LanguageSwitcher.vue, AppHeader.vue

# 检查 Store 文件
ls -la frontend/src/stores/locale.ts
# 应该存在

# 检查文档
ls -la I18N_*.md
# 应该包含: 3个 markdown 文件
```

## Docker 镜像更新

如果使用 Docker：

### 重建镜像

```bash
# 重建前端镜像
docker-compose build frontend --no-cache

# 重建后端镜像（如需要）
docker-compose build backend --no-cache

# 重新启动所有服务
docker-compose up -d
```

### 查看容器日志

```bash
# 查看前端容器日志
docker-compose logs -f frontend

# 查看后端容器日志
docker-compose logs -f backend

# 查看数据库容器日志
docker-compose logs -f db
```

## 依赖检查

### package.json 应该包含

```json
{
  "dependencies": {
    "vue": "^3.4.15",
    "vue-router": "^4.2.5",
    "pinia": "^2.1.7",
    "vue-i18n": "^9.13.1",  // ← 新增
    "axios": "^1.6.7",
    "markdown-it": "^14.0.0",
    "highlight.js": "^11.9.0",
    "element-plus": "^2.5.6",
    "@element-plus/icons-vue": "^2.3.1"
  }
}
```

### 已验证兼容性

- ✅ Vue 3.4.15
- ✅ Pinia 2.1.7
- ✅ Element Plus 2.5.6
- ✅ TypeScript 5.3.3
- ✅ Vite 5.0.11

## 常见问题解决

### 问题1: `Can't find module 'vue-i18n'`

**解决方案**:
```bash
# 清除 node_modules 和 package-lock.json
rm -rf node_modules package-lock.json

# 重新安装依赖
npm install

# 重启开发服务器
npm run dev
```

### 问题2: 语言切换器不显示

**检查清单**:
1. 确认已登录
2. 确认在 ChatView 页面
3. 检查浏览器控制台是否有错误
4. 清除浏览器缓存后刷新

**调试**:
```bash
# 在浏览器开发者工具中运行
localStorage.getItem('locale')  // 应该返回 'zh' 或 'en'

// 手动切换语言
localStorage.setItem('locale', 'en')
location.reload()  // 刷新页面
```

### 问题3: Docker 中 npm install 失败

**解决方案**:
```bash
# 使用 npm ci 代替 npm install（更可靠）
npm ci

# 或者强制使用国内镜像
npm install --registry https://registry.npmmirror.com
```

### 问题4: 容器中看不到新的翻译

**解决方案**:
```bash
# 强制重建镜像
docker-compose build frontend --no-cache

# 停止并删除容器
docker-compose down

# 重新启动
docker-compose up -d
```

## 性能监控

### 检查翻译加载时间

在浏览器控制台运行:
```javascript
console.time('i18n-init');
// 应用初始化完成后
console.timeEnd('i18n-init');
// 应该在 100ms 以内
```

### 查看翻译键统计

```javascript
// 在浏览器控制台运行
import { useI18n } from 'vue-i18n'
const { locale, messages } = useI18n()
console.log('Current Locale:', locale.value)
console.log('Total Keys:', Object.keys(messages[locale.value]).length)
```

## 备份和恢复

### 备份当前配置

```bash
# 备份翻译文件
cp -r frontend/src/i18n frontend/src/i18n.backup

# 备份 Store
cp frontend/src/stores/locale.ts frontend/src/stores/locale.ts.backup
```

### 恢复到之前版本

```bash
# 恢复翻译文件
rm -rf frontend/src/i18n
cp -r frontend/src/i18n.backup frontend/src/i18n

# 恢复 Store
cp frontend/src/stores/locale.ts.backup frontend/src/stores/locale.ts

# 重启应用
npm run dev
```

## 网络问题处理

如果 npm install 因网络问题失败：

### 使用缓存

```bash
# 使用 npm 缓存
npm install --prefer-offline

# 或者清除缓存后重试
npm cache clean --force
npm install
```

### 使用国内镜像

```bash
# 设置淘宝镜像
npm config set registry https://registry.npmmirror.com

# 验证设置
npm config get registry

# 重新安装
npm install
```

## 版本控制

### 提交到 Git

```bash
# 添加新文件
git add frontend/src/i18n
git add frontend/src/stores/locale.ts
git add frontend/src/components/Language*
git add I18N_*.md

# 提交
git commit -m "feat: add i18n (internationalization) support

- Add vue-i18n v9.13.1 dependency
- Create i18n configuration and translation files (zh + en)
- Create LanguageSwitcher and AppHeader components
- Create locale state management store
- Integrate i18n into ChatView
- Add comprehensive documentation"

# 推送
git push origin main
```

## 部署到生产环境

### 构建优化版本

```bash
# 生产构建
npm run build

# 检查输出大小
ls -lh dist/

# 预览生产构建
npm run preview
```

### 确保生产就绪

- [ ] 所有翻译键都已定义
- [ ] 没有控制台错误
- [ ] 语言切换正常工作
- [ ] localStorage 正确保存设置
- [ ] 性能满足要求

## 监控和日志

### 启用调试模式

```typescript
// 在 i18n/index.ts 中
const options = {
  legacy: false,
  locale: getSystemLanguage(),
  fallbackLocale: 'zh',
  messages: { zh, en },
  // 启用调试
  silentTranslationWarn: false,
  silentFallbackWarn: false,
  missingWarn: true,
  fallbackWarn: true
}
```

### 查看翻译缺失警告

在浏览器控制台，应该看不到 i18n 相关的警告（如果有则说明有翻译键缺失）。

## 自动化测试

### 运行现有测试

```bash
# 运行单元测试
npm run test

# 运行 UI 测试
npm run test:ui

# 生成覆盖率报告
npm run test:coverage
```

### 添加 i18n 测试

测试框架已经配置，可以为 i18n 功能添加测试。

## 总结

| 任务 | 完成度 | 下一步 |
|------|--------|------|
| 安装依赖 | ✅ 100% | docker-compose up |
| 核心配置 | ✅ 100% | 等待容器启动 |
| UI 组件 | ✅ 100% | 测试语言切换 |
| 文档 | ✅ 100% | 参考迁移指南 |
| 页面迁移 | 🟡 20% | 逐步完成剩余页面 |

---

**更新日期**: 2024-02-01  
**状态**: ✅ 准备就绪  
**维护者**: 开发团队

