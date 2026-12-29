import { createRouter, createWebHistory } from 'vue-router'
import { usePermissionStore } from '../store/permission'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/login/index.vue')
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('../layout/index.vue'),
    redirect: '/sys/dashboard/menu', // 默认跳仪表盘
    children: [

      {
        path: 'sys/external-data/agent',
        name: 'EmploymentAgentSupport',
        component: () => import('../views/sys/external-data/agent.vue'),
        meta: { title: '就业智能体支撑' }
      },
      // 注意：其他业务模块由后端动态菜单控制，不需要在此静态配置
    ]
  },
  // 临时兜底路由：处理动态路由加载前的路径匹配警告
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('../layout/index.vue'),
    meta: { hidden: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 白名单路径
const whiteList = ['/login', '/404']

router.beforeEach(async (to, from, next) => {
  const token = localStorage.getItem('token')

  if (token) {
    if (to.path === '/login') {
      next({ path: '/' }) // 有 token 还去登录页，踢回首页
    } else {
      const permissionStore = usePermissionStore()
      // 判断是否已经生成过动态路由
      if (!permissionStore.isRoutesGenerated) {
        try {
          // 重新拉取菜单树并动态 addRoute
          const success = await permissionStore.generateRoutes()
          if (success) {
            // ⚠️ 极其关键的一行代码：
            // addRoute 是异步的，必须用 { ...to, replace: true } 确保路由挂载完成后再跳转，否则会白屏或 404
            next({ ...to, replace: true })
          } else {
            // 接口报错（可能 token 失效了）
            localStorage.removeItem('token')
            next(`/login?redirect=${to.path}`)
          }
        } catch (error) {
          localStorage.removeItem('token')
          next(`/login?redirect=${to.path}`)
        }
      } else {
        // 如果路由已经生成过了，直接放行
        next()
      }
    }
  } else {
    // 没有 token
    if (whiteList.includes(to.path)) {
      next() // 在白名单里，直接放行
    } else {
      next(`/login?redirect=${to.path}`) // 没权限，踢回登录页并记住原来想去的地方
    }
  }
})

export default router
