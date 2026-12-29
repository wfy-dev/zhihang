import request from '@/utils/request'

/**
 * 获取角色列表
 */
export function getRoleList(params) {
  return request({
    url: '/admin/system/roles/list',
    method: 'get',
    params
  })
}

/**
 * 获取所有角色
 */
export function getAllRoles() {
  return request({
    url: '/admin/system/roles/all',
    method: 'get'
  })
}

/**
 * 获取角色详情
 */
export function getRoleById(id) {
  return request({
    url: `/admin/system/roles/${id}`,
    method: 'get'
  })
}

/**
 * 新增角色
 */
export function addRole(data) {
  return request({
    url: '/admin/system/roles',
    method: 'post',
    data
  })
}

/**
 * 更新角色
 */
export function updateRole(id, data) {
  return request({
    url: `/admin/system/roles/${id}`,
    method: 'put',
    data
  })
}

/**
 * 删除角色
 */
export function deleteRole(id) {
  return request({
    url: `/admin/system/roles/${id}`,
    method: 'delete'
  })
}

/**
 * 获取权限树
 */
export function getPermissionTree() {
  return request({
    url: '/admin/system/roles/permissions/tree',
    method: 'get'
  })
}

/**
 * 获取角色权限
 */
export function getRolePermissions(roleId) {
  return request({
    url: `/admin/system/roles/${roleId}/permissions`,
    method: 'get'
  })
}

/**
 * 保存角色权限
 */
export function saveRolePermissions(roleId, permIds) {
  return request({
    url: `/admin/system/roles/${roleId}/permissions`,
    method: 'post',
    data: { permIds }
  })
}

/**
 * 获取用户角色
 */
export function getUserRoles(userId) {
  return request({
    url: `/admin/system/roles/user/${userId}`,
    method: 'get'
  })
}

/**
 * 分配用户角色
 */
export function assignUserRoles(userId, roleIds) {
  return request({
    url: `/admin/system/roles/user/${userId}/assign`,
    method: 'post',
    data: { roleIds }
  })
}
