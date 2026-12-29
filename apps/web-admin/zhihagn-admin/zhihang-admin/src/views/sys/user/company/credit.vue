<template>
  <div class="company-credit-container">
    <!-- 多条件风控检索组件 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="企业名称">
          <el-input
            v-model="searchForm.companyName"
            placeholder="请输入企业名称（模糊搜索）"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="统一社会信用代码">
          <el-input
            v-model="searchForm.creditCode"
            placeholder="请输入统一社会信用代码"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="信用等级">
          <el-select v-model="searchForm.creditLevel" placeholder="请选择信用等级" clearable style="width: 160px">
            <el-option label="高质量 A 级 (>90)" value="A" />
            <el-option label="常规 B 级 (80-90)" value="B" />
            <el-option label="高风险 C 级 (<80)" value="C" />
          </el-select>
        </el-form-item>
        <el-form-item label="分值范围">
          <el-input-number
            v-model="searchForm.minScore"
            :min="0"
            :max="100"
            placeholder="最低分"
            controls-position="right"
            style="width: 100px"
          />
          <span style="margin: 0 5px">-</span>
          <el-input-number
            v-model="searchForm.maxScore"
            :min="0"
            :max="100"
            placeholder="最高分"
            controls-position="right"
            style="width: 100px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 核心数据表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>企业信用风控大盘</span>
        </div>
      </template>
      
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="companyId" label="企业ID" width="100" align="center" />
        <el-table-column prop="companyName" label="企业名称" min-width="180" />
        <el-table-column prop="city" label="所在城市" width="120" align="center" />
        <el-table-column prop="creditScore" label="当前信用分" width="120" align="center">
          <template #default="{ row }">
            <span :class="getCreditScoreClass(row.creditScore)">
              {{ row.creditScore }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="creditLevel" label="信用等级" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getCreditLevelType(row.creditLevel)" size="small">
              {{ row.creditLevel }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="complaintCount" label="被投诉次数" width="110" align="center" />
        <el-table-column prop="bannedJobCount" label="违规下架岗位数" width="130" align="center" />
        <el-table-column prop="updatedAt" label="最后得分更新时间" width="170" align="center">
          <template #default="{ row }">
            {{ formatTime(row.updatedAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right" align="center">
          <template #default="{ row }">
            <el-button 
              link 
              type="primary" 
              @click="handleViewCreditFlow(row)"
            >
              查看信用评级流
            </el-button>
            <el-button 
              v-auth="'sys:company:adjust_credit'"
              link 
              type="warning" 
              @click="handleAdjustCredit(row)"
            >
              手动调分
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchData"
          @current-change="fetchData"
        />
      </div>
    </el-card>

    <!-- 信用评级历史明细抽屉 -->
    <CompanyCreditDrawer
      v-model="drawerVisible"
      :company-data="currentCompany"
    />

    <!-- 手动调整分值对话框 -->
    <el-dialog
      v-model="adjustDialogVisible"
      title="手动调整企业信用分"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="adjustForm" :rules="adjustRules" ref="adjustFormRef" label-width="120px">
        <el-form-item label="企业名称">
          <el-input v-model="currentCompany.companyName" disabled />
        </el-form-item>
        <el-form-item label="当前信用分">
          <el-tag :type="getCreditLevelType(currentCompany.creditLevel)" size="large">
            {{ currentCompany.creditScore }} 分
          </el-tag>
        </el-form-item>
        <el-form-item label="调分类型" prop="adjustType">
          <el-radio-group v-model="adjustForm.adjustType">
            <el-radio value="add">增加分数</el-radio>
            <el-radio value="deduct">扣减分数</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="调整分值" prop="adjustScore">
          <el-input-number
            v-model="adjustForm.adjustScore"
            :min="1"
            :max="100"
            :step="1"
            controls-position="right"
            style="width: 100%"
          />
          <div class="form-tip">单次调整范围：1-100 分</div>
        </el-form-item>
        <el-form-item label="调整原因" prop="reason">
          <el-input
            v-model="adjustForm.reason"
            type="textarea"
            :rows="4"
            placeholder="必填：请详细填写调分缘由（如：企业提交真实办公场所证明，撤销误报，人工恢复10分）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="adjustDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmAdjust" :loading="adjustLoading">
          确认调整
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import CompanyCreditDrawer from './components/CompanyCreditDrawer.vue'
import { getCompanyCreditRanking, adjustCompanyCredit } from '@/api/company'

// 搜索表单
const searchForm = reactive({
  companyName: '',
  creditCode: '',
  creditLevel: '',
  minScore: undefined,
  maxScore: undefined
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

// 抽屉相关
const drawerVisible = ref(false)
const currentCompany = ref({})

// 调分弹窗相关
const adjustDialogVisible = ref(false)
const adjustForm = reactive({
  adjustType: 'add',
  adjustScore: 10,
  reason: ''
})
const adjustFormRef = ref(null)
const adjustLoading = ref(false)
const adjustRules = {
  adjustType: [
    { required: true, message: '请选择调分类型', trigger: 'change' }
  ],
  adjustScore: [
    { required: true, message: '请输入调整分值', trigger: 'blur' },
    { type: 'number', min: 1, max: 100, message: '调整分值必须在1-100之间', trigger: 'blur' }
  ],
  reason: [
    { required: true, message: '请填写调整原因', trigger: 'blur' },
    { min: 5, message: '调整原因至少5个字符', trigger: 'blur' }
  ]
}

// 获取数据
const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      pageNum: pagination.page,
      pageSize: pagination.size,
      companyName: searchForm.companyName || undefined,
      creditCode: searchForm.creditCode || undefined,
      minCreditScore: searchForm.minScore,
      maxCreditScore: searchForm.maxScore,
      sortBy: 'credit_score',
      sortOrder: 'asc' // 默认按信用分从低到高排序
    }
    
    const res = await getCompanyCreditRanking(params)
    
    // 注意：request.js 拦截器已经剥离了外层，res 就是 data
    if (res && res.records) {
      tableData.value = res.records.map(item => ({
        companyId: item.companyId,
        companyName: item.companyName,
        city: item.city,
        creditScore: item.creditScore,
        creditLevel: getCreditLevelByScore(item.creditScore),
        complaintCount: item.resolvedComplaintCount || 0,
        bannedJobCount: 0, // 后端未返回，暂时设为0
        updatedAt: item.createdAt
      }))
      pagination.total = res.total || 0
    } else {
      ElMessage.error('获取数据失败')
    }
  } catch (error) {
    console.error('获取企业信用列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 根据分数计算信用等级
const getCreditLevelByScore = (score) => {
  if (score >= 90) return 'A'
  if (score >= 80) return 'B'
  return 'C'
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

// 重置
const handleReset = () => {
  Object.assign(searchForm, {
    companyName: '',
    creditCode: '',
    creditLevel: '',
    minScore: undefined,
    maxScore: undefined
  })
  handleSearch()
}

// 信用分样式类
const getCreditScoreClass = (score) => {
  if (score >= 90) return 'credit-score-high'
  if (score >= 80) return 'credit-score-medium'
  return 'credit-score-low'
}

// 信用等级类型
const getCreditLevelType = (level) => {
  const map = {
    A: 'success',
    B: '',
    C: 'danger'
  }
  return map[level] || 'info'
}

// 时间格式化
const formatTime = (time) => {
  if (!time) return '-'
  const date = new Date(time)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hour = String(date.getHours()).padStart(2, '0')
  const minute = String(date.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hour}:${minute}`
}

// 查看信用评级流
const handleViewCreditFlow = (row) => {
  currentCompany.value = row
  drawerVisible.value = true
}

// 手动调分
const handleAdjustCredit = (row) => {
  currentCompany.value = row
  adjustForm.adjustType = 'add'
  adjustForm.adjustScore = 10
  adjustForm.reason = ''
  adjustDialogVisible.value = true
}

// 确认调整
const confirmAdjust = async () => {
  try {
    await adjustFormRef.value.validate()
    
    adjustLoading.value = true
    
    const params = {
      companyId: currentCompany.value.companyId,
      adjustScore: adjustForm.adjustType === 'add' ? adjustForm.adjustScore : -adjustForm.adjustScore,
      reason: adjustForm.reason
    }
    
    await adjustCompanyCredit(params)
    
    // 如果没有抛出异常，说明操作成功
    ElMessage.success(`已成功${adjustForm.adjustType === 'add' ? '增加' : '扣减'}${adjustForm.adjustScore}分`)
    adjustDialogVisible.value = false
    fetchData() // 刷新列表
  } catch (error) {
    if (error !== false) { // 表单验证失败会reject false
      console.error('调整信用分失败:', error)
      ElMessage.error('操作失败')
    }
  } finally {
    adjustLoading.value = false
  }
}

// 初始化
onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.company-credit-container {
  padding: 20px;
}

.search-card {
  margin-bottom: 20px;
}

.table-card {
  margin-bottom: 20px;
}

.card-header {
  font-weight: 500;
  font-size: 16px;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

/* 信用分颜色 */
.credit-score-high {
  color: #67c23a;
  font-weight: bold;
  font-size: 16px;
}

.credit-score-medium {
  color: #303133;
  font-weight: 500;
  font-size: 16px;
}

.credit-score-low {
  color: #f56c6c;
  font-weight: bold;
  font-size: 18px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}
</style>
