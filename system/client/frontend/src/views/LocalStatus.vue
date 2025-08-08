<template>
  <div class="local-status-container">
    <el-card class="box-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>本地训练状态</span>
        </div>
      </template>

      <!-- 任务信息 -->
      <el-card class="task-info-card" v-if="taskInfo" :body-style="{ padding: '15px' }">
        <div class="task-info-item">
          <span class="label">任务ID:</span>
          <span class="value">{{ taskInfo.task_id }}</span>
        </div>
        <div class="task-info-item">
          <span class="label">模型类型:</span>
          <span class="value">{{ taskInfo.model_type }}</span>
        </div>
        <div class="task-info-item">
          <span class="label">当前轮次:</span>
          <span class="value">{{ taskInfo.current_round }} / {{ taskInfo.total_rounds }}</span>
        </div>
      </el-card>

      <!-- 训练状态 -->
      <div class="training-status">
        <span>训练状态: </span>
        <el-tag
          :type="statusType"
          :closable="false"
          style="margin-left: 10px;">
          {{ statusText }}
        </el-tag>
      </div>

      <!-- 训练进度 -->
      <div class="training-progress" v-if="trainingProgress > 0 && trainingProgress < 100">
        <el-progress :percentage="trainingProgress" status="success" />
        <div class="progress-text">{{ trainingProgress }}% 完成</div>
      </div>

      <!-- 训练日志 -->
      <div class="training-logs">
        <h3>训练日志</h3>
        <el-timeline>
          <el-timeline-item
            v-for="(log, index) in trainingLogs"
            :key="index"
            :timestamp="log.timestamp"
            :type="log.type">
            {{ log.message }}
          </el-timeline-item>
        </el-timeline>
        <div v-if="trainingLogs.length === 0" class="no-logs">暂无训练日志</div>
      </div>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted } from 'vue';
import { ElMessage } from 'element-plus';
import io from 'socket.io-client';

export default {
  name: 'LocalStatus',
  setup() {
    // 任务信息
    const taskInfo = ref(null);

    // 训练状态
    const statusText = ref('等待任务');
    const statusType = ref('info');

    // 训练进度
    const trainingProgress = ref(0);

    // 训练日志
    const trainingLogs = ref([]);

    // WebSocket连接
    let socket = null;

    // 连接WebSocket
    const connectWebSocket = () => {
      const config = JSON.parse(localStorage.getItem('fedlearn_config') || '{}');
      const token = localStorage.getItem('fedlearn_token');

      if (!config.serverIp || !config.serverPort || !token) {
        ElMessage.warning('请先配置并连接服务器');
        return;
      }

      const serverUrl = `http://${config.serverIp}:${config.serverPort}`;

      socket = io(serverUrl, {
        auth: { token },
        transports: ['websocket']
      });

      // 监听任务信息
      socket.on('task_info', (data) => {
        taskInfo.value = data;
        addLog('info', `收到新任务: ${data.task_id}, 模型类型: ${data.model_type}`);
      });

      // 监听训练状态更新
      socket.on('training_status', (data) => {
        updateTrainingStatus(data.status);
        if (data.message) {
          addLog(getStatusType(data.status), data.message);
        }
      });

      // 监听训练进度更新
      socket.on('training_progress', (data) => {
        trainingProgress.value = data.progress;
      });

      // 监听连接事件
      socket.on('connect', () => {
        addLog('success', '已连接到服务器');
      });

      // 监听断开连接事件
      socket.on('disconnect', () => {
        addLog('warning', '与服务器断开连接');
        updateTrainingStatus('waiting');
      });

      // 监听连接错误事件
      socket.on('connect_error', (error) => {
        addLog('error', `连接错误: ${error.message}`);
      });
    };

    // 更新训练状态
    const updateTrainingStatus = (status) => {
      switch (status) {
        case 'waiting':
          statusText.value = '等待任务';
          statusType.value = 'info';
          trainingProgress.value = 0;
          break;
        case 'training':
          statusText.value = '训练中';
          statusType.value = 'primary';
          break;
        case 'uploading':
          statusText.value = '上传参数';
          statusType.value = 'success';
          trainingProgress.value = 100;
          break;
        case 'aggregating':
          statusText.value = '等待聚合';
          statusType.value = 'warning';
          break;
        default:
          statusText.value = '未知状态';
          statusType.value = 'danger';
      }
    };

    // 获取状态对应的类型
    const getStatusType = (status) => {
      switch (status) {
        case 'waiting':
          return 'info';
        case 'training':
          return 'primary';
        case 'uploading':
          return 'success';
        case 'aggregating':
          return 'warning';
        default:
          return 'error';
      }
    };

    // 添加日志
    const addLog = (type, message) => {
      const now = new Date();
      const timestamp = now.toLocaleString();

      trainingLogs.value.unshift({
        timestamp,
        type,
        message
      });

      // 限制日志数量
      if (trainingLogs.value.length > 50) {
        trainingLogs.value.pop();
      }
    };

    // 组件挂载时
    onMounted(() => {
      connectWebSocket();

      // 模拟初始日志
      addLog('info', '本地状态页面已加载');
    });

    // 组件卸载时
    onUnmounted(() => {
      if (socket) {
        socket.disconnect();
      }
    });

    return {
      taskInfo,
      statusText,
      statusType,
      trainingProgress,
      trainingLogs
    };
  }
};
</script>

<style scoped>
.local-status-container {
  max-width: 800px;
  margin: 30px auto;
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.task-info-card {
  margin-bottom: 20px;
}

.task-info-item {
  display: flex;
  margin-bottom: 10px;
}

.label {
  font-weight: bold;
  width: 100px;
}

.value {
  flex: 1;
  word-break: break-all;
}

.training-status {
  margin: 15px 0;
  padding: 10px;
  border-radius: 4px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
}

.training-progress {
  margin: 15px 0;
}

.progress-text {
  text-align: center;
  margin-top: 5px;
  color: #606266;
}

.training-logs {
  margin-top: 20px;
}

.training-logs h3 {
  margin-bottom: 15px;
  font-size: 16px;
  color: #303133;
}

.no-logs {
  text-align: center;
  color: #909399;
  padding: 20px 0;
}
</style>