<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  listNotifications,
  markAllNotificationsRead,
  markNotificationRead,
  type NotificationListResponse,
} from '../../services/recruitment'

const loading = ref(false)
const markingAll = ref(false)
const markingId = ref<number | null>(null)
const pagination = reactive({
  page: 1,
  page_size: 12,
})
const filters = reactive({
  is_read: '' as '' | 'true' | 'false',
})
const response = ref<NotificationListResponse>({
  items: [],
  page: 1,
  page_size: 12,
  total: 0,
})

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

const loadData = async (resetPage = false) => {
  if (resetPage) {
    pagination.page = 1
  }
  loading.value = true
  try {
    response.value = await listNotifications({
      page: pagination.page,
      page_size: pagination.page_size,
      is_read: filters.is_read === '' ? undefined : filters.is_read === 'true',
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载通知失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

const handleMarkRead = async (notificationId: number) => {
  markingId.value = notificationId
  try {
    await markNotificationRead(notificationId)
    ElMessage.success('已标记为已读。')
    await loadData()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '操作失败，请稍后重试。')
  } finally {
    markingId.value = null
  }
}

const handleMarkAllRead = async () => {
  markingAll.value = true
  try {
    await markAllNotificationsRead()
    ElMessage.success('已全部标记已读。')
    await loadData()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '操作失败，请稍后重试。')
  } finally {
    markingAll.value = false
  }
}

const handlePageChange = (page: number) => {
  pagination.page = page
  void loadData()
}

onMounted(() => {
  void loadData(true)
})
</script>

<template>
  <section class="notifications-page">
    <el-card>
      <template #header>
        <div class="section-head">
          <span>通知中心</span>
          <el-space>
            <el-select v-model="filters.is_read" placeholder="全部状态" clearable style="width: 140px">
              <el-option label="未读" value="false" />
              <el-option label="已读" value="true" />
            </el-select>
            <el-button type="primary" @click="loadData(true)">筛选</el-button>
            <el-button :loading="markingAll" @click="handleMarkAllRead">全部已读</el-button>
          </el-space>
        </div>
      </template>

      <el-table v-loading="loading" :data="response.items" border>
        <el-table-column prop="title" label="标题" min-width="200" />
        <el-table-column prop="content" label="内容" min-width="320" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_read ? 'info' : 'warning'" effect="light">
              {{ row.is_read ? '已读' : '未读' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="时间" width="190">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              :disabled="row.is_read"
              :loading="markingId === row.notification_id"
              @click="handleMarkRead(row.notification_id)"
            >
              标记已读
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          background
          layout="total, prev, pager, next"
          :total="response.total"
          :current-page="pagination.page"
          :page-size="pagination.page_size"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </section>
</template>

<style scoped>
.notifications-page {
  display: grid;
  gap: 14px;
}

.section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.pagination-wrap {
  margin-top: 14px;
  display: flex;
  justify-content: flex-end;
}
</style>
