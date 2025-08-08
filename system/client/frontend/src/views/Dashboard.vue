<template>
  <div class="dashboard-container">
    <el-card class="status-card">
      <template #header>
        <div class="card-header">
          <span>Client Status</span>
        </div>
      </template>
      <div class="status-info">
        <div class="info-item">
          <label>Client ID:</label>
          <span>{{ clientId }}</span>
        </div>
        <div class="info-item">
          <label>Status:</label>
          <span :class="statusClass">{{ status }}</span>
        </div>
        <div class="info-item">
          <label>Current Task:</label>
          <span>{{ currentTask || 'None' }}</span>
        </div>
        <div class="info-item">
          <label>Training Status:</label>
          <span :class="trainingStatusClass">{{ trainingStatus }}</span>
        </div>
      </div>
    </el-card>

    <el-card class="tasks-card">
      <template #header>
        <div class="card-header">
          <span>Task History</span>
        </div>
      </template>
      <el-table :data="tasks" style="width: 100%">
        <el-table-column prop="task_id" label="Task ID" width="180" />
        <el-table-column prop="status" label="Status" width="120" />
        <el-table-column prop="created_at" label="Created At" width="180" />
        <el-table-column prop="completed_at" label="Completed At" width="180" />
        <el-table-column label="Actions" width="120">
          <template #default="scope">
            <el-button type="primary" size="small" @click="viewTaskDetails(scope.row)">View</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import io from 'socket.io-client'

export default {
  name: 'Dashboard',
  setup() {
    const clientId = ref('')
    const status = ref('Offline')
    const statusClass = ref('status-offline')
    const currentTask = ref('')
    const trainingStatus = ref('Not Training')
    const trainingStatusClass = ref('training-status-idle')
    const tasks = ref([])
    const socket = ref(null)

    // 获取客户端状态
    const fetchClientStatus = () => {
      fetch('/api/status')
        .then(response => response.json())
        .then(data => {
          clientId.value = data.client_id
          status.value = data.status
          statusClass.value = data.status.toLowerCase() === 'online' ? 'status-online' : 'status-offline'
          currentTask.value = data.current_task ? data.current_task.task_id : 'None'
          trainingStatus.value = data.is_training ? 'Training' : 'Not Training'
          trainingStatusClass.value = data.is_training ? 'training-status-active' : 'training-status-idle'
        })
        .catch(error => {
          console.error('Error fetching client status:', error)
          ElMessage({ message: 'Failed to fetch client status', type: 'error' })
        })
    }

    // 初始化Socket.IO连接
    const initSocket = () => {
      socket.value = io('http://localhost:5000')

      socket.value.on('connect', () => {
        console.log('Connected to server')
        fetchClientStatus()
      })

      socket.value.on('task_start', (data) => {
        console.log('Task started:', data)
        currentTask.value = data.task_id
        trainingStatus.value = 'Training'
        trainingStatusClass.value = 'training-status-active'
        ElMessage({ message: `Task ${data.task_id} started`, type: 'info' })
      })

      socket.value.on('model_updated', (data) => {
        console.log('Model updated:', data)
        ElMessage({ message: 'Global model updated', type: 'success' })
      })
    }

    // 查看任务详情
    const viewTaskDetails = (task) => {
      ElMessage({ message: `Viewing details for task ${task.task_id}`, type: 'info' })
      // 实际应用中，这里可以打开任务详情对话框
    }

    onMounted(() => {
      fetchClientStatus()
      initSocket()
      // 每5秒刷新一次状态
      const interval = setInterval(fetchClientStatus, 5000)
      onUnmounted(() => clearInterval(interval))
    })

    return {
      clientId,
      status,
      statusClass,
      currentTask,
      trainingStatus,
      trainingStatusClass,
      tasks,
      viewTaskDetails
    }
  }
}
</script>

<style scoped>
.dashboard-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.status-card, .tasks-card {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-info {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-top: 10px;
}

.info-item {
  display: flex;
  flex-direction: column;
  min-width: 150px;
}

.info-item label {
  font-weight: bold;
  margin-bottom: 5px;
}

.status-online {
  color: #4CAF50;
}

.status-offline {
  color: #F44336;
}

.training-status-active {
  color: #2196F3;
}

.training-status-idle {
  color: #9E9E9E;
}
</style>