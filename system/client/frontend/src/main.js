import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import axios from 'axios'

// 创建Vue应用
const app = createApp(App)

// 全局注册Element Plus图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 配置Axios
axios.defaults.baseURL = '/api'
app.config.globalProperties.$axios = axios

// 使用插件
app.use(ElementPlus)
app.use(router)

// 挂载应用
app.mount('#app')