<template>
  <div class="client-management-container">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>客户端管理</span>
          <el-button type="primary" size="small" @click="refreshClients">
            <i class="el-icon-refresh"></i> 刷新
          </el-button>
        </div>
      </template>
      <el-table :data="clients" style="width: 100%">
        <el-table-column prop="client_id" label="客户端ID" width="180"></el-table-column>
        <el-table-column prop="name" label="名称" width="120"></el-table-column>
        <el-table-column prop="ip_address" label="IP地址" width="140"></el-table-column>
        <el-table-column prop="port" label="端口" width="80"></el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag
              :type="scope.row.status === 'online' ? 'success' : 'danger'"
              size="small"
            >
              {{ scope.row.status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="last_connected" label="最后连接时间"></el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="viewClientDetails(scope.row.client_id)"
            >
              详情
            </el-button>
            <el-button
              type="danger"
              size="small"
              @click="removeClient(scope.row.client_id)"
              style="margin-left: 5px;"
            >
              移除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 客户端详情对话框 -->
    <el-dialog
      v-model="clientDetailsVisible"
      title="客户端详情"
      :width="'50%'"
    >
      <div v-if="selectedClient">
        <el-descriptions title="基本信息" :column="2">
          <el-descriptions-item label="客户端ID">{{ selectedClient.client_id }}</el-descriptions-item>
          <el-descriptions-item label="名称">{{ selectedClient.name }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ selectedClient.ip_address }}</el-descriptions-item>
          <el-descriptions-item label="端口">{{ selectedClient.port }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ selectedClient.status }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(selectedClient.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="最后连接时间">{{ formatDate(selectedClient.last_connected) }}</el-descriptions-item>
        </el-descriptions>

        <el-divider></el-divider>

        <el-descriptions title="任务信息" :column="1">
          <el-descriptions-item label="已分配任务">
            <el-tag v-for="task in clientTasks" :key="task.task_id" style="margin-right: 5px;">
              {{ task.name }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>
      <template #footer>
        <el-button @click="clientDetailsVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { defineComponent, onMounted, ref, getCurrentInstance } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

export default defineComponent({
  name: 'ClientManagement',
  setup() {
    const { proxy } = getCurrentInstance()
    
    const clients = ref([])
    const clientDetailsVisible = ref(false)
    const selectedClient = ref(null)
    const clientTasks = ref([])

    const fetchClients = async () => {
      try {
        const response = await axios.get('/api/clients')
        clients.value = response.data
      } catch (error) {
        console.error('Failed to fetch clients:', error)
        ElMessage.error('获取客户端列表失败')
      }
    }

    const viewClientDetails = async (clientId) => {
      try {
        const response = await axios.get(`/api/clients/${clientId}`)
        selectedClient.value = response.data

        // 获取客户端任务（简化版，实际应用中应该有专门的API）
        const tasksResponse = await axios.get('/api/tasks')
        clientTasks.value = tasksResponse.data.filter(task => task.client_id === selectedClient.value.id)

        clientDetailsVisible.value = true
      } catch (error) {
        console.error('Failed to fetch client details:', error)
        ElMessage.error('获取客户端详情失败')
      }
    }

    const removeClient = async (clientId) => {
      // 实际应用中应该有删除客户端的API
      ElMessageBox.confirm('确定要移除这个客户端吗？', '确认', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          // 这里只是模拟删除，实际应用中应该调用API
          clients.value = clients.value.filter(client => client.client_id !== clientId)
          ElMessage({ type: 'success', message: '移除成功' })
        } catch (error) {
          console.error('Failed to remove client:', error)
          ElMessage.error('移除失败')
        }
      }).catch(() => {
        ElMessage({ type: 'info', message: '已取消移除' })
      })
    }

    const formatDate = (dateString) => {
      if (!dateString) return 'N/A'
      const date = new Date(dateString)
      return date.toLocaleString()
    }

    onMounted(() => {
      fetchClients()

      // 设置WebSocket监听客户端状态更新
      if (proxy.$socket) {
        proxy.$socket.on('client_status_update', (data) => {
          const index = clients.value.findIndex(client => client.client_id === data.client_id)
          if (index !== -1) {
            clients.value[index].status = data.status
            clients.value[index].last_connected = data.last_connected
          }
        })
      }
    })

    return {
      clients,
      clientDetailsVisible,
      selectedClient,
      clientTasks,
      fetchClients,
      viewClientDetails,
      removeClient,
      formatDate,
      refreshClients: fetchClients
    }
  }
})
</script>

<style scoped>
.client-management-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>