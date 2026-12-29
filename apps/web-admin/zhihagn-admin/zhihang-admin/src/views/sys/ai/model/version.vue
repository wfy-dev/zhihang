<template>
  <div class="model-version-container">
    <!-- 模型版本列表 -->
    <el-card class="mb-20">
      <template #header>
        <div class="card-header">
          <span>AI 模型版本管理</span>
          <div class="header-actions">
            <el-button type="primary" @click="showTrainDialog = true">
              <el-icon><Cpu /></el-icon>
              手动触发训练
            </el-button>
            <el-button @click="showHistoryDialog">
              <el-icon><List /></el-icon>
              训练历史
            </el-button>
            <el-button @click="showScheduleDialog">
              <el-icon><Clock /></el-icon>
              调度配置
            </el-button>
          </div>
        </div>
      </template>

      <!-- 搜索栏 -->
      <el-form :inline="true" :model="searchForm" class="search-form">
        <el-form-item label="模型名称">
          <el-select v-model="searchForm.modelName" placeholder="全部模型" clearable>
            <el-option label="面试评估模型" value="面试评估模型" />
            <el-option label="简历解析模型" value="简历解析模型" />
            <el-option label="岗位推荐模型" value="岗位推荐模型" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadModelVersions">搜索</el-button>
          <el-button @click="handleResetSearch">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" style="width: 100%" v-loading="loading">
        <el-table-column prop="modelId" label="模型ID" width="100" />
        <el-table-column prop="version" label="版本号" width="120" />
        <el-table-column prop="modelName" label="模型名称" width="180" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="grayRatio" label="灰度比例" width="100">
          <template #default="{ row }">
            {{ row.grayRatio }}%
          </template>
        </el-table-column>
        <el-table-column prop="metrics" label="准确率" width="100">
          <template #default="{ row }">
            {{ row.metrics?.accuracy || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180" />
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="handleTrainModel(row)">
              训练
            </el-button>
            <el-button size="small" @click="handleDeploy(row)">灰度发布</el-button>
            <el-button size="small" type="danger" @click="handleRollback(row)">回滚</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.pageNum"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="loadModelVersions"
        @current-change="loadModelVersions"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 手动触发训练对话框 -->
    <el-dialog v-model="showTrainDialog" title="手动触发模型训练" width="600px">
      <el-form :model="trainForm" label-width="120px">
        <el-form-item label="模型名称" required>
          <el-select v-model="trainForm.modelName" placeholder="请选择模型">
            <el-option label="面试评估模型" value="面试评估模型" />
            <el-option label="简历解析模型" value="简历解析模型" />
            <el-option label="岗位推荐模型" value="岗位推荐模型" />
          </el-select>
        </el-form-item>
        <el-form-item label="训练参数">
          <el-input
            v-model="trainForm.trainingParams"
            type="textarea"
            :rows="5"
            placeholder='JSON格式，例如：{"epochs": 10, "batchSize": 32, "learningRate": 0.001}'
          />
        </el-form-item>
        <el-form-item label="操作说明">
          <el-input
            v-model="trainForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入操作说明（可选）"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showTrainDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitTrain" :loading="training">
          开始训练
        </el-button>
      </template>
    </el-dialog>

    <!-- 训练历史对话框 -->
    <el-dialog v-model="showHistoryDlg" title="训练任务历史" width="900px">
      <el-form :inline="true" :model="historySearchForm" class="search-form">
        <el-form-item label="模型名称">
          <el-select v-model="historySearchForm.modelName" placeholder="全部模型" clearable>
            <el-option label="面试评估模型" value="面试评估模型" />
            <el-option label="简历解析模型" value="简历解析模型" />
            <el-option label="岗位推荐模型" value="岗位推荐模型" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="historySearchForm.status" placeholder="全部状态" clearable>
            <el-option label="等待中" value="pending" />
            <el-option label="训练中" value="running" />
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadTrainingHistory">搜索</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="historyData" style="width: 100%" v-loading="historyLoading">
        <el-table-column prop="taskId" label="任务ID" width="80" />
        <el-table-column prop="modelName" label="模型名称" width="150" />
        <el-table-column prop="triggerTypeDesc" label="触发方式" width="100" />
        <el-table-column prop="statusDesc" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getTaskStatusType(row.status)">{{ row.statusDesc }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="progress" label="进度" width="120">
          <template #default="{ row }">
            <el-progress :percentage="row.progress" :status="getProgressStatus(row)" />
          </template>
        </el-table-column>
        <el-table-column prop="durationDesc" label="耗时" width="100" />
        <el-table-column prop="createdAt" label="创建时间" width="180" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewTaskDetail(row)">详情</el-button>
            <el-button
              v-if="row.status === 'pending' || row.status === 'running'"
              size="small"
              type="warning"
              @click="handleCancelTask(row.taskId)"
            >
              取消
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="historyPagination.pageNum"
        v-model:page-size="historyPagination.pageSize"
        :total="historyPagination.total"
        layout="total, prev, pager, next"
        @current-change="loadTrainingHistory"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-dialog>

    <!-- 调度配置对话框 -->
    <el-dialog v-model="showScheduleDlg" title="训练调度配置" width="900px">
      <el-button type="primary" @click="showAddScheduleDialog" style="margin-bottom: 15px">
        <el-icon><Plus /></el-icon>
        新增调度
      </el-button>

      <el-table :data="scheduleData" style="width: 100%" v-loading="scheduleLoading">
        <el-table-column prop="scheduleId" label="ID" width="60" />
        <el-table-column prop="modelName" label="模型名称" width="150" />
        <el-table-column prop="cronDescription" label="调度规则" min-width="200" />
        <el-table-column prop="isActive" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.isActive ? 'success' : 'info'">
              {{ row.isActive ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="nextRunTime" label="下次执行" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="editSchedule(row)">编辑</el-button>
            <el-button
              size="small"
              :type="row.isActive ? 'warning' : 'success'"
              @click="toggleSchedule(row)"
            >
              {{ row.isActive ? '禁用' : '启用' }}
            </el-button>
            <el-button size="small" type="danger" @click="deleteSchedule(row.scheduleId)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 新增/编辑调度对话框 -->
    <el-dialog v-model="showAddScheduleDlg" title="调度配置" width="600px">
      <el-form :model="scheduleForm" label-width="120px">
        <el-form-item label="模型名称" required>
          <el-select v-model="scheduleForm.modelName" placeholder="请选择模型">
            <el-option label="面试评估模型" value="面试评估模型" />
            <el-option label="简历解析模型" value="简历解析模型" />
            <el-option label="岗位推荐模型" value="岗位推荐模型" />
          </el-select>
        </el-form-item>
        <el-form-item label="Cron表达式" required>
          <el-input v-model="scheduleForm.cronExpression" placeholder="例如：0 0 2 * * 1" />
          <div class="form-tip">每周一凌晨2点执行：0 0 2 * * 1；每月1号凌晨3点：0 0 3 1 * ?</div>
        </el-form-item>
        <el-form-item label="是否启用">
          <el-switch v-model="scheduleForm.isActive" />
        </el-form-item>
        <el-form-item label="调度描述">
          <el-input v-model="scheduleForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddScheduleDlg = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitSchedule">保存</el-button>
      </template>
    </el-dialog>

    <!-- 灰度发布对话框 -->
    <el-dialog v-model="showDeployDlg" title="灰度发布" width="500px">
      <el-form :model="deployForm" label-width="120px">
        <el-form-item label="模型名称">
          <span>{{ deployForm.modelName }}</span>
        </el-form-item>
        <el-form-item label="版本号">
          <span>{{ deployForm.version }}</span>
        </el-form-item>
        <el-form-item label="灰度比例" required>
          <el-slider
            v-model="deployForm.grayRatio"
            :min="0"
            :max="100"
            :step="5"
            show-input
          />
          <div class="form-tip">调整灰度流量比例，0%表示不分配流量，100%表示全量发布</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDeployDlg = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitDeploy" :loading="deployLoading">
          确认
        </el-button>
      </template>
    </el-dialog>

    <!-- 回滚对话框 -->
    <el-dialog v-model="showRollbackDlg" title="模型回滚" width="600px">
      <el-alert
        title="警告：回滚操作会将当前版本标记为已回滚，并激活目标稳定版本为生产版本。"
        type="warning"
        :closable="false"
        style="margin-bottom: 20px"
      />
      <el-form :model="rollbackForm" label-width="120px">
        <el-form-item label="当前版本">
          <span>{{ rollbackForm.currentVersion }}</span>
        </el-form-item>
        <el-form-item label="目标版本">
          <el-select
            v-model="rollbackForm.targetStableModelId"
            placeholder="自动选择上一个稳定版本（可选）"
            clearable
            style="width: 100%"
          >
            <el-option
              v-for="item in stableVersions"
              :key="item.modelId"
              :label="`${item.version} (${item.status === 'production' ? '生产中' : '测试中'})`"
              :value="item.modelId"
            />
          </el-select>
          <div class="form-tip">不选择则自动使用上一个稳定版本</div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showRollbackDlg = false">取消</el-button>
        <el-button type="danger" @click="handleSubmitRollback" :loading="rollbackLoading">
          确认回滚
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getModelVersions,
  adjustGrayRatio,
  rollbackModel,
  triggerManualTraining,
  getTrainingHistory,
  cancelTrainingTask,
  getTrainingSchedules,
  saveTrainingSchedule,
  toggleTrainingSchedule,
  deleteTrainingSchedule
} from '@/api/model'

// 模型版本列表
const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  modelName: ''
})
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
})

// 训练对话框
const showTrainDialog = ref(false)
const training = ref(false)
const trainForm = reactive({
  modelName: '',
  trainingParams: '',
  description: ''
})

// 训练历史
const showHistoryDlg = ref(false)
const historyLoading = ref(false)
const historyData = ref([])
const historySearchForm = reactive({
  modelName: '',
  status: ''
})
const historyPagination = reactive({
  pageNum: 1,
  pageSize: 10,
  total: 0
})

// 灰度发布对话框
const showDeployDlg = ref(false)
const deployLoading = ref(false)
const deployForm = reactive({
  modelId: null,
  modelName: '',
  version: '',
  grayRatio: 0
})

// 回滚对话框
const showRollbackDlg = ref(false)
const rollbackLoading = ref(false)
const rollbackForm = reactive({
  modelId: null,
  currentVersion: '',
  targetStableModelId: null,
  targetVersion: ''
})

// 可用的稳定版本列表
const stableVersions = ref([])

// 调度配置
const showScheduleDlg = ref(false)
const showAddScheduleDlg = ref(false)
const scheduleLoading = ref(false)
const scheduleData = ref([])
const scheduleForm = reactive({
  scheduleId: null,
  modelName: '',
  cronExpression: '',
  isActive: true,
  description: ''
})

// 加载模型版本列表
const loadModelVersions = async () => {
  loading.value = true
  try {
    const res = await getModelVersions({
      modelName: searchForm.modelName,
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize
    })
    console.log('API Response (already unwrapped by interceptor):', res)
    
    // 响应拦截器已经返回了 res.data，所以这里直接使用
    if (res && res.records) {
      console.log('Data records:', res.records)
      console.log('Total:', res.total)
      tableData.value = res.records
      pagination.total = res.total
    } else {
      console.error('Invalid response format:', res)
      ElMessage.error('数据格式错误')
    }
  } catch (error) {
    console.error('Load model versions error:', error)
    ElMessage.error('加载模型版本失败: ' + (error.message || error))
  } finally {
    loading.value = false
  }
}

// 重置搜索
const handleResetSearch = () => {
  searchForm.modelName = ''
  pagination.pageNum = 1
  loadModelVersions()
}

// 获取状态类型
const getStatusType = (status) => {
  const map = {
    dev: 'info',
    test: 'warning',
    gray: '',
    production: 'success',
    rollback: 'danger'
  }
  return map[status] || 'info'
}

// 获取状态文本
const getStatusText = (status) => {
  const map = {
    dev: '开发中',
    test: '测试中',
    gray: '灰度中',
    production: '生产中',
    rollback: '已回滚'
  }
  return map[status] || status
}

// 训练模型
const handleTrainModel = (row) => {
  trainForm.modelName = row.modelName
  trainForm.trainingParams = ''
  trainForm.description = ''
  showTrainDialog.value = true
}

// 提交训练
const handleSubmitTrain = async () => {
  if (!trainForm.modelName) {
    ElMessage.warning('请选择模型')
    return
  }

  training.value = true
  try {
    const res = await triggerManualTraining(trainForm)
    if (res.code === 200) {
      ElMessage.success('训练任务已创建')
      showTrainDialog.value = false
      loadModelVersions()
    }
  } catch (error) {
    ElMessage.error('创建训练任务失败')
  } finally {
    training.value = false
  }
}

// 灰度发布
const handleDeploy = (row) => {
  deployForm.modelId = row.modelId
  deployForm.modelName = row.modelName
  deployForm.version = row.version
  deployForm.grayRatio = row.grayRatio || 0
  showDeployDlg.value = true
}

// 提交灰度发布
const handleSubmitDeploy = async () => {
  if (!deployForm.modelId) {
    ElMessage.warning('模型信息错误')
    return
  }

  if (deployForm.grayRatio < 0 || deployForm.grayRatio > 100) {
    ElMessage.warning('灰度比例必须在0-100之间')
    return
  }

  deployLoading.value = true
  try {
    const res = await adjustGrayRatio({
      modelId: deployForm.modelId,
      grayRatio: deployForm.grayRatio
    })
    if (res.code === 200) {
      ElMessage.success(`灰度比例已调整为 ${deployForm.grayRatio}%`)
      showDeployDlg.value = false
      loadModelVersions()
    }
  } catch (error) {
    ElMessage.error('灰度调整失败')
  } finally {
    deployLoading.value = false
  }
}

// 回滚
const handleRollback = async (row) => {
  rollbackForm.modelId = row.modelId
  rollbackForm.currentVersion = row.version
  rollbackForm.targetStableModelId = null
  rollbackForm.targetVersion = ''

  // 查找可用的稳定版本（排除当前版本）
  stableVersions.value = tableData.value.filter(v =>
    v.modelName === row.modelName &&
    v.modelId !== row.modelId &&
    (v.status === 'production' || v.status === 'test')
  )

  showRollbackDlg.value = true
}

// 提交回滚
const handleSubmitRollback = async () => {
  if (!rollbackForm.modelId) {
    ElMessage.warning('模型信息错误')
    return
  }

  rollbackLoading.value = true
  try {
    const res = await rollbackModel({
      modelId: rollbackForm.modelId,
      targetStableModelId: rollbackForm.targetStableModelId || undefined
    })
    if (res.code === 200) {
      ElMessage.success('模型回滚成功')
      showRollbackDlg.value = false
      loadModelVersions()
    }
  } catch (error) {
    ElMessage.error('回滚失败')
  } finally {
    rollbackLoading.value = false
  }
}

// 显示训练历史
const showHistoryDialog = () => {
  showHistoryDlg.value = true
  loadTrainingHistory()
}

// 加载训练历史
const loadTrainingHistory = async () => {
  historyLoading.value = true
  try {
    const res = await getTrainingHistory({
      modelName: historySearchForm.modelName,
      status: historySearchForm.status,
      pageNum: historyPagination.pageNum,
      pageSize: historyPagination.pageSize
    })
    if (res.code === 200) {
      historyData.value = res.data.records
      historyPagination.total = res.data.total
    }
  } catch (error) {
    ElMessage.error('加载训练历史失败')
  } finally {
    historyLoading.value = false
  }
}

// 获取任务状态类型
const getTaskStatusType = (status) => {
  const map = {
    pending: 'info',
    running: '',
    success: 'success',
    failed: 'danger',
    cancelled: 'warning'
  }
  return map[status] || 'info'
}

// 获取进度条状态
const getProgressStatus = (row) => {
  if (row.status === 'success') return 'success'
  if (row.status === 'failed') return 'exception'
  return null
}

// 查看任务详情
const viewTaskDetail = (row) => {
  ElMessage.info(`任务详情功能开发中，任务ID: ${row.taskId}`)
}

// 取消任务
const handleCancelTask = async (taskId) => {
  try {
    await ElMessageBox.confirm('确定要取消该训练任务吗？', '提示', {
      type: 'warning'
    })
    const res = await cancelTrainingTask(taskId)
    if (res.code === 200) {
      ElMessage.success('任务已取消')
      loadTrainingHistory()
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消任务失败')
    }
  }
}

// 显示调度配置
const showScheduleDialog = () => {
  showScheduleDlg.value = true
  loadTrainingSchedules()
}

// 加载调度配置
const loadTrainingSchedules = async () => {
  scheduleLoading.value = true
  try {
    const res = await getTrainingSchedules({
      pageNum: 1,
      pageSize: 20
    })
    if (res.code === 200) {
      scheduleData.value = res.data.records
    }
  } catch (error) {
    ElMessage.error('加载调度配置失败')
  } finally {
    scheduleLoading.value = false
  }
}

// 显示新增调度对话框
const showAddScheduleDialog = () => {
  scheduleForm.scheduleId = null
  scheduleForm.modelName = ''
  scheduleForm.cronExpression = ''
  scheduleForm.isActive = true
  scheduleForm.description = ''
  showAddScheduleDlg.value = true
}

// 编辑调度
const editSchedule = (row) => {
  scheduleForm.scheduleId = row.scheduleId
  scheduleForm.modelName = row.modelName
  scheduleForm.cronExpression = row.cronExpression
  scheduleForm.isActive = row.isActive
  scheduleForm.description = row.description || ''
  showAddScheduleDlg.value = true
}

// 提交调度配置
const handleSubmitSchedule = async () => {
  if (!scheduleForm.modelName || !scheduleForm.cronExpression) {
    ElMessage.warning('请填写必填项')
    return
  }

  try {
    const res = await saveTrainingSchedule(scheduleForm)
    if (res.code === 200) {
      ElMessage.success('调度配置保存成功')
      showAddScheduleDlg.value = false
      loadTrainingSchedules()
    }
  } catch (error) {
    ElMessage.error('保存调度配置失败')
  }
}

// 切换调度状态
const toggleSchedule = async (row) => {
  try {
    const res = await toggleTrainingSchedule({
      scheduleId: row.scheduleId,
      isActive: !row.isActive
    })
    if (res.code === 200) {
      ElMessage.success(row.isActive ? '调度已禁用' : '调度已启用')
      loadTrainingSchedules()
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 删除调度
const deleteSchedule = async (scheduleId) => {
  try {
    await ElMessageBox.confirm('确定要删除该调度配置吗？', '提示', {
      type: 'warning'
    })
    const res = await deleteTrainingSchedule(scheduleId)
    if (res.code === 200) {
      ElMessage.success('调度配置已删除')
      loadTrainingSchedules()
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadModelVersions()
})
</script>

<style scoped>
.model-version-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.search-form {
  margin-bottom: 20px;
}

.mb-20 {
  margin-bottom: 20px;
}

.form-tip {
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}
</style>
