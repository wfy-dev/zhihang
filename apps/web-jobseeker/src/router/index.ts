import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import ProductHomeView from '../views/ProductHomeView.vue'
import PortalLayout from '../views/layouts/PortalLayout.vue'
import HomeView from '../views/jobseeker/HomeView.vue'
import JobsView from '../views/jobseeker/JobsView.vue'
import InterviewView from '../views/jobseeker/InterviewView.vue'
import CommunityView from '../views/jobseeker/CommunityView.vue'
import CareerView from '../views/jobseeker/CareerView.vue'
import LearningView from '../views/jobseeker/LearningView.vue'
import ProfileView from '../views/jobseeker/ProfileView.vue'
import DataClaimView from '../views/jobseeker/DataClaimView.vue'
import EmploymentAgentView from '../views/jobseeker/EmploymentAgentView.vue'
import { hasValidSession } from '../services/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'productHome',
      component: ProductHomeView,
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/app',
      component: PortalLayout,
      redirect: '/app/home',
      children: [
        {
          path: 'home',
          name: 'home',
          component: HomeView,
          meta: { title: '首页仪表盘' },
        },
        {
          path: 'jobs',
          name: 'jobs',
          component: JobsView,
          meta: { title: '岗位投递' },
        },
        {
          path: 'employment-agent',
          name: 'employmentAgent',
          component: EmploymentAgentView,
          meta: { title: '就业智能体' },
        },
        {
          path: 'interview',
          name: 'interview',
          component: InterviewView,
          meta: { title: '智能面试联调' },
        },
        {
          path: 'community',
          name: 'community',
          component: CommunityView,
          meta: { title: '通知中心' },
        },
        {
          path: 'career',
          name: 'career',
          component: CareerView,
          meta: { title: '待办中心' },
        },
        {
          path: 'learning',
          name: 'learning',
          component: LearningView,
          meta: { title: '学习推荐' },
        },
        {
          path: 'profile',
          name: 'profile',
          component: ProfileView,
          meta: { title: '简历与画像' },
        },
        {
          path: 'data-claim',
          name: 'dataClaim',
          component: DataClaimView,
          meta: { title: '数据认领与激活' },
        },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const loggedIn = hasValidSession()

  if (to.path.startsWith('/app') && !loggedIn) {
    return '/login'
  }
  if (to.path === '/login' && loggedIn) {
    return '/app/home'
  }
  return true
})
export default router
