<template>
  <div class="app-container">
    <el-card class="box-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span>异常操作预警列表</span>
          <el-button type="primary" @click="fetchData" :loading="loading">
            <el-icon><RefreshRight /></el-icon> 刷新
          </el-button>
        </div>
      </template>

      <el-table :data="tableData" border style="width: 100%" v-loading="loading">
        <el-table-column prop="alertId" label="预警ID" width="80" align="center" />
        <el-table-column prop="level" label="级别" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.level)">{{ getLevelText(row.level) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="150" align="center" />
        <el-table-column prop="message" label="预警内容" min-width="250" />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'resolved' ? 'success' : 'danger'">
              {{ row.status === 'resolved' ? '已处理' : '未处理' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="handlerId" label="处理人ID" width="100" align="center">
          <template #default="{ row }">
            {{ row.handlerId || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180" align="center">
          <template #default="{ row }">
            {{ formatDate(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column prop="resolvedAt" label="解决时间" width="180" align="center">
          <template #default="{ row }">
            {{ formatDate(row.resolvedAt) || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" align="center" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              link
              size="small"
              v-auth="'sys:seeker:monitor_list'"
              @click="handleView(row)"
            >查看详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" title="预警详情" width="500px">
      <el-descriptions :column="1" border v-if="currentAlert">
        <el-descriptions-item label="预警ID">{{ currentAlert.alertId }}</el-descriptions-item>
        <el-descriptions-item label="级别">
          <el-tag :type="getLevelType(currentAlert.level)">{{ getLevelText(currentAlert.level) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="来源">{{ currentAlert.source }}</el-descriptions-item>
        <el-descriptions-item label="状态">{{ currentAlert.status === 'resolved' ? '已处理' : '未处理' }}</el-descriptions-item>
        <el-descriptions-item label="预警内容">{{ currentAlert.message }}</el-descriptions-item>
        <el-descriptions-item label="处理人ID">{{ currentAlert.handlerId || '-' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(currentAlert.createdAt) }}</el-descriptions-item>
        <el-descriptions-item label="解决时间">{{ formatDate(currentAlert.resolvedAt) || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { RefreshRight } from '@element-plus/icons-vue'
import { getSeekerPage } from '@/api/seeker'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const currentAlert = ref(null)

const fetchData = async () => {
  loading.value = true
  try {
    // 使用getSeekerPage API获取数据
    const res = await getSeekerPage({
      pageNum: 1,
      pageSize: 100
    })
    tableData.value = res.data?.records || []
  } catch (error) {
    console.error('获取数据失败:', error)
    ElMessage.error('获取预警列表失败')
  } finally {
    loading.value = false
  }
}

const getLevelType = (level) => {
  if (!level) return 'info'
  const lower = level.toLowerCase()
  if (lower.includes('high') || lower.includes('danger') || lower.includes('高')) return 'danger'
  if (lower.includes('warn') || lower.includes('medium') || lower.includes('中')) return 'warning'
  return 'info'
}

const getLevelText = (level) => {
  if (!level) return '未知'
  const lower = level.toLowerCase()
  if (lower === 'high' || lower === 'danger') return '高风险'
  if (lower === 'medium' || lower === 'warn') return '中风险'
  if (lower === 'low' || lower === 'info') return '低风险'
  return level
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  if (isNaN(date.getTime())) return dateStr
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
}

const handleView = (row) => {
  currentAlert.value = row
  dialogVisible.value = true
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.app-container {
  padding: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>