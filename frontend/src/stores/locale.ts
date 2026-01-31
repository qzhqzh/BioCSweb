/**
 * 语言设置 Store
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'

export const useLocaleStore = defineStore('locale', () => {
  const { locale } = useI18n()
  
  // 支持的语言列表
  const SUPPORTED_LOCALES = ['zh', 'en']
  
  // 当前语言
  const currentLocale = ref<string>(locale.value)
  
  // 语言标签
  const localeLabels: Record<string, string> = {
    zh: '中文',
    en: 'English'
  }
  
  // 获取语言标签
  const getCurrentLocaleLabel = computed(() => localeLabels[currentLocale.value] || '中文')
  
  // 获取支持的语言列表
  const getLocales = computed(() => 
    SUPPORTED_LOCALES.map(lang => ({
      code: lang,
      label: localeLabels[lang]
    }))
  )
  
  // 切换语言
  const setLocale = (newLocale: string) => {
    if (SUPPORTED_LOCALES.includes(newLocale)) {
      currentLocale.value = newLocale
      locale.value = newLocale as any
      // 持久化到 localStorage
      localStorage.setItem('locale', newLocale)
    }
  }
  
  // 切换到中文
  const setZh = () => setLocale('zh')
  
  // 切换到英文
  const setEn = () => setLocale('en')
  
  // 获取下一个语言
  const toggleLocale = () => {
    const currentIndex = SUPPORTED_LOCALES.indexOf(currentLocale.value)
    const nextIndex = (currentIndex + 1) % SUPPORTED_LOCALES.length
    setLocale(SUPPORTED_LOCALES[nextIndex])
  }
  
  return {
    currentLocale,
    SUPPORTED_LOCALES,
    localeLabels,
    getCurrentLocaleLabel,
    getLocales,
    setLocale,
    setZh,
    setEn,
    toggleLocale
  }
})
