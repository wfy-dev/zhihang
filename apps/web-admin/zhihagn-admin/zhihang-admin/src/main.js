import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'

// 引入你定义的 CSS 变量
import './assets/styles/index.scss'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(router)
app.use(ElementPlus)

// 注册全局自定义指令 v-auth (别名，指向permission逻辑)
import { usePermissionStore } from './store/permission'
import permissionDirective from './directives/permission'

app.directive('auth', {
  mounted(el, binding) {
    const { value } = binding
    const permissionStore = usePermissionStore()

    // 如果该元素绑定的权限标识，不在当前用户的 buttonPerms 数组里
    if (value && !permissionStore.buttonPerms.includes(value)) {
      // 直接把这个 DOM 元素从页面上物理移除，防止用户改 CSS 强行显示
      el.parentNode && el.parentNode.removeChild(el)
    }
  }
})

// 注册新的权限指令 v-permission
app.directive('permission', permissionDirective)

app.mount('#app')
