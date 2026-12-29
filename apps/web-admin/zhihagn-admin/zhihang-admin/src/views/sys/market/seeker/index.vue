<template>
  <div class="seeker-container">
    <div class="search-card">
      <el-form :inline="true" :model="queryForm" class="demo-form-inline">
        <el-form-item label="用户名">
          <el-input v-model="queryForm.username" placeholder="请输入用户名" clearable />
        </el-form-item>
        <el-form-item label="毕业院校">
          <el-input v-model="queryForm.school" placeholder="请输入学校名称" clearable />
        </el-form-item>
        <el-form-item label="最高学历">
          <el-select v-model="queryForm.education" placeholder="请选择" clearable style="width: 150px">
            <el-option label="学士" value="Bachelor" />
            <el-option label="硕士" value="Master" />
            <el-option label="博士" value="PhD" />
          </el-select>
        </el-form-item>
        <el-form-item label="账号状态">
          <el-select v-model="queryForm.status" placeholder="请选择" clearable style="width: 150px">
            <el-option label="正常" value="active" />
            <el-option label="已冻结" value="frozen" />
            <el-option label="永久封禁" value="banned" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" class="btn-theme" @click="handleSearch">查询</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="table-card">
      <el-table :data="tableData" v-loading="loading" style="width: 100%" border>
        <el-table-column prop="userId" label="UID" width="80" align="center" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="realName" label="真实姓名" width="120" />
        <el-table-column prop="school" label="毕业院校" />
        <el-table-column prop="education" label="学历" width="100" align="center">
          <template #default="scope">
            {{ formatEducation(scope.row.education) }}
          </template>
        </el-table-column>
        <el-table-column prop="major" label="专业" />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="scope">
            <el-tag :type="statusMap[scope.row.status].type">
              {{ statusMap[scope.row.status].label }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="注册时间" width="180" align="center" />

        <el-table-column label="操作" width="280" fixed="right" align="center">
          <template #default="scope">
            <el-button link type="primary" @click="openDetailDrawer(scope.row.userId)">查看画像</el-button>

            <el-button
              v-if="scope.row.status === 'active'"
              link
              type="danger"
              v-auth="'sys:company:audit'"
              @click="handleStatusChange(scope.row, 'frozen')"
            >
              冻结
            </el-button>
            <el-button
              v-if="scope.row.status === 'frozen'"
              link
              type="success"
              v-auth="'sys:company:audit'"
              @click="handleStatusChange(scope.row, 'active')"
            >
              解封
            </el-button>
            <el-button
              v-if="scope.row.status !== 'deleted'"
              link
              type="info"
              v-auth="'sys:company:audit'"
              @click="handleStatusChange(scope.row, 'deleted')"
            >
              注销
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-box">
        <el-pagination
          v-model:current-page="queryForm.pageNum"
          v-model:page-size="queryForm.pageSize"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSearch"
          @current-change="loadData"
        />
      </div>
    </div>

    <SeekerDetailDrawer ref="detailDrawerRef" @refresh="loadData" />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getSeekerPage, changeAccountStatus } from '../../../../api/seeker'
import SeekerDetailDrawer from './components/SeekerDetailDrawer.vue'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const detailDrawerRef = ref(null)

const queryForm = reactive({
  pageNum: 1,
  pageSize: 10,
  username: '',
  school: '',
  education: '',
  status: ''
})

const statusMap = {
  active: { label: '正常', type: 'success' },
  frozen: { label: '已冻结', type: 'warning' },
  banned: { label: '永久封禁', type: 'danger' },
  deleted: { label: '已注销', type: 'info' }
}

// 学历格式化
const educationMap = {
  'Bachelor': '学士',
  'Master': '硕士',
  'PhD': '博士'
}

const formatEducation = (education) => {
  return educationMap[education] || education || '-'
}

const loadData = async () => {
  loading.value = true
  try {
    // 权限要求：sys:dashboard:menu
    const res = await getSeekerPage(queryForm)
    tableData.value = res.records
    total.value = res.total
  } catch (error) {
    ElMessage.error('加载求职者列表失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  queryForm.pageNum = 1
  loadData()
}

const resetQuery = () => {
  queryForm.username = ''
  queryForm.school = ''
  queryForm.education = ''
  queryForm.status = ''
  handleSearch()
}

const openDetailDrawer = (userId) => {
  // 权限要求：sys:dashboard:menu
  detailDrawerRef.value.open(userId)
}

const handleStatusChange = (row, targetStatus) => {
  const actionTextMap = {
    frozen: '冻结',
    active: '解封',
    deleted: '注销'
  }
  const actionText = actionTextMap[targetStatus]

  let promptMessage = `确定要对求职者 [${row.username}] 执行${actionText}操作吗？`
  
  if (targetStatus === 'frozen') {
    promptMessage += '请输入冻结天数：'
  } else if (targetStatus === 'deleted') {
    promptMessage = `警告：注销操作将永久删除该求职者的账号数据，此操作不可恢复！确认要注销用户 [${row.username}] 吗？`
  }

  ElMessageBox.prompt(
    promptMessage,
    '风控安全审计提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      inputPattern: targetStatus === 'frozen' ? /^[1-9]\d*$/ : null,
      inputErrorMessage: '请输入有效的正整数天数',
      inputValue: targetStatus === 'frozen' ? '7' : '',
      type: targetStatus === 'deleted' ? 'warning' : undefined
    }
  ).then(async ({ value }) => {
    try {
      // 权限要求：sys:company:audit（高危操作）
      const actionMap = {
        frozen: 'freeze',
        active: 'unfreeze',
        deleted: 'delete'
      }
      
      await changeAccountStatus({
        userId: row.userId,
        action: actionMap[targetStatus],
        reason: targetStatus === 'frozen' ? `冻结${value}天` : (targetStatus === 'deleted' ? '用户注销' : '手动解封'),
        frozenExpire: targetStatus === 'frozen' ? new Date(Date.now() + parseInt(value) * 24 * 60 * 60 * 1000).toISOString() : undefined
      })
      ElMessage.success(`该求职者已成功${actionText}`)
      loadData()
    } catch (error) {
      ElMessage.error(`${actionText}操作失败`)
    }
  }).catch(() => {})
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.seeker-container {
  padding: 24px;
  background-color: var(--zh-bg-body); /* #F4F8FF */
  min-height: calc(100vh - 60px);
}
.search-card, .table-card {
  background-color: var(--zh-bg-container); /* #FFFFFF */
  padding: 20px;
  border-radius: 8px;
  border: 1px solid var(--zh-border-color);
  margin-bottom: 20px;
}
.btn-theme {
  background-color: var(--zh-color-primary) !important;
  border-color: var(--zh-color-primary) !important;
}
.pagination-box {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
