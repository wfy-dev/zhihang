import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import PortalLayout from '../views/layouts/PortalLayout.vue'
import RecruitManageView from '../views/hr/RecruitManageView.vue'
import RecruitAgentView from '../views/hr/RecruitAgentView.vue'
import TalentSearchView from '../views/hr/TalentSearchView.vue'
import AiTrainingView from '../views/hr/AiTrainingView.vue'
import EffectAnalysisView from '../views/hr/EffectAnalysisView.vue'
import NotificationsView from '../views/hr/NotificationsView.vue'
import TodoView from '../views/hr/TodoView.vue'
import { hasValidSession } from '../services/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/',
      component: PortalLayout,
      redirect: '/recruit',
      children: [
        {
          path: 'recruit',
          component: RecruitManageView,
          meta: { title: '招聘管理' },
        },
        {
          path: 'recruit-agent',
          component: RecruitAgentView,
          meta: { title: '招聘智能体' },
        },
        {
          path: 'talent-search',
          component: TalentSearchView,
          meta: { title: '外部人才库检索' },
        },
        {
          path: 'ai-training',
          component: AiTrainingView,
          meta: { title: 'AI训练中心' },
        },
        {
          path: 'effect',
          component: EffectAnalysisView,
          meta: { title: '招聘效果分析' },
        },
        {
          path: 'notifications',
          component: NotificationsView,
          meta: { title: '通知中心' },
        },
        {
          path: 'todos',
          component: TodoView,
          meta: { title: '待办中心' },
        },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const loggedIn = hasValidSession()
  if (to.path !== '/login' && !loggedIn) {
    return '/login'
  }
  if (to.path === '/login' && loggedIn) {
    return '/recruit'
  }
  return true
})
export default router
