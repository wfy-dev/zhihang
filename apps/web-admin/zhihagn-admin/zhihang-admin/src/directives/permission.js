/**
 * 权限指令 v-permission
 * 用法: <el-button v-permission="'sys:company:audit'">审核</el-button>
 */

import { hasPermission } from '@/utils/permission';

export default {
  mounted(el, binding) {
    const { value } = binding;
    
    if (value && !hasPermission(value)) {
      el.parentNode && el.parentNode.removeChild(el);
    }
  },
  
  updated(el, binding) {
    const { value } = binding;
    
    if (value && !hasPermission(value)) {
      el.style.display = 'none';
    } else {
      el.style.display = '';
    }
  }
};
