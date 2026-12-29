<template>
  <el-drawer
    v-model="visible"
    :title="`${companyData.companyName || '企业'} - 信用评级流`"
    size="600px"
    :close-on-click-modal="false"
  >
    <!-- 企业信用摘要简报 -->
    <div class="credit-summary">
      <el-card shadow="hover">
        <template #header>
          <span class="summary-title">企业信用摘要</span>
        </template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="当前信用分">
            <span :class="getCreditScoreClass(companyData.creditScore)">
              {{ companyData.creditScore }} 分
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="安全评级">
            <el-tag :type="getCreditLevelType(companyData.creditLevel)" size="large">
              {{ companyData.creditLevel }} 级
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="被投诉次数">
            <span class="stat-value">{{ companyData.complaintCount || 0 }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="违规下架岗位数">
            <span class="stat-value danger">{{ companyData.bannedJobCount || 0 }}</span>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
    </div>

    <!-- 风控历史流水时光轴 -->
    <div class="credit-timeline">
      <h3 class="timeline-title">风控历史流水</h3>
      
      <el-timeline v-loading="timelineLoading">
        <el-timeline-item
          v-for="(item, index) in timelineData"
          :key="index"
          :timestamp="formatTime(item.eventTime)"
          :type="getEventType(item.actionType)"
          :hollow="item.actionType !== 'manual_add'"
        >
          <el-card shadow="hover" class="timeline-card">
            <div class="card-header">
              <el-tag :type="getEventType(item.actionType)" size="small">
                {{ getActionText(item.actionType) }}
              </el-tag>
              <span class="score-change" :class="getScoreChangeClass(item.scoreChange)">
                {{ item.scoreChange > 0 ? '+' : '' }}{{ item.scoreChange }} 分
              </span>
            </div>
            <div class="card-content">
              <p><strong>变更原因：</strong>{{ item.reason }}</p>
              <p v-if="item.evidenceNo"><strong>证据单号：</strong>{{ item.evidenceNo }}</p>
              <p v-if="item.operator"><strong>操作人：</strong>{{ item.operator }}</p>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
      
      <el-empty v-if="!timelineLoading && timelineData.length === 0" description="暂无信用记录" />
    </div>
  </el-drawer>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { getCompanyCreditHistory } from '@/api/company'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  companyData: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})

// 时间轴数据
const timelineData = ref([])
const timelineLoading = ref(false)

// 监听抽屉打开，加载历史数据
watch(visible, async (newVal) => {
  if (newVal && props.companyData.companyId) {
    await loadCreditHistory()
  }
})

// 加载信用历史
const loadCreditHistory = async () => {
  timelineLoading.value = true
  try {
    const res = await getCompanyCreditHistory(props.companyData.companyId)
    
    if (res && Array.isArray(res)) {
      timelineData.value = res.map(item => ({
        eventTime: item.occurredAt,
        actionType: mapEventType(item.eventType),
        reason: item.description,
        evidenceNo: '',
        scoreChange: item.scoreChange,
        operator: item.operatorId ? `ID:${item.operatorId}` : '系统自动'
      }))
    } else {
      timelineData.value = []
    }
  } catch (error) {
    console.error('获取信用历史失败:', error)
    ElMessage.error('获取信用记录失败')
    timelineData.value = []
  } finally {
    timelineLoading.value = false
  }
}

// 映射事件类型
const mapEventType = (eventType) => {
  const map = {
    complaint_resolved: 'complaint_deduct',
    manual_adjust: 'manual_add',
    system_penalty: 'system_deduct'
  }
  return map[eventType] || eventType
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

// 事件类型
const getEventType = (actionType) => {
  const map = {
    complaint_deduct: 'danger',
    system_deduct: 'warning',
    manual_add: 'success'
  }
  return map[actionType] || 'info'
}

// 动作文本
const getActionText = (actionType) => {
  const map = {
    complaint_deduct: '客诉仲裁扣分',
    system_deduct: '系统风控扣分',
    manual_add: '人工修复加分'
  }
  return map[actionType] || actionType
}

// 分值变化样式
const getScoreChangeClass = (change) => {
  return change > 0 ? 'score-increase' : 'score-decrease'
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
</script>

<style scoped>
.credit-summary {
  margin-bottom: 20px;
}

.summary-title {
  font-weight: 500;
  font-size: 16px;
}

.stat-value {
  font-size: 18px;
  font-weight: bold;
  color: #303133;
}

.stat-value.danger {
  color: #f56c6c;
}

.credit-timeline {
  margin-top: 20px;
}

.timeline-title {
  font-size: 16px;
  font-weight: 500;
  color: #1D2129;
  margin-bottom: 15px;
}

.timeline-card {
  margin-bottom: 10px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.score-change {
  font-size: 18px;
  font-weight: bold;
}

.score-increase {
  color: #67c23a;
}

.score-decrease {
  color: #f56c6c;
}

.card-content p {
  margin: 8px 0;
  color: #606266;
  line-height: 1.6;
}

.card-content strong {
  color: #303133;
}

/* 信用分颜色 */
.credit-score-high {
  color: #67c23a;
  font-weight: bold;
  font-size: 20px;
}

.credit-score-medium {
  color: #303133;
  font-weight: 500;
  font-size: 20px;
}

.credit-score-low {
  color: #f56c6c;
  font-weight: bold;
  font-size: 22px;
}
</style>
