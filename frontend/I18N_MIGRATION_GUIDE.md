# BioCSweb 多语言国际化 (i18n) 迁移指南

## 🎯 完成状态

### ✅ 已完成
- [x] 安装 vue-i18n 依赖
- [x] 创建 i18n 配置文件 (`src/i18n/index.ts`)
- [x] 创建中文翻译文件 (`src/i18n/locales/zh.ts`) - 包含200+个翻译键
- [x] 创建英文翻译文件 (`src/i18n/locales/en.ts`) - 包含200+个翻译键
- [x] 集成 i18n 到主应用 (`main.ts`)
- [x] 创建语言切换 Store (`stores/locale.ts`)
- [x] 创建语言切换组件 (`components/LanguageSwitcher.vue`)
- [x] 创建应用头部组件 (`components/AppHeader.vue`)
- [x] 更新 LoginView.vue 中的硬编码文本

### 🔄 进行中
- [ ] 更新所有视图文件中的硬编码文本

### ⏳ 待处理
- [ ] 完成表单验证消息的国际化
- [ ] 测试多语言切换功能

## 📋 翻译键参考

### 认证相关 (auth.*)
```
auth.login           登录
auth.register        注册
auth.resetPassword   重置密码
auth.forgotPassword  忘记密码？
auth.username        用户名
auth.email           邮箱
auth.password        密码
auth.confirmPassword 确认密码
auth.loginSuccess    登录成功
auth.loginFailed     登录失败...
auth.registerSuccess 注册成功...
auth.registerFailed  注册失败...
auth.logoutSuccess   已退出登录
auth.profile         个人资料
auth.settings        设置
auth.changePassword  修改密码
```

### 通用按钮 (common.*)
```
common.save      保存
common.cancel    取消
common.delete    删除
common.edit      编辑
common.add       添加
common.create    创建
common.update    更新
common.search    搜索
common.refresh   刷新
common.confirm   确认
common.close     关闭
common.back      返回
common.submit    提交
common.reset     重置
common.download  下载
common.upload    上传
common.preview   预览
common.move      移动
common.copy      复制
common.logout    退出登录
common.language  语言
```

### 聊天相关 (chat.*)
```
chat.conversations              对话列表
chat.newConversation           新建对话
chat.message                   消息
chat.send                      发送
chat.apiConfigurations         API 配置
chat.testApi                   测试 API
chat.attachments               附件
chat.files                     文件
chat.mention                   @提及
```

### 数据管理 (dataManagement.*)
```
dataManagement.files           文件
dataManagement.directories     目录
dataManagement.fileManagement  文件管理
dataManagement.newDirectory    新建目录
dataManagement.uploadFile      上传文件
dataManagement.deleteFile      删除文件
dataManagement.previewFile     预览文件
dataManagement.downloadFile    下载文件
dataManagement.rootDirectory   根目录
```

### 页面标题 (pages.*)
```
pages.login         登录
pages.register      注册
pages.chat         聊天
pages.dataManagement 数据管理
pages.profile      个人资料
```

### 导航 (nav.*)
```
nav.home            首页
nav.chat            聊天
nav.dataManagement  数据管理
nav.profile         个人资料
nav.settings        设置
```

## 🔧 如何使用

### 在模板中使用翻译
```vue
<!-- 直接文本 -->
<p>{{ $t('auth.login') }}</p>

<!-- 属性值 -->
<el-input :placeholder="$t('auth.username')" />

<!-- 条件渲染 -->
<span v-if="ready">{{ $t('messages.greeting') }}</span>
```

### 在脚本中使用翻译
```typescript
import { useI18n } from 'vue-i18n'

export default {
  setup() {
    const { t } = useI18n()
    
    const message = t('auth.loginSuccess')
    console.log(message)  // 输出: 登录成功
    
    return { t }
  }
}
```

### 在表单验证中使用翻译
```typescript
const { t } = useI18n()

const rules: FormRules = {
  username: [
    { required: true, message: t('auth.username'), trigger: 'blur' }
  ]
}
```

### 使用 ElMessage 时的翻译
```typescript
import { ElMessage } from 'element-plus'
import { useI18n } from 'vue-i18n'

const { t } = useI18n()

// 登录成功
ElMessage.success(t('auth.loginSuccess'))

// 操作失败
ElMessage.error(t('errors.networkError'))
```

## 📁 文件结构

```
frontend/
├── src/
│   ├── i18n/
│   │   ├── index.ts                    # i18n 配置入口
│   │   └── locales/
│   │       ├── zh.ts                  # 中文翻译（200+个键）
│   │       └── en.ts                  # 英文翻译（200+个键）
│   ├── stores/
│   │   └── locale.ts                  # 语言状态管理
│   ├── components/
│   │   ├── LanguageSwitcher.vue       # 语言切换按钮
│   │   └── AppHeader.vue              # 应用顶部导航（包含语言切换）
│   ├── main.ts                         # 已集成 i18n
│   └── views/
│       ├── LoginView.vue              # ✅ 已完成 i18n
│       ├── RegisterView.vue           # ⏳ 待迁移
│       ├── ResetPasswordView.vue      # ⏳ 待迁移
│       ├── ChatView.vue               # ⏳ 待迁移（优先级高）
│       ├── DataManagementView.vue     # ⏳ 待迁移（优先级高）
│       └── ProfileView.vue            # ⏳ 待迁移
```

## 🔄 迁移步骤指南

### 步骤1：在组件中导入 i18n
```typescript
import { useI18n } from 'vue-i18n'

export default {
  setup() {
    const { t } = useI18n()
    return { t }
  }
}
```

### 步骤2：在模板中替换硬编码文本
**替换前：**
```vue
<el-button>登录</el-button>
<p>{{ message }}</p>
<span>欢迎，{{ username }}</span>
```

**替换后：**
```vue
<el-button>{{ t('auth.login') }}</el-button>
<p>{{ message }}</p>
<span>{{ t('messages.welcome') }}，{{ username }}</span>
```

### 步骤3：替换属性绑定
**替换前：**
```vue
<el-input placeholder="用户名" />
<el-message :title="`${name} 登录成功`" />
```

**替换后：**
```vue
<el-input :placeholder="t('auth.username')" />
<el-message :title="`${name} ${t('auth.loginSuccess')}`" />
```

### 步骤4：处理动态翻译
对于需要动态参数的翻译（如名字、数字等），使用 JavaScript 模板字符串：

```vue
<!-- ✅ 推荐：在模板中使用表达式 -->
<p>{{ $t('messages.conditionMessage', { count: files.length }) }}</p>

<!-- 或在脚本中拼接 -->
<p>{{ files.length }} {{ $t('messages.conditionMessage') }}</p>
```

## 🎨 样式和主题

语言切换不影响样式。样式完全独立管理。

## 🧪 测试多语言功能

1. 打开应用，右上角应该看到语言切换按钮
2. 点击语言切换按钮选择"English"
3. 页面上所有文本应该切换为英文
4. 刷新页面，应该保持英文（因为已保存到 localStorage）
5. 再次切换为"中文"，验证切换功能

## ❓ FAQ

### Q: 如何添加新的翻译键？
A: 在 `src/i18n/locales/zh.ts` 和 `src/i18n/locales/en.ts` 中添加相应的键值对。

### Q: 如何支持更多语言？
A: 
1. 在 `src/i18n/locales/` 目录创建新的语言文件（如 `ja.ts`）
2. 在 `src/i18n/index.ts` 的 `messages` 对象中添加新语言
3. 在 `src/stores/locale.ts` 中更新 `SUPPORTED_LOCALES` 数组

### Q: 表单验证消息怎么国际化？
A: 在表单规则中使用 `t()` 函数：
```typescript
const rules: FormRules = {
  username: [
    { required: true, message: t('validation.required'), trigger: 'blur' }
  ]
}
```

### Q: 如何处理复数形式（如 "1个文件" vs "2个文件"）？
A: 在模板中手动处理：
```vue
<span>{{ count }} {{ count === 1 ? $t('common.file') : $t('common.files') }}</span>
```

## 📞 支持

如有问题，请参考 Vue i18n 官方文档：
https://vue-i18n.intlify.dev/

