<template>
  <div class="model-aggregation-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>模型聚合管理</span>
          <el-button type="primary" size="small" @click="refreshModels">
            <i class="el-icon-refresh"></i> 刷新
          </el-button>
        </div>
      </template>
      <el-table :data="aggregatedModels" style="width: 100%">
        <el-table-column prop="task_id" label="任务ID" width="180"></el-table-column>
        <el-table-column prop="round_number" label="聚合轮次" width="100"></el-table-column>
        <el-table-column prop="accuracy" label="准确率" width="120">
          <template #default="scope">
            {{ scope.row.accuracy ? (scope.row.accuracy * 100).toFixed(2) + '%' : 'N/A' }}
          </template>
        </el-table-column>
        <el-table-column prop="aggregated_at" label="聚合时间"></el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="viewModelDetails(scope.row)"
            >
              详情
            </el-button>
            <el-button
              type="success"
              size="small"
              @click="downloadModel(scope.row)"
              style="margin-left: 5px;"
            >
              下载模型
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="deleteModel(scope.row.id)"
              style="margin-left: 5px;"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 模型详情对话框 -->
    <el-dialog
      v-model="modelDetailsVisible"
      title="模型详情"
      :width="'50%'"
    >
      <div v-if="selectedModel">
        <el-descriptions title="基本信息" :column="2">
          <el-descriptions-item label="任务ID">{{ selectedModel.task_id }}</el-descriptions-item>
          <el-descriptions-item label="任务名称">{{ getTaskName(selectedModel.task_id) }}</el-descriptions-item>
          <el-descriptions-item label="聚合轮次">{{ selectedModel.round_number }}</el-descriptions-item>
          <el-descriptions-item label="准确率">{{ selectedModel.accuracy ? (selectedModel.accuracy * 100).toFixed(2) + '%' : 'N/A' }}</el-descriptions-item>
          <el-descriptions-item label="聚合时间">{{ formatDate(selectedModel.aggregated_at) }}</el-descriptions-item>
        </el-descriptions>

        <el-divider></el-divider>

        <div class="model-params-section">
          <h3>模型参数概览</h3>
          <el-collapse>
            <el-collapse-item title="查看参数详情">
              <pre>{{ formattedParameters }}</pre>
            </el-collapse-item>
          </el-collapse>
        </div>
      </div>
      <template #footer>
        <el-button @click="modelDetailsVisible = false">关闭</el-button>
        <el-button type="primary" @click="downloadModel(selectedModel)">下载模型</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { defineComponent, onMounted, ref, computed, getCurrentInstance } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default defineComponent({
  name: 'ModelAggregation',
  setup() {
    const { proxy } = getCurrentInstance()

    const aggregatedModels = ref([])
    const tasks = ref([])
    const modelDetailsVisible = ref(false)
    const selectedModel = ref(null)

    const formattedParameters = computed(() => {
      if (!selectedModel.value || !selectedModel.value.parameters) return 'N/A'
      try {
        const params = JSON.parse(selectedModel.value.parameters)
        return JSON.stringify(params, null, 2)
      } catch (e) {
        return selectedModel.value.parameters
      }
    })

    const fetchAggregatedModels = async () => {
      try {
        // 实际应用中应该有获取所有聚合模型的API
        // 这里为了简化，我们遍历所有任务并获取它们的聚合模型
        await fetchTasks()
        const models = []
        for (const task of tasks.value) {
          try {
            const response = await axios.get(`/api/aggregate/${task.task_id}`)
            models.push(response.data)
          } catch (err) {
            // 忽略没有聚合模型的任务
          }
        }
        aggregatedModels.value = models
      } catch (error) {
        console.error('Failed to fetch aggregated models:', error)
        ElMessage.error('获取聚合模型列表失败')
      }
    }

    const fetchTasks = async () => {
      try {
        const response = await axios.get('/api/tasks')
        tasks.value = response.data
      } catch (error) {
        console.error('Failed to fetch tasks:', error)
        ElMessage.error('获取任务列表失败')
      }
    }

    const viewModelDetails = (model) => {
      selectedModel.value = model
      modelDetailsVisible.value = true
    }

    const downloadModel = (model) => {
      // 实际应用中应该实现模型下载功能
      ElMessage({ type: 'info', message: `模型 ${model.task_id}_round${model.round_number} 下载功能已触发` })
    }

    const deleteModel = async (modelId) => {
      ElMessageBox.confirm('确定要删除这个聚合模型吗？', '确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          // 实际应用中应该有删除聚合模型的API
          aggregatedModels.value = aggregatedModels.value.filter(model => model.id !== modelId)
          ElMessage({ type: 'success', message: '聚合模型删除成功' })
        } catch (error) {
          console.error('Failed to delete aggregated model:', error)
          ElMessage.error('聚合模型删除失败')
        }
      }).catch(() => {
        ElMessage({ type: 'info', message: '已取消删除' })
      })
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      const date = new Date(dateString)
      return date.toLocaleString()
    }

    const getTaskName = (taskId) => {
      const task = tasks.value.find(t => t.task_id === taskId)
      return task ? task.name : 'N/A'
    }

    onMounted(() => {
      fetchAggregatedModels()

      // 设置WebSocket监听模型更新
      if (proxy.$socket) {
        proxy.$socket.on('model_status_update', (data) => {
          fetchAggregatedModels()
        })
      }
    })

    return {
      aggregatedModels,
      tasks,
      modelDetailsVisible,
      selectedModel,
      formattedParameters,
      fetchAggregatedModels,
      fetchTasks,
      viewModelDetails,
      downloadModel,
      deleteModel,
      formatDate,
      getTaskName,
      refreshModels: fetchAggregatedModels
    }
  }
})
</script>

<style scoped>
.model-aggregation-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.model-params-section {
  margin-top: 15px;
}

pre {
  background-color: #f5f5f5;
  padding: 10px;
  border-radius: 4px;
  overflow-x: auto;
}
</style>