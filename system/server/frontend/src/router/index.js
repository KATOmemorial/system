import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import ClientManagement from '../views/ClientManagement.vue'
import TaskManagement from '../views/TaskManagement.vue'
import ModelAggregation from '../views/ModelAggregation.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/clients',
    name: 'ClientManagement',
    component: ClientManagement
  },
  {
    path: '/tasks',
    name: 'TaskManagement',
    component: TaskManagement
  },
  {
    path: '/models',
    name: 'ModelAggregation',
    component: ModelAggregation
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router