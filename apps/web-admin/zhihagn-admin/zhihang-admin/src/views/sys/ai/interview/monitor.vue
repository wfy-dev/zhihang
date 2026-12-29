<template>
  <div class="interview-monitor-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>面试效果/准确率监控</span>
        </div>
      </template>
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="6">
          <el-statistic title="今日面试场次" :value="stats.todaySessions" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="平均评分" :value="stats.avgScore" :precision="2" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="模型准确率" :value="stats.modelAccuracy" suffix="%" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="用户满意度" :value="stats.satisfaction" suffix="%" />
        </el-col>
      </el-row>
      <el-table :data="tableData" style="width: 100%" v-loading="loading">
        <el-table-column prop="sessionId" label="场次ID" width="100" />
        <el-table-column prop="candidateName" label="候选人" width="120" />
        <el-table-column prop="jobTitle" label="应聘岗位" width="150" />
        <el-table-column prop="aiScore" label="AI评分" width="100" />
        <el-table-column prop="humanScore" label="人工评分" width="100" />
        <el-table-column prop="deviation" label="偏差" width="100">
          <template #default="{ row }">
            <span :style="{ color: Math.abs(row.deviation) > 10 ? 'red' : 'green' }">
              {{ row.deviation > 0 ? '+' : '' }}{{ row.deviation }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="interviewTime" label="面试时间" width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row)">查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.pageNum"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="面试详情" width="800px">
      <el-descriptions :column="2" border v-if="currentDetail">
        <el-descriptions-item label="场次ID">{{ currentDetail.sessionId }}</el-descriptions-item>
        <el-descriptions-item label="候选人">{{ currentDetail.candidateName }}</el-descriptions-item>
        <el-descriptions-item label="应聘岗位">{{ currentDetail.jobTitle }}</el-descriptions-item>
        <el-descriptions-item label="面试时间">{{ currentDetail.interviewTime }}</el-descriptions-item>
        <el-descriptions-item label="AI评分">
          <el-tag type="primary">{{ currentDetail.aiScore }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="人工评分">
          <el-tag type="success">{{ currentDetail.humanScore || '未评分' }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="偏差值">
          <span :style="{ color: Math.abs(currentDetail.deviation) > 10 ? 'red' : 'green' }">
            {{ currentDetail.deviation > 0 ? '+' : '' }}{{ currentDetail.deviation }}
          </span>
        </el-descriptions-item>
        <el-descriptions-item label="模型准确率">{{ currentDetail.modelAccuracy }}%</el-descriptions-item>
        <el-descriptions-item label="面试时长">{{ currentDetail.duration }}分钟</el-descriptions-item>
        <el-descriptions-item label="面试官">{{ currentDetail.interviewer }}</el-descriptions-item>
        <el-descriptions-item label="面试结果" :span="2">
          <el-tag :type="currentDetail.result === '通过' ? 'success' : 'info'">
            {{ currentDetail.result }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="评价摘要" :span="2">
          {{ currentDetail.summary || '暂无' }}
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getInterviewMonitorStats, getInterviewMonitorList, getInterviewDetail } from '@/api/interview'

const loading = ref(false)
const stats = ref({
  todaySessions: 0,
  avgScore: 0,
  modelAccuracy: 0,
  satisfaction: 0
})

const tableData = ref([])
const pagination = reactive({
  pageNum: 1,
  pageSize: 10,
  total: 0
})

// 详情对话框
const detailDialogVisible = ref(false)
const currentDetail = ref(null)

// 加载统计数据
const loadStats = async () => {
  try {
    const res = await getInterviewMonitorStats()
    // request.js拦截器已经剥离了外层Result，直接返回data
    if (res) {
      stats.value = res
    }
  } catch (error) {
    console.error('加载统计数据失败:', error)
  }
}

// 加载列表数据
const loadList = async () => {
  loading.value = true
  try {
    const res = await getInterviewMonitorList({
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize
    })
    // request.js拦截器已经剥离了外层Result，直接返回data
    if (res && res.records) {
      tableData.value = res.records
      pagination.total = res.total || 0
    } else {
      ElMessage.warning('加载数据失败')
    }
  } catch (error) {
    console.error('加载列表失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 查看详情
const handleView = async (row) => {
  try {
    const res = await getInterviewDetail(row.sessionId)
    // request.js拦截器已经剥离了外层Result，直接返回data
    if (res) {
      currentDetail.value = res
      detailDialogVisible.value = true
    } else {
      ElMessage.warning('获取详情失败')
    }
  } catch (error) {
    console.error('获取详情失败:', error)
    ElMessage.error('获取详情失败')
  }
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  pagination.pageNum = 1
  loadList()
}

const handleCurrentChange = (val) => {
  pagination.pageNum = val
  loadList()
}

onMounted(() => {
  loadStats()
  loadList()
})
</script>

<style scoped>
.interview-monitor-container {
  padding: 20px;
}

.card-header {
  font-weight: 500;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
