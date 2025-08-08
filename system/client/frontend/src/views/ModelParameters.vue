<template>
  <div class="parameters-container">
    <el-card class="model-info-card">
      <template #header>
        <div class="card-header">
          <span>Model Information</span>
        </div>
      </template>
      <div class="model-info">
        <div class="info-item">
          <label>Model Type:</label>
          <span>{{ modelType }}</span>
        </div>
        <div class="info-item">
          <label>Model Version:</label>
          <span>{{ modelVersion }}</span>
        </div>
        <div class="info-item">
          <label>Last Updated:</label>
          <span>{{ lastUpdated }}</span>
        </div>
        <div class="info-item">
          <label>Parameters Count:</label>
          <span>{{ parametersCount.toLocaleString() }}</span>
        </div>
      </div>
      <div class="action-buttons">
        <el-button type="primary" @click="downloadModel">Download Model</el-button>
        <el-button type="success" @click="updateModel">Update Model</el-button>
      </div>
    </el-card>

    <el-card class="parameters-card">
      <template #header>
        <div class="card-header">
          <span>Model Parameters</span>
          <el-input
            v-model="searchParams"
            placeholder="Search parameters..."
            prefix-icon="Search"
            size="small"
          />
        </div>
      </template>
      <el-table :data="filteredParameters" style="width: 100%">
        <el-table-column prop="name" label="Parameter Name" width="250" />
        <el-table-column prop="shape" label="Shape" width="150" />
        <el-table-column prop="type" label="Type" width="100" />
        <el-table-column prop="value" label="Value" show-overflow-tooltip>
          <template #default="scope">
            <span>{{ formatValue(scope.row.value) }}</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import io from 'socket.io-client'

export default {
  name: 'ModelParameters',
  setup() {
    const modelType = ref('Neural Network')
    const modelVersion = ref('1.0.0')
    const lastUpdated = ref('2025-08-08 10:30:00')
    const parametersCount = ref(100000)
    const parameters = ref([
      { id: 1, name: 'weights.layer1', shape: '[784, 128]', type: 'float32', value: '[0.12, 0.34, ...]' },
      { id: 2, name: 'biases.layer1', shape: '[128]', type: 'float32', value: '[0.56, 0.78, ...]' },
      { id: 3, name: 'weights.layer2', shape: '[128, 10]', type: 'float32', value: '[0.90, 0.12, ...]' },
      { id: 4, name: 'biases.layer2', shape: '[10]', type: 'float32', value: '[0.34, 0.56, ...]' }
    ])
    const searchParams = ref('')
    const socket = ref(null)

    // 过滤参数
    const filteredParameters = ref([])
    const filterParams = () => {
      if (!searchParams.value) {
        filteredParameters.value = [...parameters.value]
        return
      }

      const search = searchParams.value.toLowerCase()
      filteredParameters.value = parameters.value.filter(param =>
        param.name.toLowerCase().includes(search) ||
        param.shape.toLowerCase().includes(search) ||
        param.type.toLowerCase().includes(search)
      )
    }

    // 格式化值显示
    const formatValue = (value) => {
      // 实际应用中，这里可以根据参数类型和大小进行适当格式化
      return value
    }

    // 下载模型
    const downloadModel = () => {
      ElMessage({ message: 'Downloading model...', type: 'info' })
      // 实际应用中，这里应该触发模型下载逻辑
    }

    // 更新模型
    const updateModel = () => {
      ElMessage({ message: 'Updating model from server...', type: 'info' })
      // 实际应用中，这里应该从服务器获取最新模型
    }

    // 初始化Socket.IO连接
    const initSocket = () => {
      socket.value = io('http://localhost:5000')

      socket.value.on('connect', () => {
        console.log('Connected to server')
      })

      socket.value.on('model_updated', (data) => {
        console.log('Model updated:', data)
        modelVersion.value = data.version
        lastUpdated.value = new Date().toLocaleString()
        parametersCount.value = data.parameters_count
        // 更新参数列表（简化版）
        parameters.value = data.parameters.slice(0, 4).map((param, index) => ({
          id: index + 1,
          name: param.name,
          shape: param.shape,
          type: param.type,
          value: '[...]'
        }))
        filterParams()
        ElMessage({ message: 'Model parameters updated', type: 'success' })
      })
    }

    onMounted(() => {
      filterParams()
      initSocket()
    })

    // 监听搜索参数变化
    searchParams.value = ''
    const watchSearchParams = () => {
      filterParams()
    }
    searchParams.value = ''
    Object.defineProperty(searchParams, 'value', {
      set(newVal) {
        this._value = newVal
        watchSearchParams()
      },
      get() {
        return this._value
      }
    })

    return {
      modelType,
      modelVersion,
      lastUpdated,
      parametersCount,
      parameters,
      searchParams,
      filteredParameters,
      formatValue,
      downloadModel,
      updateModel
    }
  }
}
</script>

<style scoped>
.parameters-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.model-info-card, .parameters-card {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.model-info {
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

.action-buttons {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
  gap: 10px;
}
</style>