<template>
  <div class="settings-container">
    <el-card class="general-settings-card">
      <template #header>
        <div class="card-header">
          <span>General Settings</span>
        </div>
      </template>
      <el-form :model="settings" label-width="120px">
        <el-form-item label="Client Name">
          <el-input v-model="settings.clientName" placeholder="Enter client name" />
        </el-form-item>
        <el-form-item label="Server URL">
          <el-input v-model="settings.serverUrl" placeholder="Enter server URL" />
        </el-form-item>
        <el-form-item label="Local Port">
          <el-input v-model="settings.localPort" type="number" placeholder="Enter local port" />
        </el-form-item>
        <el-form-item label="Update Interval">
          <el-input v-model="settings.updateInterval" type="number" placeholder="Enter update interval (seconds)" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveSettings">Save Settings</el-button>
          <el-button @click="resetSettings">Reset</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card class="training-settings-card">
      <template #header>
        <div class="card-header">
          <span>Training Settings</span>
        </div>
      </template>
      <el-form :model="trainingSettings" label-width="120px">
        <el-form-item label="Epochs">
          <el-input v-model="trainingSettings.epochs" type="number" placeholder="Enter number of epochs" />
        </el-form-item>
        <el-form-item label="Batch Size">
          <el-input v-model="trainingSettings.batchSize" type="number" placeholder="Enter batch size" />
        </el-form-item>
        <el-form-item label="Learning Rate">
          <el-input v-model="trainingSettings.learningRate" type="number" placeholder="Enter learning rate" />
        </el-form-item>
        <el-form-item label="Model Type">
          <el-select v-model="trainingSettings.modelType" placeholder="Select model type">
            <el-option label="Neural Network" value="neural_network" />
            <el-option label="Decision Tree" value="decision_tree" />
            <el-option label="Random Forest" value="random_forest" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveTrainingSettings">Save Settings</el-button>
          <el-button @click="resetTrainingSettings">Reset</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

export default {
  name: 'Settings',
  setup() {
    // 通用设置
    const settings = ref({
      clientName: 'FedLearn Client',
      serverUrl: 'http://localhost:5000',
      localPort: 5001,
      updateInterval: 5
    })

    // 训练设置
    const trainingSettings = ref({
      epochs: 10,
      batchSize: 32,
      learningRate: 0.001,
      modelType: 'neural_network'
    })

    // 保存通用设置
    const saveSettings = () => {
      // 实际应用中，这里应该保存设置到本地存储或发送到服务器
      ElMessage({ message: 'Settings saved successfully', type: 'success' })
    }

    // 重置通用设置
    const resetSettings = () => {
      settings.value = {
        clientName: 'FedLearn Client',
        serverUrl: 'http://localhost:5000',
        localPort: 5001,
        updateInterval: 5
      }
      ElMessage({ message: 'Settings reset to default', type: 'info' })
    }

    // 保存训练设置
    const saveTrainingSettings = () => {
      // 实际应用中，这里应该保存设置到本地存储或发送到服务器
      ElMessage({ message: 'Training settings saved successfully', type: 'success' })
    }

    // 重置训练设置
    const resetTrainingSettings = () => {
      trainingSettings.value = {
        epochs: 10,
        batchSize: 32,
        learningRate: 0.001,
        modelType: 'neural_network'
      }
      ElMessage({ message: 'Training settings reset to default', type: 'info' })
    }

    // 加载设置
    const loadSettings = () => {
      // 实际应用中，这里应该从本地存储或服务器加载设置
      // 这里使用默认设置
    }

    onMounted(() => {
      loadSettings()
    })

    return {
      settings,
      trainingSettings,
      saveSettings,
      resetSettings,
      saveTrainingSettings,
      resetTrainingSettings
    }
  }
}
</script>

<style scoped>
.settings-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.general-settings-card, .training-settings-card {
  width: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>