<template>
  <div id="app">
    <el-container class="layout-container">
      <el-header class="header">
        <div class="logo">FedLearn Client</div>
        <el-menu :default-active="activeMenu" mode="horizontal" @select="handleMenuSelect">
          <el-menu-item index="dashboard">Dashboard</el-menu-item>
          <el-menu-item index="training">Model Training</el-menu-item>
          <el-menu-item index="parameters">Model Parameters</el-menu-item>
          <el-menu-item index="settings">Settings</el-menu-item>
        </el-menu>
      </el-header>
      <el-main class="main-content">
        <router-view />
      </el-main>
      <el-footer class="footer">
        <p>FedLearn Client © 2025</p>
      </el-footer>
    </el-container>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import io from 'socket.io-client'

export default {
  name: 'App',
  setup() {
    const router = useRouter()
    const activeMenu = ref('dashboard')
    const socket = ref(null)

    // 处理菜单选择
    const handleMenuSelect = (index) => {
      activeMenu.value = index
      router.push(`/${index}`)
    }

    // 初始化Socket.IO连接
    const initSocket = () => {
      socket.value = io('http://localhost:5000')

      socket.value.on('connect', () => {
        console.log('Connected to server')
        ElMessage({ message: 'Connected to server', type: 'success' })
        // 加入客户端特定的房间
        socket.value.emit('join_room', { room: 'clients' })
      })

      socket.value.on('disconnect', () => {
        console.log('Disconnected from server')
        ElMessage({ message: 'Disconnected from server', type: 'warning' })
      })

      socket.value.on('task_start', (data) => {
        console.log('Received task start:', data)
        ElMessage({ message: `New task received: ${data.task_id}`, type: 'info' })
      })

      socket.value.on('model_updated', (data) => {
        console.log('Model updated:', data)
        ElMessage({ message: 'Global model updated', type: 'success' })
      })
    }

    onMounted(() => {
      initSocket()
    })

    return {
      activeMenu,
      handleMenuSelect
    }
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background-color: #1E40AF;
  color: white;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 24px;
  font-weight: bold;
}

.main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

.footer {
  background-color: #f5f5f5;
  text-align: center;
  padding: 10px;
}
</style>