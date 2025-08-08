<template>
  <div class="task-management-container">
    <el-card class="create-task-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>创建新任务</span>
        </div>
      </template>
      <el-form :model="taskForm" :rules="rules" ref="taskFormRef" label-width="120px" class="task-form">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="任务名称" prop="name">
              <el-input v-model="taskForm.name" placeholder="请输入任务名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="模型类型" prop="model_type">
              <el-select v-model="taskForm.model_type" placeholder="请选择模型类型">
                <el-option label="线性回归" value="linear_regression" />
                <el-option label="逻辑回归" value="logistic_regression" />
                <el-option label="神经网络" value="neural_network" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="总轮次" prop="total_rounds">
              <el-input v-model.number="taskForm.total_rounds" type="number" placeholder="请输入总轮次" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="参与阈值" prop="threshold">
              <el-input v-model.number="taskForm.threshold" type="number" placeholder="请输入参与阈值" />
              <div class="form-hint">参与客户端数量需达到此阈值才能开始聚合</div>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="超参数设置">
          <el-collapse-item title="超参数详情">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="学习率" prop="hyper_params.learning_rate">
                  <el-input v-model.number="taskForm.hyper_params.learning_rate" type="number" placeholder="请输入学习率" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="批次大小" prop="hyper_params.batch_size">
                  <el-input v-model.number="taskForm.hyper_params.batch_size" type="number" placeholder="请输入批次大小" />
                </el-form-item>
              </el-col>
            </el-row>
          </el-collapse-item>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleCreateTask">创建任务</el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="task-list-card" shadow="hover" style="margin-top: 20px;">
      <template #header>
        <div class="card-header">
          <span>任务列表</span>
          <el-tag type="info" size="small">{{ tasks.length }} 个任务</el-tag>
        </div>
      </template>
      <el-table :data="tasks" border stripe :header-cell-style="{ 'background-color': '#f5f7fa' }">
        <el-table-column prop="task_id" label="任务ID" width="180" />
        <el-table-column prop="name" label="任务名称" width="180" />
        <el-table-column prop="model_type" label="模型类型" width="140">
          <template #default="scope">
            {{ modelTypeMap[scope.row.model_type] || scope.row.model_type }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag
              :type="statusTypeMap[scope.row.status]?.type || 'info'"
              size="small"
            >
              {{ statusTypeMap[scope.row.status]?.label || scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_rounds" label="总轮次" width="100" />
        <el-table-column label="进度" width="140">
          <template #default="scope">
            <div class="progress-container">
              <div class="progress-bar" :style="{ width: `${scope.row.current_round / scope.row.total_rounds * 100}%` }"></div>
              <div class="progress-text">
                {{ scope.row.current_round }}/{{ scope.row.total_rounds }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button
              size="small"
              type="primary"
              @click="handleStartTask(scope.row.task_id)"
              :disabled="scope.row.status !== 'created'"
            >
              启动
            </el-button>
            <el-button
              size="small"
              type="info"
              @click="handleViewTask(scope.row.task_id)"
              style="margin-left: 10px;"
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 任务详情对话框 -->
    <el-dialog
      v-model="taskDetailsVisible"
      title="任务详情"
      :width="'50%'"
    >
      <div v-if="selectedTask">
        <el-descriptions title="基本信息" :column="2">
          <el-descriptions-item label="任务ID">{{ selectedTask.task_id }}</el-descriptions-item>
          <el-descriptions-item label="任务名称">{{ selectedTask.name }}</el-descriptions-item>
          <el-descriptions-item label="描述">{{ selectedTask.description }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ selectedTask.status }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedTask.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="开始时间">{{ formatDate(selectedTask.started_at) }}</el-descriptions-item>
          <el-descriptions-item label="完成时间">{{ formatDate(selectedTask.completed_at) }}</el-descriptions-item>
          <el-descriptions-item label="分配客户端">{{ getClientName(selectedTask.client_id) }}</el-descriptions-item>
        </el-descriptions>

        <el-divider></el-divider>

        <el-descriptions title="模型参数信息" :column="1">
          <el-descriptions-item label="已上传参数客户端">
            <el-tag v-for="param in taskParameters" :key="param.client_id" style="margin-right: 5px;">
              {{ getClientNameById(param.client_id) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="聚合状态">
            <el-tag :type="aggregatedModel ? 'success' : 'info'" size="small">
              {{ aggregatedModel ? '已聚合' : '未聚合' }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>

        <el-divider v-if="aggregatedModel"></el-divider>

        <div v-if="aggregatedModel">
          <h3>聚合模型结果</h3>
          <el-descriptions :column="2">
            <el-descriptions-item label="聚合轮次">{{ aggregatedModel.round_number }}</el-descriptions-item>
            <el-descriptions-item label="准确率">{{ aggregatedModel.accuracy ? aggregatedModel.accuracy.toFixed(4) : 'N/A' }}</el-descriptions-item>
            <el-descriptions-item label="聚合时间">{{ formatDate(aggregatedModel.aggregated_at) }}</el-descriptions-item>
          </el-descriptions>
          <el-button type="primary" size="small" style="margin-top: 10px;" @click="downloadModel">
            下载模型
          </el-button>
        </div>
      </div>
      <template #footer>
        <el-button @click="taskDetailsVisible = false">关闭</el-button>
        <el-button type="primary" @click="aggregateModel" v-if="selectedTask && selectedTask.status === 'completed' && !aggregatedModel">
          开始聚合
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { defineComponent, onMounted, ref, getCurrentInstance } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default defineComponent({
  name: 'TaskManagement',
  setup() {
    const { proxy } = getCurrentInstance()

    const tasks = ref([])
    const clients = ref([])
    const createTaskVisible = ref(false)
    const taskDetailsVisible = ref(false)
    const selectedTask = ref(null)
    const taskParameters = ref([])
    const aggregatedModel = ref(null)

    const newTask = ref({
      name: '',
      description: '',
      client_id: ''
    })

    const taskRules = ref({
      name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
      client_id: [{ required: true, message: '请选择客户端', trigger: 'change' }]
    })

    const fetchTasks = async () => {
      try {
        const response = await axios.get('/api/tasks')
        tasks.value = response.data
      } catch (error) {
        console.error('Failed to fetch tasks:', error)
        ElMessage.error('获取任务列表失败')
      }
    }

    const fetchClients = async () => {
      try {
        const response = await axios.get('/api/clients')
        clients.value = response.data
      } catch (error) {
        console.error('Failed to fetch clients:', error)
        ElMessage.error('获取客户端列表失败')
      }
    }

    const showCreateTaskDialog = () => {
      newTask.value = {
        name: '',
        description: '',
        client_id: ''
      }
      createTaskVisible.value = true
    }

    const createTask = async () => {
      try {
        const response = await axios.post('/api/tasks', newTask.value)
        ElMessage({ type: 'success', message: '任务创建成功' })
        createTaskVisible.value = false
        fetchTasks()
      } catch (error) {
        console.error('Failed to create task:', error)
        ElMessage.error('任务创建失败')
      }
    }

    const viewTaskDetails = async (taskId) => {
      try {
        const response = await axios.get(`/api/tasks/${taskId}`)
        selectedTask.value = response.data

        // 获取任务参数（简化版，实际应用中应该有专门的API）
        // 这里假设我们有一个API来获取任务参数
        // const paramsResponse = await axios.get(`/api/tasks/${taskId}/parameters`)
        // taskParameters.value = paramsResponse.data
        taskParameters.value = [] // 临时占位

        // 获取聚合模型
        try {
          const aggResponse = await axios.get(`/api/aggregate/${taskId}`)
          aggregatedModel.value = aggResponse.data
        } catch (err) {
          aggregatedModel.value = null
        }

        taskDetailsVisible.value = true
      } catch (error) {
        console.error('Failed to fetch task details:', error)
        ElMessage.error('获取任务详情失败')
      }
    }

    // 组件挂载时
    onMounted(() => {
      fetchTasks()
    })

    const deleteTask = async (taskId) => {
      ElMessageBox.confirm('确定要删除这个任务吗？', '确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          // 实际应用中应该有删除任务的API
          tasks.value = tasks.value.filter(task => task.task_id !== taskId)
          ElMessage({ type: 'success', message: '任务删除成功' })
        } catch (error) {
          console.error('Failed to delete task:', error)
          ElMessage.error('任务删除失败')
        }
      }).catch(() => {
        ElMessage({ type: 'info', message: '已取消删除' })
      })
    }

    const aggregateModel = async () => {
      if (!selectedTask) return

      try {
        ElMessageBox.confirm('确定要开始聚合模型吗？', '确认', {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }).then(async () => {
          try {
            const response = await axios.post(`/api/aggregate/${selectedTask.task_id}`)
            ElMessage({ type: 'success', message: '模型聚合成功' })
            // 刷新聚合模型数据
            const aggResponse = await axios.get(`/api/aggregate/${selectedTask.task_id}`)
            aggregatedModel.value = aggResponse.data
          } catch (error) {
            console.error('Failed to aggregate model:', error)
            ElMessage.error('模型聚合失败')
          }
        }).catch(() => {
          ElMessage({ type: 'info', message: '已取消聚合' })
        })
      } catch (error) {
        console.error('Failed to aggregate model:', error)
        ElMessage.error('模型聚合失败')
      }
    }

    const downloadModel = () => {
      // 实际应用中应该实现模型下载功能
      ElMessage({ type: 'info', message: '模型下载功能已触发' })
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      const date = new Date(dateString)
      return date.toLocaleString()
    }

    const getClientName = (clientId) => {
      const client = clients.value.find(c => c.id === clientId)
      return client ? client.name : 'N/A'
    }

    const getClientNameById = (clientId) => {
      const client = clients.value.find(c => c.client_id === clientId)
      return client ? client.name : clientId
    }

    onMounted(() => {
      fetchTasks()
      fetchClients()

      // 设置WebSocket监听任务状态更新
      if (proxy.$socket) {
        proxy.$socket.on('task_status_update', (data) => {
          const index = tasks.value.findIndex(task => task.task_id === data.task_id)
          if (index !== -1) {
            tasks.value[index].status = data.status
            if (data.status === 'started') {
              tasks.value[index].started_at = data.started_at
            } else if (data.status === 'completed') {
              tasks.value[index].completed_at = data.completed_at
            }
          }
        })
      }
    })

    return {
      tasks,
      clients,
      createTaskVisible,
      taskDetailsVisible,
      selectedTask,
      taskParameters,
      aggregatedModel,
      newTask,
      taskRules,
      fetchTasks,
      fetchClients,
      showCreateTaskDialog,
      createTask,
      viewTaskDetails,
      startTask,
      deleteTask,
      aggregateModel,
      downloadModel,
      formatDate,
      getClientName,
      getClientNameById
    }
  }
})
</script>

<style scoped>
.task-management-container {
  padding: 20px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.create-task-card {
  margin-bottom: 20px;
}

.task-list-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.task-form {
  padding-top: 10px;
}

.form-hint {
  color: #909399;
  font-size: 12px;
  margin-top: 5px;
}

.progress-container {
  position: relative;
  width: 100%;
  height: 20px;
  background-color: #e9ecef;
  border-radius: 4px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  background-color: #1890ff;
  transition: width 0.3s;
}

.progress-text {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #fff;
  text-shadow: 0 0 2px rgba(0, 0, 0, 0.3);
}
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>