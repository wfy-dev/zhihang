<template>
  <div class="menu-management">
    <el-card shadow="hover" class="zh-card">
      <template #header>
        <div class="card-header">
          <span>菜单管理</span>
          <el-button type="primary" size="small" @click="handleAdd(null)">
            <el-icon><Plus /></el-icon>
            新增菜单
          </el-button>
        </div>
      </template>

      <!-- 表格 -->
      <el-table 
        :data="tableData" 
        style="width: 100%" 
        v-loading="loading"
        row-key="permId"
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
      >
        <el-table-column prop="permName" label="菜单名称" min-width="200" />
        <el-table-column prop="permCode" label="权限编码" min-width="200" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'menu' ? 'primary' : 'success'">
              {{ row.type === 'menu' ? '菜单' : '按钮' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="icon" label="图标" width="100">
          <template #default="{ row }">
            <el-icon v-if="row.icon"><component :is="getIconComponent(row.icon)" /></el-icon>
          </template>
        </el-table-column>
        <el-table-column prop="sortOrder" label="排序" width="80" />
        <el-table-column prop="createTime" label="创建时间" width="180" />
        <el-table-column label="操作" fixed="right" width="250">
          <template #default="{ row }">
            <el-button 
              type="primary" 
              size="small" 
              @click="handleAdd(row)"
              v-auth="'sys:menu:add'"
            >
              新增
            </el-button>
            <el-button 
              type="primary" 
              size="small" 
              @click="handleEdit(row)"
              v-auth="'sys:menu:edit'"
            >
              编辑
            </el-button>
            <el-button 
              type="danger" 
              size="small" 
              @click="handleDelete(row)"
              v-auth="'sys:menu:delete'"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
    >
      <el-form :model="formData" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="上级菜单">
          <el-input v-model="parentMenuName" disabled placeholder="顶级菜单" />
        </el-form-item>
        <el-form-item label="菜单名称" prop="permName">
          <el-input v-model="formData.permName" placeholder="请输入菜单名称" />
        </el-form-item>
        <el-form-item label="权限编码" prop="permCode">
          <el-input v-model="formData.permCode" placeholder="例如: sys:user:view" />
        </el-form-item>
        <el-form-item label="菜单类型" prop="type">
          <el-radio-group v-model="formData.type">
            <el-radio label="menu">菜单</el-radio>
            <el-radio label="button">按钮</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="图标" v-if="formData.type === 'menu'">
          <el-select v-model="formData.icon" placeholder="请选择图标" style="width: 100%">
            <el-option label="House" value="House">
              <el-icon><House /></el-icon> House
            </el-option>
            <el-option label="Menu" value="Menu">
              <el-icon><Menu /></el-icon> Menu
            </el-option>
            <el-option label="User" value="User">
              <el-icon><User /></el-icon> User
            </el-option>
            <el-option label="Setting" value="Setting">
              <el-icon><Setting /></el-icon> Setting
            </el-option>
            <el-option label="Document" value="Document">
              <el-icon><Document /></el-icon> Document
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="排序" prop="sortOrder">
          <el-input-number v-model="formData.sortOrder" :min="0" :max="999" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, House, Menu, User, Setting, Document } from '@element-plus/icons-vue'

const loading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('新增菜单')
const formRef = ref(null)
const parentMenuName = ref('')

// 表格数据
const tableData = ref([])

// 表单数据
const formData = reactive({
  permId: null,
  parentId: 0,
  permName: '',
  permCode: '',
  type: 'menu',
  icon: '',
  sortOrder: 1
})

// 表单验证规则
const formRules = {
  permName: [
    { required: true, message: '请输入菜单名称', trigger: 'blur' }
  ],
  permCode: [
    { required: true, message: '请输入权限编码', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择菜单类型', trigger: 'change' }
  ]
}

// 获取图标组件
const getIconComponent = (iconName) => {
  const iconMap = {
    'House': House,
    'Menu': Menu,
    'User': User,
    'Setting': Setting,
    'Document': Document
  }
  return iconMap[iconName] || Menu
}

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    // TODO: 调用后端接口
    // const res = await request.get('/admin/system/menus/tree')
    // tableData.value = res
    
    // 模拟数据
    setTimeout(() => {
      tableData.value = [
        {
          permId: 1,
          permName: '系统仪表盘',
          permCode: 'sys:dashboard:view',
          type: 'menu',
          icon: 'House',
          sortOrder: 1,
          parentId: 0,
          createTime: '2024-01-01 10:00:00',
          children: []
        },
        {
          permId: 2,
          permName: '系统管理',
          permCode: 'sys:system',
          type: 'menu',
          icon: 'Setting',
          sortOrder: 2,
          parentId: 0,
          createTime: '2024-01-01 10:00:00',
          children: [
            {
              permId: 3,
              permName: '用户管理',
              permCode: 'sys:user:view',
              type: 'menu',
              icon: 'User',
              sortOrder: 1,
              parentId: 2,
              createTime: '2024-01-01 10:00:00',
              children: [
                { permId: 4, permName: '新增', permCode: 'sys:user:add', type: 'button', sortOrder: 1, parentId: 3 },
                { permId: 5, permName: '编辑', permCode: 'sys:user:edit', type: 'button', sortOrder: 2, parentId: 3 },
                { permId: 6, permName: '删除', permCode: 'sys:user:delete', type: 'button', sortOrder: 3, parentId: 3 }
              ]
            },
            {
              permId: 7,
              permName: '角色管理',
              permCode: 'sys:role:view',
              type: 'menu',
              icon: 'User',
              sortOrder: 2,
              parentId: 2,
              createTime: '2024-01-01 10:00:00',
              children: []
            }
          ]
        }
      ]
      loading.value = false
    }, 500)
  } catch (error) {
    ElMessage.error('加载数据失败')
    loading.value = false
  }
}

// 新增
const handleAdd = (row) => {
  dialogTitle.value = '新增菜单'
  Object.assign(formData, {
    permId: null,
    parentId: row ? row.permId : 0,
    permName: '',
    permCode: '',
    type: 'menu',
    icon: '',
    sortOrder: 1
  })
  parentMenuName.value = row ? row.permName : '顶级菜单'
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  dialogTitle.value = '编辑菜单'
  Object.assign(formData, { ...row })
  parentMenuName.value = row.parentId === 0 ? '顶级菜单' : '父级菜单'
  dialogVisible.value = true
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该菜单吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      // TODO: 调用删除接口
      ElMessage.success('删除成功')
      loadData()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // TODO: 调用保存接口
        ElMessage.success('保存成功')
        dialogVisible.value = false
        loadData()
      } catch (error) {
        ElMessage.error('保存失败')
      }
    }
  })
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.menu-management {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
