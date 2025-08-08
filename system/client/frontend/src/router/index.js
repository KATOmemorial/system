import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import ModelTraining from '../views/ModelTraining.vue'
import ModelParameters from '../views/ModelParameters.vue'
import Settings from '../views/Settings.vue'
import Connection from '../views/Connection.vue'
import LocalStatus from '../views/LocalStatus.vue'

const routes = [
  {
    path: '/',
    redirect: '/connection'
  },
  {
    path: '/connection',
    name: 'Connection',
    component: Connection
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/training',
    name: 'ModelTraining',
    component: ModelTraining
  },
  {
    path: '/parameters',
    name: 'ModelParameters',
    component: ModelParameters
  },
  {
    path: '/settings',
    name: 'Settings',
    component: Settings
  },
  {
    path: '/local-status',
    name: 'LocalStatus',
    component: LocalStatus
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

export default router