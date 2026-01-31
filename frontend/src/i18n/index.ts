/**
 * i18n 配置和初始化
 */
import { createI18n } from 'vue-i18n'
import type { I18n, I18nOptions } from 'vue-i18n'
import zh from './locales/zh'
import en from './locales/en'

// 获取系统或浏览器的语言设置
const getSystemLanguage = (): string => {
  // 1. 首先检查 localStorage 中的保存的语言设置
  const savedLanguage = localStorage.getItem('locale')
  if (savedLanguage) {
    return savedLanguage
  }

  // 2. 检查浏览器语言
  const browserLanguage = navigator.language || navigator.languages?.[0] || 'zh-CN'
  // 将浏览器语言转换为我们支持的语言
  if (browserLanguage.startsWith('en')) {
    return 'en'
  }
  return 'zh'
}

const options: I18nOptions = {
  legacy: false, // 使用 Composition API 模式
  locale: getSystemLanguage(),
  fallbackLocale: 'zh',
  messages: {
    zh,
    en
  }
}

const i18n = createI18n(options) as I18n

export default i18n
