<template>
  <div id="app">
    <el-container style="min-height: 100vh;">
      <el-header style="background-color: #1E40AF; color: white;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <h1>FedLearn 联邦学习平台</h1>
          <el-button type="primary" icon="el-icon-user" size="small">
            管理员
          </el-button>
        </div>
      </el-header>
      <el-container>
        <el-aside width="200px" style="background-color: #3B82F6;">
          <el-menu
            default-active="1"
            class="el-menu-vertical-demo"
            text-color="white"
            active-text-color="#ffd04b"
            background-color="#3B82F6"
          >
            <el-menu-item index="1" route="/dashboard">
              <template #title>
                <i class="el-icon-s-home"></i>
                <span>仪表盘</span>
              </template>
            </el-menu-item>
            <el-menu-item index="2" route="/clients">
              <template #title>
                <i class="el-icon-user"></i>
                <span>客户端管理</span>
              </template>
            </el-menu-item>
            <el-menu-item index="3" route="/tasks">
              <template #title>
                <i class="el-icon-s-order"></i>
                <span>任务管理</span>
              </template>
            </el-menu-item>
            <el-menu-item index="4" route="/models">
              <template #title>
                <i class="el-icon-s-management"></i>
                <span>模型聚合</span>
              </template>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main style="background-color: #F1F5F9;">
          <router-view/>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script>
import { defineComponent } from 'vue'

export default defineComponent({
  name: 'App'
})
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #2c3e50;
}

.el-header, .el-footer {
  padding: 0 20px;
}
</style>