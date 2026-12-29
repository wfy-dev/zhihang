<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { createTodo, listTodos, updateTodoStatus, type TodoListResponse } from '../../services/recruitment'

const loading = ref(false)
const creating = ref(false)
const updatingId = ref<number | null>(null)
const pagination = reactive({
  page: 1,
  page_size: 12,
})
const filters = reactive({
  status: '',
})
const form = reactive({
  title: '',
  description: '',
  priority: 'medium',
  due_at: '',
})

const response = ref<TodoListResponse>({
  items: [],
  page: 1,
  page_size: 12,
  total: 0,
})

const statusOptions = [
  { label: '待处理', value: 'pending' },
  { label: '已完成', value: 'completed' },
  { label: '已取消', value: 'cancelled' },
]

const priorityOptions = [
  { label: '低', value: 'low' },
  { label: '中', value: 'medium' },
  { label: '高', value: 'high' },
  { label: '紧急', value: 'urgent' },
]

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

const getStatusLabel = (status: string): string =>
  statusOptions.find((item) => item.value === status)?.label || status

const getPriorityLabel = (priority: string | null): string => {
  if (!priority) {
    return '--'
  }
  return priorityOptions.find((item) => item.value === priority)?.label || priority
}

const getPriorityTagType = (priority: string | null): 'info' | 'success' | 'warning' | 'danger' => {
  if (priority === 'urgent') {
    return 'danger'
  }
  if (priority === 'high') {
    return 'warning'
  }
  if (priority === 'low') {
    return 'success'
  }
  return 'info'
}

const loadData = async (resetPage = false) => {
  if (resetPage) {
    pagination.page = 1
  }
  loading.value = true
  try {
    response.value = await listTodos({
      page: pagination.page,
      page_size: pagination.page_size,
      status: filters.status || undefined,
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '加载待办失败，请稍后重试。')
  } finally {
    loading.value = false
  }
}

const handleCreateTodo = async () => {
  const title = form.title.trim()
  if (!title) {
    ElMessage.warning('请填写待办标题。')
    return
  }
  creating.value = true
  try {
    await createTodo({
      title,
      description: form.description || undefined,
      priority: form.priority,
      due_at: form.due_at || undefined,
    })
    ElMessage.success('待办创建成功。')
    form.title = ''
    form.description = ''
    form.priority = 'medium'
    form.due_at = ''
    await loadData(true)
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '创建待办失败，请稍后重试。')
  } finally {
    creating.value = false
  }
}

const handleUpdateStatus = async (todoId: number, status: string) => {
  updatingId.value = todoId
  try {
    await updateTodoStatus(todoId, status)
    ElMessage.success('待办状态已更新。')
    await loadData()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '状态更新失败，请稍后重试。')
  } finally {
    updatingId.value = null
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
  <section class="todo-center-page">
    <el-card>
      <template #header>
        <span>创建待办</span>
      </template>
      <el-form label-position="top">
        <el-row :gutter="12">
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="标题">
              <el-input v-model="form.title" placeholder="如：处理某岗位候选人反馈" />
            </el-form-item>
          </el-col>
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="优先级">
              <el-select v-model="form.priority">
                <el-option
                  v-for="option in priorityOptions"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="截止时间">
              <el-date-picker
                v-model="form.due_at"
                type="datetime"
                placeholder="可选"
                format="YYYY-MM-DD HH:mm:ss"
                value-format="YYYY-MM-DDTHH:mm:ss"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="说明">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="可选，补充动作说明" />
        </el-form-item>
      </el-form>
      <div class="actions-row">
        <el-button type="primary" :loading="creating" @click="handleCreateTodo">新增待办</el-button>
      </div>
    </el-card>

    <el-card>
      <template #header>
        <div class="section-head">
          <span>我的待办</span>
          <el-space>
            <el-select v-model="filters.status" placeholder="全部状态" clearable style="width: 140px">
              <el-option
                v-for="option in statusOptions"
                :key="option.value"
                :label="option.label"
                :value="option.value"
              />
            </el-select>
            <el-button type="primary" @click="loadData(true)">筛选</el-button>
          </el-space>
        </div>
      </template>

      <el-table v-loading="loading" :data="response.items" border>
        <el-table-column prop="title" label="标题" min-width="220" />
        <el-table-column prop="description" label="说明" min-width="240" />
        <el-table-column label="优先级" width="120">
          <template #default="{ row }">
            <el-tag :type="getPriorityTagType(row.priority)" effect="light">
              {{ getPriorityLabel(row.priority) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="110">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : row.status === 'cancelled' ? 'danger' : 'warning'" effect="light">
              {{ getStatusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="截止时间" width="190">
          <template #default="{ row }">
            {{ formatTime(row.due_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="210" fixed="right">
          <template #default="{ row }">
            <el-space>
              <el-button
                size="small"
                type="success"
                :disabled="row.status !== 'pending'"
                :loading="updatingId === row.todo_id"
                @click="handleUpdateStatus(row.todo_id, 'completed')"
              >
                完成
              </el-button>
              <el-button
                size="small"
                type="danger"
                plain
                :disabled="row.status !== 'pending'"
                :loading="updatingId === row.todo_id"
                @click="handleUpdateStatus(row.todo_id, 'cancelled')"
              >
                取消
              </el-button>
            </el-space>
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
.todo-center-page {
  display: grid;
  gap: 14px;
}

.actions-row {
  display: flex;
  justify-content: flex-end;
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
