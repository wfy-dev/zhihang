<template>
  <div class="employment-record2-container">
    <!-- 搜索筛选区 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="姓名">
          <el-input 
            v-model="searchForm.keyword" 
            placeholder="请输入姓名或手机号" 
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="身份证号">
          <el-input 
            v-model="searchForm.idCard" 
            placeholder="请输入身份证号" 
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="登记失业">
          <el-select v-model="searchForm.djsyIs" placeholder="全部状态" clearable style="width: 140px">
            <el-option label="是" :value="1" />
            <el-option label="否" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="参保状态">
          <el-select v-model="searchForm.insureIs" placeholder="全部状态" clearable style="width: 140px">
            <el-option label="已参保" :value="1" />
            <el-option label="未参保" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 数据表格区 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>就业人员详细服务台账列表</span>
          <div class="header-actions">
            <el-button type="success" size="small" @click="handleMatchUsers">
              <el-icon><Refresh /></el-icon>
              匹配系统用户
            </el-button>
            <el-button type="primary" size="small" @click="handleExport">导出数据</el-button>
          </div>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%" v-loading="loading" border>
        <el-table-column prop="id" label="ID" width="80" align="center" />
        <el-table-column prop="name" label="姓名" width="120" show-overflow-tooltip />
        <el-table-column prop="idCard" label="身份证号" width="180" show-overflow-tooltip />
        <el-table-column prop="gender" label="性别" width="80" align="center">
          <template #default="{ row }">
            {{ row.gender === 1 ? '男' : (row.gender === 2 ? '女' : '-') }}
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="eduDegree" label="学历" width="120" align="center" />
        <el-table-column prop="eduSchool" label="毕业院校" min-width="150" show-overflow-tooltip />
        <el-table-column prop="eduSubject" label="专业" width="140" show-overflow-tooltip />
        <el-table-column prop="graduationDate" label="毕业时间" width="120" align="center" />
        <el-table-column prop="labourIs" label="劳动力状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.labourIs === 1 ? 'success' : 'info'" size="small">
              {{ row.labourIs === 1 ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="collegesIs" label="高校毕业生" width="140" align="center">
          <template #default="{ row }">
            <el-tag :type="row.collegesIs === 1 ? 'primary' : 'info'" size="small">
              {{ row.collegesIs === 1 ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="urbanHardObtEmptIs" label="城镇困难人员" width="140" align="center">
          <template #default="{ row }">
            <el-tag :type="row.urbanHardObtEmptIs === 1 ? 'warning' : 'info'" size="small">
              {{ row.urbanHardObtEmptIs === 1 ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="djsyIs" label="登记失业" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.djsyIs === 1 ? 'warning' : 'info'" size="small">
              {{ row.djsyIs === 1 ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="insureIs" label="参保状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.insureIs === 1 ? 'success' : 'info'" size="small">
              {{ row.insureIs === 1 ? '已参保' : '未参保' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="specialSkill" label="特殊技能" min-width="150" show-overflow-tooltip />
        <el-table-column prop="insitutionsAccepted" label="受理机构" min-width="150" show-overflow-tooltip />
        <el-table-column prop="obtEmptService" label="就业服务" min-width="150" show-overflow-tooltip />
        <el-table-column prop="desireEmptWay" label="期望就业方式" width="140" show-overflow-tooltip />
        <el-table-column prop="desireCategory" label="期望职业类别" width="140" show-overflow-tooltip />
        <el-table-column prop="desireJobType" label="期望职位类型" width="140" show-overflow-tooltip />
        <el-table-column prop="desireSalary" label="期望薪资" width="120" align="center" />
        <el-table-column prop="userId" label="关联用户ID" width="100" align="center">
          <template #default="{ row }">
            <el-tag v-if="row.userId" type="success" size="small">{{ row.userId }}</el-tag>
            <span v-else style="color: #909399">未匹配</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" link @click="handleView(row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="就业人员详细服务台账详情" width="900px">
      <el-descriptions :column="2" border v-if="currentRecord">
        <el-descriptions-item label="姓名">{{ currentRecord.name }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentRecord.idCard || '-' }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ currentRecord.gender === 1 ? '男' : (currentRecord.gender === 2 ? '女' : '-') }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ currentRecord.phone }}</el-descriptions-item>
        <el-descriptions-item label="学历">{{ currentRecord.eduDegree || '-' }}</el-descriptions-item>
        <el-descriptions-item label="毕业院校">{{ currentRecord.eduSchool || '-' }}</el-descriptions-item>
        <el-descriptions-item label="专业">{{ currentRecord.eduSubject || '-' }}</el-descriptions-item>
        <el-descriptions-item label="毕业时间">{{ currentRecord.graduationDate || '-' }}</el-descriptions-item>
        <el-descriptions-item label="劳动力状态">
          <el-tag :type="currentRecord.labourIs === 1 ? 'success' : 'info'" size="small">
            {{ currentRecord.labourIs === 1 ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="高校毕业生">
          <el-tag :type="currentRecord.collegesIs === 1 ? 'primary' : 'info'" size="small">
            {{ currentRecord.collegesIs === 1 ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="城镇困难人员">
          <el-tag :type="currentRecord.urbanHardObtEmptIs === 1 ? 'warning' : 'info'" size="small">
            {{ currentRecord.urbanHardObtEmptIs === 1 ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="登记失业">
          <el-tag :type="currentRecord.djsyIs === 1 ? 'warning' : 'info'" size="small">
            {{ currentRecord.djsyIs === 1 ? '是' : '否' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="参保状态">
          <el-tag :type="currentRecord.insureIs === 1 ? 'success' : 'info'" size="small">
            {{ currentRecord.insureIs === 1 ? '已参保' : '未参保' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="特殊技能">{{ currentRecord.specialSkill || '-' }}</el-descriptions-item>
        <el-descriptions-item label="安置机构">{{ currentRecord.insitutions || '-' }}</el-descriptions-item>
        <el-descriptions-item label="就业服务">{{ currentRecord.obtEmptService || '-' }}</el-descriptions-item>
        <el-descriptions-item label="期望就业方式">{{ currentRecord.desireEmptWay ? `编码${currentRecord.desireEmptWay}` : '-' }}</el-descriptions-item>
        <el-descriptions-item label="期望职业类别">{{ currentRecord.desireCategory ? `编码${currentRecord.desireCategory}` : '-' }}</el-descriptions-item>
        <el-descriptions-item label="期望职位类型">{{ currentRecord.desireJobType ? `编码${currentRecord.desireJobType}` : '-' }}</el-descriptions-item>
        <el-descriptions-item label="期望薪资">{{ currentRecord.desireSalary ? `编码${currentRecord.desireSalary}` : '-' }}</el-descriptions-item>
        <el-descriptions-item label="关联用户ID">{{ currentRecord.userId || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { getRecord2List, matchRecord2Users } from '@/api/externalData'

// 搜索表单
const searchForm = reactive({
  keyword: '',
  idCard: '',
  djsyIs: '',
  insureIs: ''
})

// 加载状态
const loading = ref(false)

// 分页
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 表格数据
const tableData = ref([])

// 详情对话框
const detailDialogVisible = ref(false)
const currentRecord = ref(null)

// 获取数据
const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      pageNum: pagination.page,
      pageSize: pagination.size,
      keyword: searchForm.keyword || undefined,
      idCard: searchForm.idCard || undefined,
      djsyIs: searchForm.djsyIs || undefined,
      insureIs: searchForm.insureIs || undefined
    }
    
    const res = await getRecord2List(params)
    
    if (res && res.records) {
      tableData.value = res.records || []
      pagination.total = res.total || 0
    } else {
      ElMessage.error('获取数据失败')
    }
  } catch (error) {
    console.error('获取就业人员详细服务台账列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

// 改变每页大小
const handleSizeChange = () => {
  pagination.page = 1
  fetchData()
}

// 重置
const handleReset = () => {
  Object.assign(searchForm, {
    keyword: '',
    idCard: '',
    djsyIs: '',
    insureIs: ''
  })
  handleSearch()
}

// 导出
const handleExport = () => {
  ElMessage.success('导出功能开发中...')
}

// 匹配系统用户
const handleMatchUsers = async () => {
  try {
    await ElMessageBox.confirm(
      '确认要执行用户匹配吗？系统将自动通过身份证号或手机号匹配对应的系统用户。',
      '匹配系统用户',
      {
        confirmButtonText: '开始匹配',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const res = await matchRecord2Users()
    
    if (res !== undefined && res !== null) {
      const matchedCount = res || 0
      ElMessage.success(`匹配完成，共匹配到 ${matchedCount} 个用户`)
      fetchData() // 刷新列表
    } else {
      ElMessage.error('匹配失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('用户匹配失败:', error)
      ElMessage.error('匹配失败')
    }
  }
}

// 查看详情
const handleView = (row) => {
  currentRecord.value = row
  detailDialogVisible.value = true
}

// 初始化
onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.employment-record2-container {
  padding: 20px;
  background-color: var(--zh-bg-body);
}

.search-card {
  margin-bottom: 20px;
}

.table-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .employment-record2-container {
    padding: 10px;
  }
  
  .el-form--inline .el-form-item {
    margin-bottom: 10px;
  }
}
</style>
