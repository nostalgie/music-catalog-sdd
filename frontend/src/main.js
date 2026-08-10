import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { Quasar, Notify, Dialog } from 'quasar'
import quasarEn from 'quasar/lang/en-US'
import quasarRu from 'quasar/lang/ru'
import iconSet from 'quasar/icon-set/material-icons'
import '@quasar/extras/material-icons/material-icons.css'
import 'quasar/src/css/index.sass'
import './style.css'
import App from './App.vue'
import router from './router'
import { createAppI18n, detectLocale } from './i18n'

const initialLocale = detectLocale()
const i18n = createAppI18n()

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(i18n)
app.use(Quasar, {
  plugins: { Notify, Dialog },
  lang: initialLocale === 'ru' ? quasarRu : quasarEn,
  iconSet,
})
if (typeof document !== 'undefined') {
  document.documentElement.setAttribute('lang', initialLocale)
}
app.mount('#app')
