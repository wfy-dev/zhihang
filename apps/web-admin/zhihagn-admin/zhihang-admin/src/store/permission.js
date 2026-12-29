import { defineStore } from 'pinia'
import { h } from 'vue'
import { RouterView } from 'vue-router'
import request from '../utils/request'
import router from '../router'

// 使用 Vite 的 glob 批量导入 views 目录下所有的 .vue 文件
const modules = import.meta.glob('../views/**/*.vue')
const NestedRouteView = {
  name: 'NestedRouteView',
  render: () => h(RouterView)
}

export const usePermissionStore = defineStore('permission', {
  state: () => ({
    rawMenus: [],        // 从后端获取的原始菜单数据
    sidebarMenus: [],    // 转换后用于渲染侧边栏的路由对象数组
    buttonPerms: [],     // v-auth 指令需要的按钮权限数组
    isRoutesGenerated: false // 是否已经生成过路由的标记
  }),

  actions: {
    async generateRoutes() {
      try {
        let dynamicRoutes = []

        // 1. 尝试从缓存读取
        const cached = this.loadFromCache()
        if (cached) {
          console.log('从缓存加载动态路由')
          this.rawMenus = cached.menus || []
          this.buttonPerms = cached.buttonPerms || []
        } else {
          // 2. 缓存未命中，调用后端的接口获取菜单树和按钮权限
          console.log('从后端接口获取动态路由')
          const res = await request.get('/admin/system/menus')
          this.rawMenus = res.menus || []
          this.buttonPerms = res.buttonPerms || []
        }

        // 统一进行拼装、更名与补全，不修改数据库
        this.patchRawMenus()

        if (!cached) {
          this.saveToCache() // 保存已被拼装修改后的数据到缓存
        }

        // 3. 将后端的菜单树转换为 Vue Router 能识别的路由对象
        dynamicRoutes = this.mapMenusToRoutes(this.rawMenus)

        // 4. 动态挂载到咱们名为 'Layout' 的主框架下
        dynamicRoutes.forEach(route => {
          router.addRoute('Layout', route)
        })

        // 5. 将处理好的路由存入 state，用于侧边栏渲染
        this.sidebarMenus = dynamicRoutes

        // 6. 标记路由已生成完成
        this.isRoutesGenerated = true
        console.log('动态路由生成成功:', dynamicRoutes)
        return true
      } catch (error) {
        console.error('获取动态路由失败:', error)
        this.clearPermissions() // 发生错误时清空权限
        return false
      }
    },
    
    // 拼装、更名与补全三个大屏菜单（不改动数据库权限）
    patchRawMenus() {
      if (!this.rawMenus || !Array.isArray(this.rawMenus)) return

      // 寻找 'sys:dashboard:parent' (核心数据工作台)
      const dashboardParent = this.rawMenus.find(menu => menu.permCode === 'sys:dashboard:parent')
      if (dashboardParent) {
        if (!dashboardParent.children) {
          dashboardParent.children = []
        }

        // 1. 运营数据大屏 (sys:screen:view)
        let viewScreen = dashboardParent.children.find(menu => menu.permCode === 'sys:screen:view')
        if (viewScreen) {
          viewScreen.permName = '运营数据大屏'
        } else {
          viewScreen = {
            permId: 102,
            permCode: 'sys:screen:view',
            permName: '运营数据大屏',
            type: 'menu',
            sort_order: 2,
            parentId: 10,
            children: []
          }
          dashboardParent.children.push(viewScreen)
        }

        // 2. 安全监控大屏 (sys:screen:security)
        let securityScreen = dashboardParent.children.find(menu => menu.permCode === 'sys:screen:security')
        if (securityScreen) {
          securityScreen.permName = '安全监控大屏'
        } else {
          securityScreen = {
            permId: 103,
            permCode: 'sys:screen:security',
            permName: '安全监控大屏',
            type: 'menu',
            sort_order: 3,
            parentId: 10,
            children: []
          }
          dashboardParent.children.push(securityScreen)
        }

        // 3. 用户分析大屏 (sys:screen:analytics)
        let analyticsScreen = dashboardParent.children.find(menu => menu.permCode === 'sys:screen:analytics')
        if (!analyticsScreen) {
          analyticsScreen = {
            permId: 104,
            permCode: 'sys:screen:analytics',
            permName: '用户分析大屏',
            type: 'menu',
            sort_order: 4,
            parentId: 10,
            children: []
          }
          dashboardParent.children.push(analyticsScreen)
        }

        // 根据 sort_order 排序
        dashboardParent.children.sort((a, b) => (a.sort_order || 0) - (b.sort_order || 0))
      }
    },
    
    // 从缓存加载
    loadFromCache() {
      try {
        const cached = sessionStorage.getItem('dynamicRoutes')
        if (cached) {
          const data = JSON.parse(cached)
          const cacheTime = data.timestamp || 0
          const now = Date.now()
          const expireTime = 30 * 60 * 1000 // 30 分钟
          
          if (now - cacheTime < expireTime) {
            return data
          } else {
            console.log('缓存已过期，清除缓存')
            this.clearCache()
          }
        }
      } catch (error) {
        console.error('读取缓存失败:', error)
      }
      return null
    },
    
    // 保存到缓存
    saveToCache() {
      try {
        const data = {
          menus: this.rawMenus, // 只缓存原始、可序列化的菜单数据
          buttonPerms: this.buttonPerms,
          timestamp: Date.now()
        }
        sessionStorage.setItem('dynamicRoutes', JSON.stringify(data))
        console.log('动态路由已缓存')
      } catch (error) {
        console.error('保存缓存失败:', error)
      }
    },
    
    // 清除缓存
    clearCache() {
      try {
        sessionStorage.removeItem('dynamicRoutes')
      } catch (error) {
        console.error('清除缓存失败:', error)
      }
    },

    // 核心转换逻辑：将后端的 permCode 映射为本地路由
    mapMenusToRoutes(menus) {
      const routes = []
      
      if (!menus || !Array.isArray(menus)) {
        console.warn('菜单数据为空或格式不正确')
        return routes
      }
      
      menus.forEach(menu => {
        if (menu.type === 'button') {
          return
        }
        if (!menu.permCode || !menu.permName) {
          console.warn('菜单项缺少必要字段:', menu)
          return
        }
        
        let routePath = menu.permCode.replace(/:/g, '/')
        
        const pathMapping = {
          'sys/seeker/list': 'sys/user/seeker',
          'sys/seeker/monitor_list': 'sys/seeker/alerts',
          'sys/company/audit': 'sys/user/company/audit',
          'sys/company/credit': 'sys/user/company/credit',
          'sys/job/audit': 'market/job/audit',
          'sys/model/control': 'ai/model/control',
          'sys/ai/quality': 'ai/quality',
          'sys/question/bank': 'sys/ai/question/bank',
          'sys/experience/audit': 'sys/content/experience/audit',
          'sys/news/publish': 'sys/content/news/publish',
          'sys/resource/mgr': 'sys/content/resource/mgr',
          'sys/complaint/arbitration': 'sys/complaint/list',
          'market/complaint': 'sys/complaint/list', // 兼容旧的路由配置
          'sys/market/monitor': 'sys/market/monitor',
          'sys/screen/view': 'sys/screen/view',
          'sys/screen/security': 'sys/screen/security',
          'sys/screen/analytics': 'sys/screen/analytics',
          'sys/ops/audit': 'sys/ops/audit',
          'sys/ops/alert': 'sys/ops/alert',
          'sys/role/view': 'system/role',  // ✅ 角色管理路由映射
          'sys/external/import': 'sys/external-data/import',  // 外部数据导入
          'sys/external/record1': 'sys/external-data/record1',  // 基础台账列表
          'sys/external/record2': 'sys/external-data/record2',   // 详细服务台账列表
          'sys/external/statistics': 'sys/external-data/statistics',  // 数据统计仪表盘
          'sys/external/agent': 'sys/external-data/agent',  // 就业智能体支撑
          'admin/data-claim/review': 'sys/data-claim/review'  // 数据认领审核
        }
        
        if (pathMapping[routePath]) {
          routePath = pathMapping[routePath]
        }
        
        const path = routePath.startsWith('/') ? routePath : `/${routePath}`
        const icon = menu.icon || this.getIconByPermCode(menu.permCode)
        
        const route = {
          path: path,
          name: menu.permCode,
          meta: { 
            title: menu.permName, 
            icon: icon,
            permId: menu.permId,
            type: menu.type,
            sort_order: menu.sort_order || 0
          },
          children: []
        }

        const componentPath = `../views/${routePath}.vue`
        const indexPath = `../views/${routePath}/index.vue`
        
        if (menu.children && menu.children.length > 0) {
          const childRoutes = this.mapMenusToRoutes(menu.children)
          if (childRoutes.length > 0) {
            if (modules[componentPath]) {
              route.component = modules[componentPath]
            } else if (modules[indexPath]) {
              route.component = modules[indexPath]
            } else {
              route.component = NestedRouteView
            }
            route.children = childRoutes
          }
        } else {
          if (modules[componentPath]) {
            route.component = modules[componentPath]
          } else if (modules[indexPath]) {
            route.component = modules[indexPath]
          } else {
            console.warn(`未找到对应组件: ${componentPath} 或 ${indexPath}，请检查文件路径是否正确`)
            console.warn(`提示：可以在 src/views${path} 目录下创建 index.vue 文件`)
            route.component = () => import('../views/sys/dashboard/menu.vue') // Fallback component
          }
        }
        
        routes.push(route)
      })
      
      routes.sort((a, b) => (a.meta.sort_order || 0) - (b.meta.sort_order || 0))
      
      return routes
    },
    
    getIconByPermCode(permCode) {
      const iconMap = {
        'sys:dashboard:parent': 'House',
        'sys:dashboard:index': 'DataAnalysis',
        'sys:screen:view': 'Monitor',
        'sys:screen:security': 'Lock',
        'sys:screen:analytics': 'TrendCharts',
        'sys:user:parent': 'User',
        'sys:seeker:list': 'View',
        'sys:seeker:monitor_list': 'Bell',
        'sys:seeker:status': 'Switch',
        'sys:seeker:behavior': 'Tickets',
        'sys:company:audit': 'DocumentChecked',
        'sys:company:audit_action': 'Edit',
        'sys:company:credit': 'Star',
        'sys:company:adjust_credit': 'EditPen',
        'sys:market:parent': 'ShoppingCart',
        'sys:job:audit': 'Briefcase',
        'sys:job:ban': 'CircleCloseFilled',
        'sys:complaint:arbitration': 'ChatLine',
        'sys:complaint:verdict': 'Edit',
        'sys:market:monitor': 'VideoCamera',
        'sys:ai:parent': 'Cpu',
        'sys:ai:quality': 'TrendCharts',
        'sys:annotation:assign': 'List',
        'sys:model:control': 'Box',
        'sys:model:deploy': 'Upload',
        'sys:question:bank': 'Reading',
        'sys:question:action': 'Edit',
        'sys:content:parent': 'EditPen',
        'sys:experience:audit': 'DocumentChecked',
        'sys:experience:action': 'Edit',
        'sys:news:publish': 'DocumentAdd',
        'sys:resource:mgr': 'Collection',
        'sys:resource:action': 'Edit',
        'sys:ops:parent': 'Setting',
        'sys:ops:audit': 'Document',
        'sys:ops:alert': 'Bell',
        'sys:system': 'Setting',  // ✅ 系统管理图标
        'sys:role:view': 'UserFilled',  // ✅ 角色管理图标
        'sys:external:parent': 'FolderOpened',  // 外部数据管理
        'sys:external:import': 'Upload',  // 数据导入
        'sys:external:record1': 'Files',  // 基础台账
        'sys:external:record2': 'Document',  // 详细服务台账
        'sys:external:statistics': 'DataAnalysis',  // 数据统计
        'sys:external:agent': 'MagicStick',  // 就业智能体支撑
        'default': 'Menu'
      }
      
      if (iconMap[permCode]) return iconMap[permCode]
      const parts = permCode.split(':')
      for (let i = parts.length; i > 0; i--) {
        const prefix = parts.slice(0, i).join(':')
        if (iconMap[prefix]) return iconMap[prefix]
      }
      return iconMap['default']
    },
    
    clearPermissions() {
      this.rawMenus = []
      this.sidebarMenus = []
      this.buttonPerms = []
      this.isRoutesGenerated = false
      this.clearCache()
    }
  }
})
