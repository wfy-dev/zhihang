<template>
  <div class="company-audit-container">
    <!-- 多条件筛选表单 -->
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
        <el-form-item label="行业分类">
          <el-select v-model="searchForm.industry" placeholder="请选择行业" clearable style="width: 160px">
            <el-option label="互联网/IT" value="internet" />
            <el-option label="金融" value="finance" />
            <el-option label="制造业" value="manufacturing" />
            <el-option label="教育" value="education" />
            <el-option label="医疗" value="medical" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="认证状态">
          <el-select v-model="searchForm.authStatus" placeholder="请选择状态" clearable style="width: 140px">
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已驳回" value="rejected" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :loading="searchLoading">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
          <el-button 
            v-permission="'sys:company:audit'"
            type="success" 
            @click="handleBatchAudit('approved')"
            :disabled="selectedIds.length === 0">
            批量通过({{ selectedIds.length }})
          </el-button>
          <el-button 
            v-permission="'sys:company:audit_action'"
            type="danger" 
            @click="handleBatchAudit('rejected')"
            :disabled="selectedIds.length === 0">
            批量驳回({{ selectedIds.length }})
          </el-button>
          <el-button 
            v-permission="'sys:company:audit'"
            type="info" 
            @click="handleExport">
            导出Excel
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 核心数据表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>企业认证审核列表</span>
        </div>
      </template>
      
      <el-table 
        :data="tableData" 
        v-loading="loading" 
        style="width: 100%"
        @selection-change="handleSelectionChange">
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="companyId" label="企业ID" width="100" align="center" />
        <el-table-column prop="companyName" label="企业名称" min-width="180" />
        <el-table-column prop="creditCode" label="统一社会信用代码" width="180" />
        <el-table-column prop="industry" label="所属行业" width="120" align="center">
          <template #default="{ row }">
            {{ getIndustryText(row.industry) }}
          </template>
        </el-table-column>
        <el-table-column prop="companyScale" label="企业规模" width="120" align="center" />
        <el-table-column prop="city" label="所在城市" width="120" align="center" />
        <el-table-column prop="createdAt" label="申请入驻时间" width="170" align="center">
          <template #default="{ row }">
            {{ formatTime(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column prop="authStatus" label="审核状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.authStatus)">{{ getStatusText(row.authStatus) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <!-- 权限拦截：sys:company:audit_action -->
            <template v-if="row.authStatus === 'pending'">
              <el-button 
                v-auth="'sys:company:audit_action'" 
                size="small" 
                type="primary"
                @click="handleAudit(row)"
              >
                资质初审
              </el-button>
            </template>
            <template v-else>
              <el-button 
                v-auth="'sys:company:audit_action'" 
                size="small" 
                type="info"
                @click="handleViewHistory(row)"
              >
                查看详情/审核历史
              </el-button>
              <!-- 高危操作：拉黑下线 -->
              <el-button 
                v-auth="'sys:company:blacklist'" 
                size="small" 
                type="danger"
                @click="handleBlacklist(row)"
              >
                拉黑下线
              </el-button>
            </template>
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

    <!-- 资质详情预览与初审弹窗 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="currentCompany.companyName || '企业资质详情'"
      width="900px"
      :close-on-click-modal="false"
    >
      <div class="detail-container" v-loading="detailLoading">
        <!-- 左侧：企业基本属性 -->
        <div class="detail-left">
          <h3>企业基本信息</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="企业ID">{{ currentCompany.companyId }}</el-descriptions-item>
            <el-descriptions-item label="企业名称">{{ currentCompany.name || currentCompany.companyName }}</el-descriptions-item>
            <el-descriptions-item label="统一社会信用代码">{{ currentCompany.creditCode }}</el-descriptions-item>
            <el-descriptions-item label="所属行业">{{ getIndustryText(currentCompany.industry) }}</el-descriptions-item>
            <el-descriptions-item label="企业规模">{{ currentCompany.size || currentCompany.companyScale }}</el-descriptions-item>
            <el-descriptions-item label="所在城市">{{ currentCompany.city }}</el-descriptions-item>
            <el-descriptions-item label="企业地址">{{ currentCompany.address || '-' }}</el-descriptions-item>
            <el-descriptions-item label="企业简介">
              <div class="company-intro">{{ currentCompany.description || '暂无简介' }}</div>
            </el-descriptions-item>
            <el-descriptions-item label="信用分数">
              <el-tag :type="getCreditScoreType(currentCompany.creditScore)">
                {{ currentCompany.creditScore || '-' }}
              </el-tag>
            </el-descriptions-item>
          </el-descriptions>

          <!-- HR关联信息 -->
          <h3 style="margin-top: 20px">关联HR账号信息</h3>
          <el-table 
            :data="currentCompany.hrList || []" 
            size="small"
            border
            max-height="300"
          >
            <el-table-column prop="hrId" label="HR ID" width="80" align="center" />
            <el-table-column prop="realName" label="真实姓名" width="100" />
            <el-table-column prop="phone" label="手机号" width="130" />
            <el-table-column prop="position" label="岗位" min-width="120" />
            <el-table-column prop="authStatus" label="认证状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag :type="getHrAuthStatusType(row.authStatus)" size="small">
                  {{ getHrAuthStatusText(row.authStatus) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="userStatus" label="账号状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag :type="getUserStatusType(row.userStatus)" size="small">
                  {{ getUserStatusText(row.userStatus) }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!currentCompany.hrList || currentCompany.hrList.length === 0" description="暂无关联HR账号" />

          <!-- 历史审核记录 -->
          <h3 style="margin-top: 20px">历史审核记录</h3>
          <el-timeline v-if="currentCompany.auditRecords && currentCompany.auditRecords.length > 0">
            <el-timeline-item
              v-for="(record, index) in currentCompany.auditRecords"
              :key="index"
              :timestamp="formatTime(record.createdAt)"
              :type="getAuditActionType(record.action)"
            >
              <el-card shadow="hover">
                <p><strong>审核动作：</strong>
                  <el-tag :type="getAuditActionType(record.action)" size="small">
                    {{ getAuditActionText(record.action) }}
                  </el-tag>
                </p>
                <p v-if="record.reason"><strong>{{ record.action === 'approved' ? '审核备注：' : '驳回原因：' }}</strong>{{ record.reason }}</p>
                <p><strong>审核人ID：</strong>{{ record.auditorId || '系统' }}</p>
              </el-card>
            </el-timeline-item>
          </el-timeline>
          <el-empty v-else description="暂无审核历史" />
        </div>

        <!-- 右侧：资质材料图片 -->
        <div class="detail-right">
          <h3>营业执照/资质材料</h3>
          <div v-if="currentCompany.logoUrl" class="image-preview">
            <el-image
              :src="currentCompany.logoUrl"
              :preview-src-list="[currentCompany.logoUrl]"
              fit="contain"
              class="license-image"
            />
          </div>
          <el-empty v-else description="暂无资质材料" />
        </div>
      </div>

      <!-- 底部操作按钮（仅待审核状态显示） -->
      <template #footer v-if="currentCompany.authStatus === 'pending'">
        <el-button @click="detailDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="handleRejectFromDialog">驳回</el-button>
        <el-button type="success" @click="handleApproveFromDialog">通过</el-button>
      </template>
    </el-dialog>

    <!-- 审核反馈弹窗：通过 -->
    <el-dialog
      v-model="approveDialogVisible"
      title="确认通过审核"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-alert
        title="确认该企业资质真实有效，并激活其下属HR账号吗？"
        type="warning"
        :closable="false"
        show-icon
      />
      <el-form :model="approveForm" style="margin-top: 20px">
        <el-form-item label="审核备注">
          <el-input
            v-model="approveForm.auditRemark"
            type="textarea"
            :rows="3"
            placeholder="选填：审核意见或备注信息"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="approveDialogVisible = false">取消</el-button>
        <el-button type="success" @click="confirmApprove">确认通过</el-button>
      </template>
    </el-dialog>

    <!-- 审核反馈弹窗：驳回 -->
    <el-dialog
      v-model="rejectDialogVisible"
      title="驳回审核申请"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="rejectForm" :rules="rejectRules" ref="rejectFormRef">
        <el-form-item label="驳回原因" prop="rejectReason">
          <el-input
            v-model="rejectForm.rejectReason"
            type="textarea"
            :rows="4"
            placeholder="必填：请详细填写驳回原因（如：营业执照模糊、信用代码不匹配等）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmReject">确认驳回</el-button>
      </template>
    </el-dialog>

    <!-- 审核历史弹窗 -->
    <el-dialog
      v-model="historyDialogVisible"
      title="审核历史记录"
      width="700px"
    >
      <el-timeline>
        <el-timeline-item
          v-for="(item, index) in auditHistory"
          :key="index"
          :timestamp="formatTime(item.auditTime)"
          :type="getAuditResultType(item.auditResult)"
        >
          <el-card>
            <p><strong>审核结果：</strong>
              <el-tag :type="getAuditResultType(item.auditResult)">
                {{ getAuditResultText(item.auditResult) }}
              </el-tag>
            </p>
            <p v-if="item.auditReason"><strong>{{ item.auditResult === 'approved' ? '审核备注：' : '驳回原因：' }}</strong>{{ item.auditReason }}</p>
            <p><strong>审核人：</strong>{{ item.auditor || '系统' }}</p>
          </el-card>
        </el-timeline-item>
      </el-timeline>
      <el-empty v-if="auditHistory.length === 0" description="暂无审核历史" />
    </el-dialog>

    <!-- 拉黑确认弹窗 -->
    <el-dialog
      v-model="blacklistDialogVisible"
      title="⚠️ 高危操作：企业拉黑下线"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-alert
        title="此操作将执行以下联动处理："
        type="error"
        :closable="false"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #default>
          <ul style="margin: 10px 0; padding-left: 20px">
            <li>该企业状态强制变更为【已驳回】</li>
            <li>下属所有HR账号将被批量封禁</li>
            <li>该企业发布的所有岗位将被强制下架（status='closed'）</li>
          </ul>
        </template>
      </el-alert>
      
      <el-form :model="blacklistForm" :rules="blacklistRules" ref="blacklistFormRef">
        <el-form-item label="拉黑/下架原因" prop="reason">
          <el-input
            v-model="blacklistForm.reason"
            type="textarea"
            :rows="4"
            placeholder="必填：请详细填写拉黑原因（如：发布传销岗位、虚假招聘等违规行为）"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="blacklistDialogVisible = false">取消</el-button>
        <el-button type="danger" @click="confirmBlacklist" :loading="blacklistLoading">
          确认拉黑下线
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getCompanyList,
  getCompanyDetail,
  auditCompany,
  getCompanyAuditHistory,
  blacklistCompany
} from '@/api/company'

// 搜索表单
const searchForm = reactive({
  companyName: '',        // 企业名称（模糊搜索）
  creditCode: '',         // 统一社会信用代码（精确搜索）
  industry: '',           // 行业分类
  authStatus: 'pending'   // 认证状态（默认pending）
})

// 加载状态
const loading = ref(false)
const searchLoading = ref(false)
const detailLoading = ref(false)

// 分页
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 表格数据
const tableData = ref([])

// 资质详情弹窗
const detailDialogVisible = ref(false)
const currentCompany = ref({})

// 审核通过弹窗
const approveDialogVisible = ref(false)
const approveForm = reactive({
  auditRemark: ''
})

// 审核驳回弹窗
const rejectDialogVisible = ref(false)
const rejectForm = reactive({
  rejectReason: ''
})
const rejectFormRef = ref(null)
const rejectRules = {
  rejectReason: [
    { required: true, message: '请填写驳回原因', trigger: 'blur' },
    { min: 5, message: '驳回原因至少5个字符', trigger: 'blur' }
  ]
}

// 审核历史弹窗
const historyDialogVisible = ref(false)
const auditHistory = ref([])

// 拉黑确认弹窗
const blacklistDialogVisible = ref(false)
const blacklistForm = reactive({
  reason: ''
})
const blacklistFormRef = ref(null)
const blacklistRules = {
  reason: [
    { required: true, message: '请填写拉黑/下架原因', trigger: 'blur' },
    { min: 5, message: '原因至少5个字符', trigger: 'blur' }
  ]
}
const blacklistLoading = ref(false)

// 获取数据
const fetchData = async () => {
  loading.value = true
  try {
    const params = {
      pageNum: pagination.page,
      pageSize: pagination.size,
      companyName: searchForm.companyName || undefined,
      creditCode: searchForm.creditCode || undefined,
      industry: searchForm.industry || undefined,
      authStatus: searchForm.authStatus || undefined
    }

    const res = await getCompanyList(params)
    
    // 注意：request.js 拦截器已经剥离了外层，res 就是 data
    if (res && res.records) {
      tableData.value = res.records.map(item => ({
        companyId: item.companyId,
        companyName: item.name,
        creditCode: item.creditCode,
        logoUrl: item.logoUrl,
        industry: item.industry,
        companyScale: item.size,
        city: item.city,
        address: item.address,
        description: item.description,
        authStatus: item.authStatus,
        creditScore: item.creditScore,
        createdAt: item.createdAt,
        _raw: item
      }))
      pagination.total = res.total || 0
    } else {
      ElMessage.error('获取数据失败')
    }
  } catch (error) {
    console.error('获取企业列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  searchLoading.value = true
  fetchData().finally(() => {
    searchLoading.value = false
  })
}

// 重置
const handleReset = () => {
  Object.assign(searchForm, {
    companyName: '',
    creditCode: '',
    industry: '',
    authStatus: 'pending'
  })
  handleSearch()
}

// 选择变化
const selectedIds = ref([])
const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.companyId)
}

// 批量审核
const handleBatchAudit = async (result) => {
  if (selectedIds.value.length === 0) {
    ElMessage.warning('请先选择要审核的企业')
    return
  }
  
  const actionText = result === 'approved' ? '通过' : '驳回'
  
  try {
    await ElMessageBox.confirm(
      `确定要${actionText}选中的 ${selectedIds.value.length} 家企业吗？`,
      '批量审核确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    // 调用后端批量审核API
    const { batchAuditCompany } = await import('@/api/company')
    await batchAuditCompany({ 
      companyIds: selectedIds.value, 
      auditResult: result,
      rejectReason: result === 'rejected' ? '批量审核驳回' : undefined
    })
    
    ElMessage.success(`批量${actionText}成功`)
    selectedIds.value = []
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error(`批量${actionText}失败:`, error)
      ElMessage.error(`批量${actionText}失败`)
    }
  }
}

// 导出Excel
const handleExport = () => {
  const params = new URLSearchParams()
  if (searchForm.companyName) params.append('companyName', searchForm.companyName)
  if (searchForm.authStatus) params.append('authStatus', searchForm.authStatus)
  
  window.open(`/api/admin/company/export?${params.toString()}`, '_blank')
  ElMessage.success('正在导出，请稍候...')
}

// 行业文本映射
const getIndustryText = (industry) => {
  const map = {
    internet: '互联网/IT',
    finance: '金融',
    manufacturing: '制造业',
    education: '教育',
    medical: '医疗',
    other: '其他'
  }
  return map[industry] || industry || '-'
}

// 状态类型
const getStatusType = (status) => {
  const map = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return map[status] || 'info'
}

// 状态文本
const getStatusText = (status) => {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已驳回'
  }
  return map[status] || status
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

// 信用分数类型
const getCreditScoreType = (score) => {
  if (!score) return 'info'
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}

// HR认证状态类型
const getHrAuthStatusType = (status) => {
  const map = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return map[status] || 'info'
}

// HR认证状态文本
const getHrAuthStatusText = (status) => {
  const map = {
    pending: '待认证',
    approved: '已认证',
    rejected: '已驳回'
  }
  return map[status] || status
}

// 用户账号状态类型
const getUserStatusType = (status) => {
  const map = {
    active: 'success',
    frozen: 'danger',
    pending: 'warning'
  }
  return map[status] || 'info'
}

// 用户账号状态文本
const getUserStatusText = (status) => {
  const map = {
    active: '正常',
    frozen: '冻结',
    pending: '待激活'
  }
  return map[status] || status
}

// 审核动作类型
const getAuditActionType = (action) => {
  const map = {
    approved: 'success',
    rejected: 'danger'
  }
  return map[action] || 'info'
}

// 审核动作文本
const getAuditActionText = (action) => {
  const map = {
    approved: '通过',
    rejected: '驳回'
  }
  return map[action] || action
}

// 资质初审（查看详情）
const handleAudit = async (row) => {
  detailLoading.value = true
  detailDialogVisible.value = true
  
  try {
    const companyId = row.companyId
    const res = await getCompanyDetail(companyId)
    
    if (res) {
      currentCompany.value = res
      // 新接口已包含 hrList 和 auditRecords，无需额外请求
    } else {
      ElMessage.error('获取企业详情失败')
      detailDialogVisible.value = false
    }
  } catch (error) {
    console.error('获取企业详情失败:', error)
    ElMessage.error('获取企业详情失败')
    detailDialogVisible.value = false
  } finally {
    detailLoading.value = false
  }
}

// 查看详情/审核历史
const handleViewHistory = async (row) => {
  detailLoading.value = true
  detailDialogVisible.value = true
  
  try {
    const companyId = row.companyId
    const res = await getCompanyDetail(companyId)
    
    if (res) {
      currentCompany.value = res
      // 新接口已包含 hrList 和 auditRecords，直接显示即可
      // 如果需要单独弹出审核历史对话框，可以保留以下逻辑
      if (res.auditRecords && res.auditRecords.length > 0) {
        auditHistory.value = res.auditRecords.map(record => ({
          auditTime: record.createdAt,
          auditResult: record.action,
          auditReason: record.reason,
          auditor: record.auditorId ? `ID:${record.auditorId}` : '系统'
        }))
        historyDialogVisible.value = true
      }
    } else {
      ElMessage.error('获取企业详情失败')
      detailDialogVisible.value = false
    }
  } catch (error) {
    console.error('获取企业详情失败:', error)
    ElMessage.error('获取企业详情失败')
    detailDialogVisible.value = false
  } finally {
    detailLoading.value = false
  }
}

// 弹窗中通过
const handleApproveFromDialog = () => {
  approveForm.auditRemark = ''
  approveDialogVisible.value = true
}

// 弹窗中驳回
const handleRejectFromDialog = () => {
  rejectForm.rejectReason = ''
  rejectDialogVisible.value = true
}

// 确认通过
const confirmApprove = async () => {
  try {
    const params = {
      companyId: currentCompany.value.companyId,
      action: 'approved',
      reason: approveForm.auditRemark || undefined
    }
    
    await auditCompany(params)
    
    // 只要没有抛出异常，就说明操作成功
    ElMessage.success('审核通过，已激活该企业HR账号')
    approveDialogVisible.value = false
    detailDialogVisible.value = false
    fetchData() // 刷新列表
  } catch (error) {
    console.error('审核通过失败:', error)
    ElMessage.error('操作失败')
  }
}

// 确认驳回
const confirmReject = async () => {
  try {
    // 验证表单
    await rejectFormRef.value.validate()
    
    const params = {
      companyId: currentCompany.value.companyId,
      action: 'rejected',
      reason: rejectForm.rejectReason
    }
    
    await auditCompany(params)
    
    // 只要没有抛出异常，就说明操作成功
    ElMessage.success('已驳回该企业审核申请')
    rejectDialogVisible.value = false
    detailDialogVisible.value = false
    fetchData() // 刷新列表
  } catch (error) {
    if (error !== false) { // 表单验证失败会reject false
      console.error('审核驳回失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 审核结果类型
const getAuditResultType = (result) => {
  const map = {
    approved: 'success',
    rejected: 'danger'
  }
  return map[result] || 'info'
}

// 审核结果文本
const getAuditResultText = (result) => {
  const map = {
    approved: '通过',
    rejected: '驳回'
  }
  return map[result] || result
}

// 拉黑企业（高危操作）
const handleBlacklist = (row) => {
  currentCompany.value = row
  blacklistForm.reason = ''
  blacklistDialogVisible.value = true
}

// 确认拉黑
const confirmBlacklist = async () => {
  try {
    // 验证表单
    await blacklistFormRef.value.validate()
    
    blacklistLoading.value = true
    await blacklistCompany(currentCompany.value.companyId, blacklistForm.reason)
    
    // 只要没有抛出异常，就说明操作成功
    ElMessage.success('已将该企业拉黑下线，下属HR账号已封禁，所有岗位已下架')
    blacklistDialogVisible.value = false
    fetchData() // 刷新列表
  } catch (error) {
    if (error !== false) { // 表单验证失败会reject false
      console.error('拉黑企业失败:', error)
      ElMessage.error('操作失败')
    }
  } finally {
    blacklistLoading.value = false
  }
}

// 初始化
onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.company-audit-container {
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

.detail-container {
  display: flex;
  gap: 30px;
}

.detail-left {
  flex: 1;
}

.detail-right {
  flex: 1;
}

.detail-left h3,
.detail-right h3 {
  margin-top: 0;
  margin-bottom: 15px;
  font-size: 16px;
  font-weight: 500;
  color: #1D2129;
}

.company-intro {
  white-space: pre-wrap;
  line-height: 1.6;
  color: #4E5969;
}

.image-preview {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.license-image {
  width: 100%;
  height: 200px;
  border-radius: 4px;
  border: 1px solid #E5E6EB;
  cursor: pointer;
  transition: all 0.3s;
}

.license-image:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>
