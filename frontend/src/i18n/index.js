import { createI18n } from 'vue-i18n'
import { Quasar } from 'quasar'
import quasarEn from 'quasar/lang/en-US'
import quasarRu from 'quasar/lang/ru'
import en from './en'
import ru from './ru'

export const LOCALE_STORAGE_KEY = 'music-catalog-locale'
export const SUPPORTED_LOCALES = ['en', 'ru']

const quasarLangByLocale = {
  en: quasarEn,
  ru: quasarRu,
}

export function detectLocale() {
  try {
    const saved = localStorage.getItem(LOCALE_STORAGE_KEY)
    if (SUPPORTED_LOCALES.includes(saved)) return saved
  } catch {
    /* ignore */
  }
  const browser = (typeof navigator !== 'undefined' && navigator.language
    ? navigator.language
    : 'en'
  )
    .toLowerCase()
    .slice(0, 2)
  return SUPPORTED_LOCALES.includes(browser) ? browser : 'en'
}

export function applyQuasarLang(locale) {
  const pack = quasarLangByLocale[locale] || quasarEn
  Quasar.lang.set(pack)
}

export function setAppLocale(i18n, locale) {
  const next = SUPPORTED_LOCALES.includes(locale) ? locale : 'en'
  i18n.global.locale.value = next
  try {
    localStorage.setItem(LOCALE_STORAGE_KEY, next)
  } catch {
    /* ignore */
  }
  applyQuasarLang(next)
  if (typeof document !== 'undefined') {
    document.documentElement.setAttribute('lang', next)
  }
  return next
}

export function createAppI18n() {
  const locale = detectLocale()
  const i18n = createI18n({
    legacy: false,
    locale,
    fallbackLocale: 'en',
    messages: { en, ru },
  })
  return i18n
}
