<template>
  <div class="dashboard-container">
    <el-card class="server-info-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>服务器信息</span>
        </div>
      </template>
      <div class="server-info">
        <div class="info-item">
          <span class="label">局域网IP:</span>
          <span class="value">{{ serverInfo.ip }}</span>
        </div>
        <div class="info-item">
          <span class="label">端口:</span>
          <span class="value">{{ serverInfo.port }}</span>
        </div>
        <div class="info-item">
          <span class="label">启动时间:</span>
          <span class="value">{{ serverInfo.startTime }}</span>
        </div>
      </div>
    </el-card>

    <div class="stats-container">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon"><i class="el-icon-user"></i></div>
          <div class="stat-label">在线客户端数</div>
          <div class="stat-value">{{ stats.onlineClients }}</div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon"><i class="el-icon-s-order"></i></div>
          <div class="stat-label">总任务数</div>
          <div class="stat-value">{{ stats.totalTasks }}</div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon"><i class="el-icon-loading"></i></div>
          <div class="stat-label">运行中任务数</div>
          <div class="stat-value">{{ stats.runningTasks }}</div>
        </div>
      </el-card>
    </div>

    <el-card class="clients-table-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>在线客户端列表</span>
          <el-tag type="success" size="small">{{ clients.length }} 个在线客户端</el-tag>
        </div>
      </template>
      <el-table :data="clients" border stripe :header-cell-style="{ 'background-color': '#f5f7fa' }">
        <el-table-column prop="client_id" label="客户端ID" width="180" />
        <el-table-column prop="ip_address" label="IP地址" width="140" />
        <el-table-column prop="device_name" label="设备名称" width="180" />
        <el-table-column prop="data_size" label="数据量(MB)" width="120" />
        <el-table-column prop="register_time" label="注册时间" width="180" />
        <el-table-column label="状态" width="80">
          <template #default="scope">
            <el-tag type="success" size="small">在线</el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <div class="refresh-info">
      <span>数据最后更新于: {{ lastUpdated }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import axios from 'axios'

// 服务器信息
const serverInfo = ref({
  ip: '0.0.0.0',
  port: '5000',
  startTime: new Date().toLocaleString()
})

// 统计数据
const stats = ref({
  onlineClients: 0,
  totalTasks: 0,
  runningTasks: 0
})

// 客户端列表
const clients = ref([])

// 最后更新时间
const lastUpdated = ref(new Date().toLocaleString())

// 刷新计时器
let refreshTimer = null

// 获取客户端列表
const fetchClients = async () => {
  try {
    const response = await axios.get('/api/client/list', {
      params: { status: 'online' }
    })
    clients.value = response.data.clients
    stats.value.onlineClients = clients.value.length
    lastUpdated.value = new Date().toLocaleString()
  } catch (error) {
    ElMessage.error('获取客户端列表失败: ' + error.message)
    console.error('Failed to fetch clients:', error)
  }
}

// 获取任务统计
const fetchTaskStats = async () => {
  try {
    const tasksResponse = await axios.get('/api/tasks')
    stats.value.totalTasks = tasksResponse.data.length
    stats.value.runningTasks = tasksResponse.data.filter(task => task.status === 'started').length
  } catch (error) {
    ElMessage.error('获取任务统计失败: ' + error.message)
    console.error('Failed to fetch task stats:', error)
  }
}

// 刷新数据
const refreshData = () => {
  fetchClients()
  fetchTaskStats()
}

// 组件挂载时
onMounted(() => {
  // 初始化数据
  refreshData()
  // 设置定时器，每3秒刷新一次
  refreshTimer = setInterval(refreshData, 3000)
})

// 组件卸载时
onUnmounted(() => {
  // 清除定时器
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
})
</script>

<style scoped>
.dashboard-container {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.server-info-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.server-info {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  padding: 10px 0;
}

.info-item {
  display: flex;
  align-items: center;
}

.label {
  font-weight: bold;
  margin-right: 8px;
  color: #606266;
}

.value {
  color: #303133;
}

.stats-container {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.stat-card {
  flex: 1;
  min-width: 200px;
  background-color: #F8FAFC;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 0;
}

.stat-icon {
  font-size: 24px;
  color: #3B82F6;
  margin-bottom: 10px;
}

.stat-label {
  font-size: 16px;
  color: #606266;
  margin-bottom: 10px;
}

.stat-value {
  font-size: 24px;
  font-weight: bold;
  color: #1890ff;
}

.clients-table-card {
  margin-bottom: 20px;
}

.refresh-info {
  text-align: right;
  color: #909399;
  font-size: 12px;
}
</style>