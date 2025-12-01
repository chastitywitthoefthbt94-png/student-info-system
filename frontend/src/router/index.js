import { createRouter, createWebHistory } from 'vue-router'
import StudentList from '../views/StudentList.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: StudentList
    },
    {
      path: '/about',
      name: 'about',
      // 懒加载组件
      component: () => import('../views/AboutView.vue')
    }
  ]
})

export default router