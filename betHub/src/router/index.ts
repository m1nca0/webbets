import { createRouter, createWebHistory } from 'vue-router'
import App from '../App.vue'
import SportsView from '@/views/SportsView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'SportsView',
      component: SportsView
    } 
  ]
})

export default router
