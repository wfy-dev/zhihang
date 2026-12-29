<template>
  <el-dialog
    v-model="visible"
    title="配置权限"
    width="700px"
    @close="handleClose"
  >
    <div v-loading="loading">
      <el-tree
        ref="treeRef"
        :data="menuTree"
        show-checkbox
        node-key="permId"
        :props="{ label: 'permName', children: 'children' }"
        :default-checked-keys="checkedKeys"
        check-strictly
        style="max-height: 500px; overflow-y: auto;"
      />
    </div>
    <template #footer>
      <el-button @click="visible = false">取消</el-button>
      <el-button type="primary" @click="handleSavePermission" :loading="saving">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { getPermissionTree, getRolePermissions, saveRolePermissions } from '@/api/role'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  roleId: {
    type: Number,
    default: null
  }
})

const emit = defineEmits(['update:modelValue', 'success'])

const visible = ref(false)
const loading = ref(false)
const saving = ref(false)
const treeRef = ref(null)
const menuTree = ref([])
const checkedKeys = ref([])

// 监听 visible 变化
watch(() => props.modelValue, (val) => {
  visible.value = val
  if (val && props.roleId) {
    loadPermissions()
  }
})

watch(visible, (val) => {
  emit('update:modelValue', val)
})

// 加载权限数据
const loadPermissions = async () => {
  loading.value = true
  try {
    // 并行加载权限树和角色权限
    const [treeRes, permsRes] = await Promise.all([
      getPermissionTree(),
      getRolePermissions(props.roleId)
    ])

    menuTree.value = treeRes || []
    checkedKeys.value = permsRes || []

    console.log('✅ 权限树加载成功:', menuTree.value)
    console.log('✅ 角色权限加载成功:', checkedKeys.value)
  } catch (error) {
    console.error('❌ 加载权限失败:', error)
    ElMessage.error('加载权限失败')
  } finally {
    loading.value = false
  }
}

// 保存权限
const handleSavePermission = async () => {
  if (!treeRef.value) return

  saving.value = true
  try {
    const checkedKeys = treeRef.value.getCheckedKeys()
    const halfCheckedKeys = treeRef.value.getHalfCheckedKeys()

    // 合并全选和半选的节点ID
    const allPermIds = [...checkedKeys, ...halfCheckedKeys]

    console.log('📤 保存权限:', allPermIds)

    await saveRolePermissions(props.roleId, allPermIds)

    ElMessage.success('权限配置成功')
    visible.value = false
    emit('success')
  } catch (error) {
    console.error('❌ 权限配置失败:', error)
    ElMessage.error('权限配置失败')
  } finally {
    saving.value = false
  }
}

// 关闭对话框
const handleClose = () => {
  menuTree.value = []
  checkedKeys.value = []
}
</script>

<style scoped lang="scss">
.el-tree {
  :deep(.el-tree-node__content) {
    height: 32px;
  }
}
</style>
