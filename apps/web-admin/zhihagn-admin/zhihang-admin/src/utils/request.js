import axios from 'axios';
import router from '../router';
import { ElMessage } from 'element-plus';

// 1. 创建 axios 实例
const service = axios.create({
  baseURL: import.meta.env.VITE_APP_BASE_API || '/api',
  timeout: 10000,
});

// 2. 请求拦截器：自动携带 Token
service.interceptors.request.use(
  (config) => {
    console.log('🌐 发起请求:', {
      url: config.url,
      method: config.method,
      baseURL: config.baseURL,
      fullURL: `${config.baseURL}${config.url}`,
      data: config.data,
      params: config.params
    });
    
    const token = localStorage.getItem('token');
    if (token && config.headers) {
      config.headers['Authorization'] = `Bearer ${token}`;
      console.log('🔑 已携带 Token');
    } else {
      console.warn('⚠️ 未找到 Token');
    }
    return config;
  },
  (error) => {
    console.error('❌ 请求拦截器错误:', error);
    return Promise.reject(error);
  }
);

// 3. 响应拦截器：处理 401 踢出逻辑
service.interceptors.response.use(
  (response) => {
    console.log('📥 收到响应:', {
      url: response.config.url,
      status: response.status,
      data: response.data
    });
    
    // 特殊处理：如果响应是 Blob（文件下载），直接返回
    if (response.data instanceof Blob) {
      console.log('✅ 检测到 Blob 响应，直接返回');
      return response.data;
    }
    
    const res = response.data;
    // 根据提供的接口文档，成功的状态码是 0
    // 原来假设是 200，现在修改为 0
    if (res.code !== 0 && res.code !== 200) {
      console.error('❌ 业务错误:', { code: res.code, msg: res.msg || res.message });
      ElMessage.error(res.msg || res.message || 'Error');

      // 如果是 401 未授权
      if (res.code === 401) {
        console.warn('🔒 Token 失效，跳转登录页');
        localStorage.removeItem('token');
        router.push('/login');
      }
      return Promise.reject(new Error(res.msg || res.message || 'Error'));
    } else {
      console.log('✅ 请求成功，返回 data:', res.data);
      return res.data; // 直接剥离外层，返回核心数据
    }
  },
  (error) => {
    console.error('❌ HTTP 错误:', {
      status: error.response?.status,
      statusText: error.response?.statusText,
      message: error.message,
      url: error.config?.url
    });
    
    // 处理 HTTP 状态码为 401 的情况
    if (error.response && error.response.status === 401) {
      console.warn('🔒 HTTP 401，跳转登录页');
      localStorage.removeItem('token');
      router.push('/login');
    } else {
      ElMessage.error(error.message || '网络请求错误');
    }
    return Promise.reject(error);
  }
);

export default service;
