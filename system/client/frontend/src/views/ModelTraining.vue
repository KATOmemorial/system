<template>
  <div class="training-container">
    <el-card class="training-status-card">
      <template #header>
        <div class="card-header">
          <span>Training Status</span>
        </div>
      </template>
      <div class="training-info">
        <div class="info-item">
          <label>Current Task:</label>
          <span>{{ currentTask || 'None' }}</span>
        </div>
        <div class="info-item">
          <label>Training Progress:</label>
          <div class="progress-bar">
            <el-progress :percentage="progress" status="success" />
          </div>
        </div>
        <div class="info-item">
          <label>Accuracy:</label>
          <span>{{ accuracy }}%</span>
        </div>
        <div class="info-item">
          <label>Epoch:</label>
          <span>{{ currentEpoch }}/{{ totalEpochs }}</span>
        </div>
      </div>
      <div class="action-buttons">
        <el-button v-if="!isTraining" type="primary" @click="startTraining">Start Training</el-button>
        <el-button v-else type="danger" @click="stopTraining">Stop Training</el-button>
      </div>
    </el-card>

    <el-card class="training-logs-card">
      <template #header>
        <div class="card-header">
          <span>Training Logs</span>
        </div>
      </template>
      <div class="logs-container">
        <el-scrollbar class="logs-scrollbar">
          <pre v-for="log in logs" :key="log.id" class="log-entry">{{ log.timestamp }} - {{ log.message }}</pre>
        </el-scrollbar>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElNotification } from 'element-plus'
import io from 'socket.io-client'

export default {
  name: 'ModelTraining',
  setup() {
    const currentTask = ref('')
    const isTraining = ref(false)
    const progress = ref(0)
    const accuracy = ref(0)
    const currentEpoch = ref(0)
    const totalEpochs = ref(10)
    const logs = ref([])
    const socket = ref(null)

    // 获取训练状态
    const fetchTrainingStatus = () => {
      fetch('/api/status')
        .then(response => response.json())
        .then(data => {
          currentTask.value = data.current_task ? data.current_task.task_id : 'None'
          isTraining.value = data.is_training
        })
        .catch(error => {
          console.error('Error fetching training status:', error)
          ElMessage({ message: 'Failed to fetch training status', type: 'error' })
        })
    }

    // 开始训练
    const startTraining = () => {
      // 请求服务器分配任务
      ElMessage({ message: 'Requesting task from server...', type: 'info' })
      
      // 实际实现：获取可用任务列表并加入第一个待处理任务
      fetch('/api/task/list')
        .then(response => response.json())
        .then(data => {
          if (data.code === 200 && data.data && data.data.length > 0) {
            // 查找状态为pending的任务
            const pendingTasks = data.data.filter(task => task.status === 'pending');
            if (pendingTasks.length > 0) {
              const taskId = pendingTasks[0].task_id;
              // 加入任务
              joinTask(taskId);
            } else {
              ElMessage({ message: 'No available tasks', type: 'warning' });
            }
          } else {
            ElMessage({ message: 'Failed to get task list', type: 'error' });
          }
        })
        .catch(error => {
          console.error('Error getting task list:', error);
          ElMessage({ message: 'Failed to get task list', type: 'error' });
        });
    }
    
    // 加入任务
    const joinTask = (taskId) => {
      // 从API获取客户端ID和token
      fetch('/api/client_info')
        .then(response => response.json())
        .then(data => {
          const clientId = data.client_id;
          const token = data.token;
          
          if (!clientId || !token) {
            ElMessage({ message: 'Not registered, please register first', type: 'error' });
            return;
          }
        
          // 加入任务
          fetch('/api/task/join', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({
              client_id: clientId,
              task_id: taskId,
              token: token
            })
          })
          .then(response => response.json())
          .then(data => {
            if (data.code === 200) {
              ElMessage({ message: `Successfully joined task ${taskId}`, type: 'success' });
              addLog(`Successfully joined task ${taskId}`);
            } else {
              ElMessage({ message: `Failed to join task: ${data.msg}`, type: 'error' });
              addLog(`Failed to join task: ${data.msg}`);
            }
          })
          .catch(error => {
            console.error('Error joining task:', error);
            ElMessage({ message: 'Failed to join task', type: 'error' });
            addLog(`Failed to join task: ${error.message}`);
          });
        })
        .catch(error => {
          console.error('Error getting client info:', error);
          ElMessage({ message: 'Failed to get client info', type: 'error' });
        });
    }

    // 停止训练
    const stopTraining = () => {
      fetch('/api/stop_training', {
        method: 'POST'
      })
        .then(response => response.json())
        .then(data => {
          ElMessage({ message: 'Training stopped', type: 'success' })
          isTraining.value = false
        })
        .catch(error => {
          console.error('Error stopping training:', error)
          ElMessage({ message: 'Failed to stop training', type: 'error' })
        })
    }

    // 初始化Socket.IO连接
    const initSocket = () => {
      socket.value = io('http://localhost:5000')

      socket.value.on('connect', () => {
        console.log('Connected to server')
      })

      socket.value.on('task_start', (data) => {
        console.log('Task started:', data)
        currentTask.value = data.task_id
        isTraining.value = true
        progress.value = 0
        currentEpoch.value = 0
        ElNotification({
          title: 'New Task',
          message: `Task ${data.task_id} started`,
          type: 'success'
        })
        // 添加日志
        addLog(`Task ${data.task_id} started`)
      })

      socket.value.on('training_update', (data) => {
        console.log('Training update:', data)
        progress.value = data.progress
        accuracy.value = data.accuracy
        currentEpoch.value = data.current_epoch
        addLog(`Epoch ${data.current_epoch}: Accuracy ${data.accuracy}%, Progress ${data.progress}%`)
      })

      socket.value.on('training_complete', (data) => {
        console.log('Training complete:', data)
        isTraining.value = false
        progress.value = 100
        ElNotification({
          title: 'Training Complete',
          message: `Task ${data.task_id} completed with accuracy ${data.accuracy}%`,
          type: 'success'
        })
        addLog(`Task ${data.task_id} completed with accuracy ${data.accuracy}%`)
      })
    }

    // 添加日志
    const addLog = (message) => {
      const timestamp = new Date().toLocaleTimeString()
      logs.value.push({
        id: Date.now(),
        timestamp,
        message
      })
      // 保持滚动到底部
      setTimeout(() => {
        const scrollbar = document.querySelector('.logs-scrollbar .el-scrollbar__wrap')
        if (scrollbar) {
          scrollbar.scrollTop = scrollbar.scrollHeight
        }
      }, 100)
    }

    onMounted(() => {
      fetchTrainingStatus()
      initSocket()
      // 每5秒刷新一次状态
      const interval = setInterval(fetchTrainingStatus, 5000)
      onUnmounted(() => clearInterval(interval))
    })

    return {
      currentTask,
      isTraining,
      progress,
      accuracy,
      currentEpoch,
      totalEpochs,
      logs,
      startTraining,
      stopTraining
    }
  }
}
</script>

<style scoped>
.training-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.training-status-card, .training-logs-card {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.training-info {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  margin-top: 10px;
}

.info-item {
  display: flex;
  flex-direction: column;
  min-width: 150px;
  flex: 1;
}

.info-item label {
  font-weight: bold;
  margin-bottom: 5px;
}

.progress-bar {
  width: 100%;
  margin-top: 5px;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  gap: 10px;
}

.logs-container {
  height: 400px;
}

.logs-scrollbar {
  height: 100%;
}

.log-entry {
  margin: 5px 0;
  padding: 5px;
  background-color: #f5f5f5;
  border-radius: 4px;
  font-family: monospace;
  font-size: 14px;
}
</style>