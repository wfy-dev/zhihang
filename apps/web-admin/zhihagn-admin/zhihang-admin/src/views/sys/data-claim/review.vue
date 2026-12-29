<template>
  <div class="data-claim-review">
    <el-card class="box-card">
      <template #header>
        <div class="card-header">
          <span>数据认领审核</span>
          <el-radio-group v-model="activeTab" @change="handleTabChange">
            <el-radio-button value="pending">待审核</el-radio-button>
            <el-radio-button value="approved">已通过</el-radio-button>
            <el-radio-button value="rejected">已拒绝</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <!-- 待审核列表 -->
      <el-table
        v-if="activeTab === 'pending'"
        :data="pendingList"
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="id" label="申请ID" width="80" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="id_card" label="身份证号" width="200">
          <template #default="{ row }">
            {{ maskIdCard(row.id_card) }}
          </template>
        </el-table-column>
        <el-table-column prop="data_source" label="数据源" width="100">
          <template #default="{ row }">
            <el-tag :type="row.data_source === 'record1' ? 'primary' : 'success'">
              {{ row.data_source === 'record1' ? '数据源1' : '数据源2' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="申请时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleReview(row, 'approve')">
              通过
            </el-button>
            <el-button type="danger" size="small" @click="handleReview(row, 'reject')">
              拒绝
            </el-button>
            <el-button size="small" @click="handleViewDetail(row)">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 已通过列表 -->
      <el-table
        v-if="activeTab === 'approved'"
        :data="approvedList"
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="id" label="申请ID" width="80" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="id_card" label="身份证号" width="200">
          <template #default="{ row }">
            {{ maskIdCard(row.id_card) }}
          </template>
        </el-table-column>
        <el-table-column prop="data_source" label="数据源" width="100">
          <template #default="{ row }">
            <el-tag :type="row.data_source === 'record1' ? 'primary' : 'success'">
              {{ row.data_source === 'record1' ? '数据源1' : '数据源2' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reviewed_at" label="审核时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.reviewed_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="review_remark" label="审核备注" />
      </el-table>

      <!-- 已拒绝列表 -->
      <el-table
        v-if="activeTab === 'rejected'"
        :data="rejectedList"
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column prop="id" label="申请ID" width="80" />
        <el-table-column prop="name" label="姓名" width="120" />
        <el-table-column prop="id_card" label="身份证号" width="200">
          <template #default="{ row }">
            {{ maskIdCard(row.id_card) }}
          </template>
        </el-table-column>
        <el-table-column prop="data_source" label="数据源" width="100">
          <template #default="{ row }">
            <el-tag :type="row.data_source === 'record1' ? 'primary' : 'success'">
              {{ row.data_source === 'record1' ? '数据源1' : '数据源2' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="reviewed_at" label="审核时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.reviewed_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="review_remark" label="拒绝原因" />
      </el-table>
    </el-card>

    <!-- 审核对话框 -->
    <el-dialog
      v-model="reviewDialogVisible"
      :title="reviewAction === 'approve' ? '通过审核' : '拒绝审核'"
      width="500px"
    >
      <el-form :model="reviewForm" label-width="80px">
        <el-form-item label="申请人">
          {{ currentClaim?.name }}
        </el-form-item>
        <el-form-item label="身份证号">
          {{ maskIdCard(currentClaim?.id_card) }}
        </el-form-item>
        <el-form-item label="数据源">
          <el-tag :type="currentClaim?.data_source === 'record1' ? 'primary' : 'success'">
            {{ currentClaim?.data_source === 'record1' ? '数据源1' : '数据源2' }}
          </el-tag>
        </el-form-item>
        <el-form-item label="审核备注" required>
          <el-input
            v-model="reviewForm.remark"
            type="textarea"
            :rows="4"
            :placeholder="reviewAction === 'approve' ? '请输入审核备注（可选）' : '请输入拒绝原因'"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reviewDialogVisible = false">取消</el-button>
        <el-button
          :type="reviewAction === 'approve' ? 'primary' : 'danger'"
          @click="submitReview"
        >
          确认{{ reviewAction === 'approve' ? '通过' : '拒绝' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="认领申请详情"
      width="600px"
    >
      <el-descriptions :column="2" border v-if="currentClaim">
        <el-descriptions-item label="申请ID">{{ currentClaim.id }}</el-descriptions-item>
        <el-descriptions-item label="用户ID">{{ currentClaim.user_id }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ currentClaim.name }}</el-descriptions-item>
        <el-descriptions-item label="身份证号">{{ currentClaim.id_card }}</el-descriptions-item>
        <el-descriptions-item label="数据源">
          <el-tag :type="currentClaim.data_source === 'record1' ? 'primary' : 'success'">
            {{ currentClaim.data_source === 'record1' ? '数据源1' : '数据源2' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="外部记录ID">{{ currentClaim.external_record_id }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentClaim.status)">
            {{ getStatusText(currentClaim.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="申请时间">{{ formatDateTime(currentClaim.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="审核人" v-if="currentClaim.reviewed_by">
          {{ currentClaim.reviewed_by }}
        </el-descriptions-item>
        <el-descriptions-item label="审核时间" v-if="currentClaim.reviewed_at">
          {{ formatDateTime(currentClaim.reviewed_at) }}
        </el-descriptions-item>
        <el-descriptions-item label="审核备注" :span="2" v-if="currentClaim.review_remark">
          {{ currentClaim.review_remark }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPendingClaims, getApprovedClaims, getRejectedClaims, reviewClaim } from '@/api/dataClaim'
import type { DataClaimRecord } from '@/api/dataClaim'

// 当前激活的标签页
const activeTab = ref('pending')

// 加载状态
const loading = ref(false)

// 列表数据
const pendingList = ref<DataClaimRecord[]>([])
const approvedList = ref<DataClaimRecord[]>([])
const rejectedList = ref<DataClaimRecord[]>([])

// 审核对话框
const reviewDialogVisible = ref(false)
const reviewAction = ref<'approve' | 'reject'>('approve')
const reviewForm = ref({
  remark: ''
})
const currentClaim = ref<DataClaimRecord | null>(null)

// 详情对话框
const detailDialogVisible = ref(false)

// 获取列表数据
const fetchList = async () => {
  loading.value = true
  try {
    if (activeTab.value === 'pending') {
      const res = await getPendingClaims()
      pendingList.value = res.claims
    } else if (activeTab.value === 'approved') {
      const res = await getApprovedClaims()
      approvedList.value = res.claims
    } else if (activeTab.value === 'rejected') {
      const res = await getRejectedClaims()
      rejectedList.value = res.claims
    }
  } catch (error) {
    ElMessage.error('获取列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 标签页切换
const handleTabChange = () => {
  fetchList()
}

// 处理审核
const handleReview = (row: DataClaimRecord, action: 'approve' | 'reject') => {
  currentClaim.value = row
  reviewAction.value = action
  reviewForm.value.remark = ''
  reviewDialogVisible.value = true
}

// 提交审核
const submitReview = async () => {
  if (!currentClaim.value) return

  if (reviewAction.value === 'reject' && !reviewForm.value.remark.trim()) {
    ElMessage.warning('请输入拒绝原因')
    return
  }

  try {
    await reviewClaim(currentClaim.value.id, {
      approved: reviewAction.value === 'approve',
      remark: reviewForm.value.remark
    })
    ElMessage.success('审核完成')
    reviewDialogVisible.value = false
    fetchList()
  } catch (error: any) {
    ElMessage.error(error.message || '审核失败')
    console.error(error)
  }
}

// 查看详情
const handleViewDetail = (row: DataClaimRecord) => {
  currentClaim.value = row
  detailDialogVisible.value = true
}

// 身份证号脱敏
const maskIdCard = (idCard: string) => {
  if (!idCard) return ''
  if (idCard.length < 10) return idCard
  return idCard.substring(0, 6) + '********' + idCard.substring(idCard.length - 4)
}

// 格式化日期时间
const formatDateTime = (dateTime: string) => {
  if (!dateTime) return ''
  const date = new Date(dateTime)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 获取状态类型
const getStatusType = (status: string) => {
  const types: Record<string, string> = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger'
  }
  return types[status] || 'info'
}

// 获取状态文本
const getStatusText = (status: string) => {
  const texts: Record<string, string> = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝'
  }
  return texts[status] || status
}

// 初始化
onMounted(() => {
  fetchList()
})
</script>

<style scoped>
.data-claim-review {
  padding: 20px;
}

.box-card {
  min-height: calc(100vh - 140px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
