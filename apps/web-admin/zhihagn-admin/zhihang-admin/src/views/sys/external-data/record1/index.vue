<template>
  <div class="employment-record1-container">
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
            v-model="searchForm.idcardNumber" 
            placeholder="请输入身份证号" 
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="劳动力状态">
          <el-select v-model="searchForm.labourForceFlag" placeholder="全部状态" clearable style="width: 140px">
            <el-option label="有劳动能力" value="1" />
            <el-option label="无劳动能力" value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="就业状态">
          <el-select v-model="searchForm.employedFlag" placeholder="全部状态" clearable style="width: 140px">
            <el-option label="已就业" value="1" />
            <el-option label="未就业" value="2" />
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
          <span>就业人员基础台账列表</span>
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
        <el-table-column prop="idcardNumber" label="身份证号" width="180" show-overflow-tooltip />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="labourForceFlag" label="劳动力状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.labourForceFlag === '1' ? 'success' : 'info'" size="small">
              {{ row.labourForceFlag === '1' ? '有劳动能力' : '无劳动能力' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="employedFlag" label="就业状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.employedFlag === '1' ? 'success' : 'warning'" size="small">
              {{ row.employedFlag === '1' ? '已就业' : '未就业' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quitLabourMarketReason" label="退出劳动力市场原因" min-width="180" show-overflow-tooltip />
        <el-table-column prop="unemployedReason" label="未就业原因" min-width="180" show-overflow-tooltip />
        <el-table-column prop="employmentCompanyName" label="就业单位" min-width="150" show-overflow-tooltip />
        <el-table-column prop="employmentAddress" label="就业地址" min-width="180" show-overflow-tooltip />
        <el-table-column prop="employmentWay" label="就业方式" width="120" show-overflow-tooltip />
        <el-table-column prop="flexibleEmploymentWay" label="灵活就业方式" width="140" show-overflow-tooltip />
        <el-table-column prop="educationDegree" label="学历" width="100" align="center" />
        <el-table-column prop="willingnessToTrainFlag" label="培训意愿" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.willingnessToTrainFlag === '1' ? 'primary' : 'info'" size="small">
              {{ row.willingnessToTrainFlag === '1' ? '有' : '无' }}
            </el-tag>
          </template>
        </el-table-column>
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
    <el-dialog v-model="detailDialogVisible" title="就业人员基础台账详情" width="800px">
      <el-descriptions :column="2" border v-if="currentRecord">
        <el-descriptions-item label="姓名">{{ currentRecord.name }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentRecord.idcardNumber }}</el-descriptions-item>
        <el-descriptions-item label="手机号">{{ currentRecord.phone }}</el-descriptions-item>
        <el-descriptions-item label="劳动力状态">
          <el-tag :type="currentRecord.labourForceFlag === 'Y' ? 'success' : 'info'" size="small">
            {{ currentRecord.labourForceFlag === 'Y' ? '有劳动能力' : '无劳动能力' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="就业状态">
          <el-tag :type="currentRecord.employedFlag === 'Y' ? 'success' : 'warning'" size="small">
            {{ currentRecord.employedFlag === 'Y' ? '已就业' : '未就业' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="退出劳动力市场原因">{{ currentRecord.quitLabourMarketReason || '-' }}</el-descriptions-item>
        <el-descriptions-item label="未就业原因">{{ currentRecord.unemployedReason || '-' }}</el-descriptions-item>
        <el-descriptions-item label="就业单位">{{ currentRecord.employmentCompanyName || '-' }}</el-descriptions-item>
        <el-descriptions-item label="就业地址">{{ currentRecord.employmentAddress || '-' }}</el-descriptions-item>
        <el-descriptions-item label="就业方式">{{ currentRecord.employmentWay || '-' }}</el-descriptions-item>
        <el-descriptions-item label="灵活就业方式">{{ currentRecord.flexibleEmploymentWay || '-' }}</el-descriptions-item>
        <el-descriptions-item label="学历">{{ currentRecord.educationDegree || '-' }}</el-descriptions-item>
        <el-descriptions-item label="培训意愿">
          <el-tag :type="currentRecord.willingnessToTrainFlag === 'Y' ? 'primary' : 'info'" size="small">
            {{ currentRecord.willingnessToTrainFlag === 'Y' ? '有' : '无' }}
          </el-tag>
        </el-descriptions-item>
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
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { getRecord1List, matchRecord1Users } from '@/api/externalData'

// 搜索表单
const searchForm = reactive({
  keyword: '',
  idcardNumber: '',
  labourForceFlag: '',
  employedFlag: ''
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
      idcardNumber: searchForm.idcardNumber || undefined,
      labourForceFlag: searchForm.labourForceFlag || undefined,
      employedFlag: searchForm.employedFlag || undefined
    }
    
    const res = await getRecord1List(params)
    
    if (res && res.records) {
      tableData.value = res.records || []
      pagination.total = res.total || 0
    } else {
      ElMessage.error('获取数据失败')
    }
  } catch (error) {
    console.error('获取就业人员基础台账列表失败:', error)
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
    idcardNumber: '',
    labourForceFlag: '',
    employedFlag: ''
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
    
    const res = await matchRecord1Users()
    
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
.employment-record1-container {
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
  .employment-record1-container {
    padding: 10px;
  }
  
  .el-form--inline .el-form-item {
    margin-bottom: 10px;
  }
}
</style>
