/**
 * 权限检查工具函数
 * 用于前端判断用户是否有权限访问某些功能
 */

/**
 * 检查用户是否拥有指定权限
 * @param {string} permission - 权限代码，如 'sys:company:audit'
 * @returns {boolean} 是否有权限
 */
export function hasPermission(permission) {
  const userPermissions = getUserPermissions();
  return userPermissions.includes(permission);
}

/**
 * 检查用户是否拥有任意一个权限
 * @param {string[]} permissions - 权限代码数组
 * @returns {boolean} 是否有任意权限
 */
export function hasAnyPermission(permissions) {
  const userPermissions = getUserPermissions();
  return permissions.some(p => userPermissions.includes(p));
}

/**
 * 检查用户是否拥有所有权限
 * @param {string[]} permissions - 权限代码数组
 * @returns {boolean} 是否拥有所有权限
 */
export function hasAllPermissions(permissions) {
  const userPermissions = getUserPermissions();
  return permissions.every(p => userPermissions.includes(p));
}

/**
 * 获取用户所有权限
 * @returns {string[]} 权限代码数组
 */
export function getUserPermissions() {
  try {
    const userInfo = localStorage.getItem('userInfo');
    if (!userInfo) return [];
    
    const parsed = JSON.parse(userInfo);
    return parsed.permissions || [];
  } catch (e) {
    console.error('获取用户权限失败:', e);
    return [];
  }
}

/**
 * 过滤有权限的菜单项
 * @param {Array} menuList - 原始菜单列表
 * @returns {Array} 过滤后的菜单列表
 */
export function filterMenuByPermission(menuList) {
  return menuList.filter(menu => {
    // 如果菜单没有配置权限，则默认显示
    if (!menu.permission) return true;
    
    // 检查是否有权限
    return hasPermission(menu.permission);
  }).map(menu => {
    // 递归过滤子菜单
    if (menu.children && menu.children.length > 0) {
      return {
        ...menu,
        children: filterMenuByPermission(menu.children)
      };
    }
    return menu;
  });
}
