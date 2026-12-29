import { createRouter, createWebHistory } from 'vue-router';
import InterviewLayout from '../views/InterviewLayout.vue';
import Login from '../views/Login.vue'; // 导入新登录文件
import SSO from '../views/SSO.vue'; // SSO认证页面

const routes = [
  {
    path: '/',
    redirect: '/login' // 默认打开网站时，直接进入登录页面
  },
  {
    path: '/sso',
    name: 'SSO',
    component: SSO // SSO单点登录页面
  },
  {
    path: '/login',
    name: 'Login',
    component: Login // 登录页面作为独立的一级路由，没有任何菜单栏打扰
  },
  {
    path: '/interview',
    component: InterviewLayout, // 登录后才会渲染的后台总框架外壳
    children: [
      {
        path: 'room',
        // 进来就是“确认并开始面试”卡片
        component: () => import('../views/InterviewRoom.vue')
      },
      {
        path: 'active-room',
        // 真正的 3D 数字人面试房间
        component: () => import('../views/ActiveRoom.vue')
      },
      {
        path: 'result',
        name: 'InterviewResult',
        component: () => import('../views/InterviewResult.vue')
      },
      {
        path: 'history',
        component: () => import('../views/HistoryList.vue')
      },
      {
        path: 'detail/:id',
        component: () => import('../views/HistoryDetail.vue')
      },
      {
        path: 'resume',
        name: 'MyResume',
        component: () => import('../views/MyResume.vue')
      }
    ]
  }
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
});

export default router;