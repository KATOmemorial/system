<template>
  <div class="connection-container">
    <el-card class="box-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>服务器连接配置</span>
        </div>
      </template>

      <el-form ref="connectionForm" :model="formData" :rules="rules" label-width="120px" class="connection-form">
        <el-form-item label="服务器IP" prop="serverIp">
          <el-input v-model="formData.serverIp" placeholder="请输入服务器IP地址" />
        </el-form-item>

        <el-form-item label="服务器端口" prop="serverPort">
          <el-input v-model="formData.serverPort" type="number" placeholder="请输入服务器端口号" />
        </el-form-item>

        <el-form-item label="设备名称" prop="deviceName">
          <el-input v-model="formData.deviceName" placeholder="请输入设备名称" />
        </el-form-item>

        <el-form-item label="数据量" prop="dataAmount">
          <el-input v-model="formData.dataAmount" type="number" placeholder="请输入数据量" />
        </el-form-item>

        <el-form-item>
          <div class="connection-status">
            <span>连接状态: </span>
            <span v-if="connectionStatus === 'disconnected'" class="status-disconnected">未连接</span>
            <span v-else-if="connectionStatus === 'connecting'" class="status-connecting">连接中</span>
            <span v-else-if="connectionStatus === 'connected'" class="status-connected">已连接 (client_id: {{ clientId }})</span>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="connectToServer" :loading="connectionStatus === 'connecting'" :disabled="connectionStatus === 'connected'">
            {{ connectionStatus === 'connected' ? '已连接' : '连接服务器' }}
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script>
import { ref, reactive } from 'vue';
import { ElMessage } from 'element-plus';
import axios from 'axios';
import router from '../router';
import io from 'socket.io-client';

export default {
  name: 'Connection',
  setup() {
    const connectionForm = ref(null);
    const formData = reactive({
      serverIp: '192.168.1.xxx',
      serverPort: 5000,
      deviceName: '',
      dataAmount: 0
    });

    const connectionStatus = ref('disconnected'); // disconnected, connecting, connected
    const clientId = ref('');
    let socket = null;

    // 表单验证规则
    const rules = {
      serverIp: [
        { required: true, message: '请输入服务器IP地址', trigger: 'blur' },
        { pattern: /^((25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}(25[0-5]|2[0-4]\d|[01]?\d\d?)$/, message: '请输入有效的IP地址', trigger: 'blur' }
      ],
      serverPort: [
        { required: true, message: '请输入服务器端口号', trigger: 'blur' },
        { type: 'number', message: '端口号必须为数字', trigger: 'blur' },
        { min: 1, max: 65535, message: '端口号范围为1-65535', trigger: 'blur' }
      ],
      deviceName: [
        { required: true, message: '请输入设备名称', trigger: 'blur' }
      ],
      dataAmount: [
        { required: true, message: '请输入数据量', trigger: 'blur' },
        { type: 'number', message: '数据量必须为数字', trigger: 'blur' },
        { min: 0, message: '数据量不能为负数', trigger: 'blur' }
      ]
    };

    // 连接服务器
    const connectToServer = () => {
      connectionForm.value.validate((valid) => {
        if (valid) {
          connectionStatus.value = 'connecting';

          const serverUrl = `http://${formData.serverIp}:${formData.serverPort}`;

          // 保存配置到本地
          const config = {
            serverIp: formData.serverIp,
            serverPort: formData.serverPort,
            deviceName: formData.deviceName,
            dataAmount: formData.dataAmount
          };
          localStorage.setItem('fedlearn_config', JSON.stringify(config));

          // 调用后端注册接口
          axios.post(`${serverUrl}/api/client/register`, {
            device_name: formData.deviceName,
            data_amount: formData.dataAmount
          })
          .then(response => {
            const { client_id, token } = response.data;
            clientId.value = client_id;

            // 保存客户端ID和令牌
            localStorage.setItem('fedlearn_client_id', client_id);
            localStorage.setItem('fedlearn_token', token);

            // 连接WebSocket
            socket = io(serverUrl, {
              auth: { token: token },
              transports: ['websocket']
            });

            socket.on('connect', () => {
              connectionStatus.value = 'connected';
              ElMessage.success('连接服务器成功');
              
              // 连接成功后跳转至状态页面
              setTimeout(() => {
                router.push('/dashboard');
              }, 1000);
            });

            socket.on('disconnect', () => {
              connectionStatus.value = 'disconnected';
              ElMessage.warning('与服务器断开连接');
            });

            socket.on('connect_error', (error) => {
              connectionStatus.value = 'disconnected';
              ElMessage.error(`连接失败: ${error.message}`);
            });
          })
          .catch(error => {
            connectionStatus.value = 'disconnected';
            ElMessage.error(`注册失败: ${error.response?.data?.message || error.message}`);
          });
        }
      });
    };

    // 检查是否有保存的配置
    const savedConfig = localStorage.getItem('fedlearn_config');
    if (savedConfig) {
      const config = JSON.parse(savedConfig);
      formData.serverIp = config.serverIp;
      formData.serverPort = config.serverPort;
      formData.deviceName = config.deviceName;
      formData.dataAmount = config.dataAmount;
    }

    return {
      connectionForm,
      formData,
      rules,
      connectionStatus,
      clientId,
      connectToServer
    };
  }
};
</script>

<style scoped>
.connection-container {
  max-width: 600px;
  margin: 50px auto;
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.connection-form {
  margin-top: 20px;
}

.connection-status {
  margin: 15px 0;
  padding: 10px;
  border-radius: 4px;
  background-color: #f5f5f5;
}

.status-disconnected {
  color: #f56c6c;
}

.status-connecting {
  color: #e6a23c;
}

.status-connected {
  color: #67c23a;
}
</style>