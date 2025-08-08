import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import VueSocketIO from 'vue-socket.io'
import SocketIO from 'socket.io-client'

// 创建Socket.IO连接
const socket = SocketIO('http://localhost:5000')

// 创建Vue应用
const app = createApp(App)

// 注册Element Plus图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// 安装插件
app.use(router)
app.use(ElementPlus)
app.use(new VueSocketIO({
  debug: true,
  connection: socket
}))

// 挂载应用
app.mount('#app')