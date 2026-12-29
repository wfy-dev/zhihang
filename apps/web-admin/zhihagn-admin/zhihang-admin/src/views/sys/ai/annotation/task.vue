<template>
  <div class="annotation-task-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>标注任务指派流</span>
          <el-button type="primary" @click="handleCreate">创建任务</el-button>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%" v-loading="loading">
        <el-table-column prop="taskId" label="任务ID" width="100" align="center" />
        <el-table-column prop="sessionId" label="会话ID" width="100" align="center" />
        <el-table-column prop="candidateName" label="求职者" width="120" />
        <el-table-column prop="jobTitle" label="应聘岗位" width="180" show-overflow-tooltip />
        <el-table-column prop="hrName" label="指派HR" width="120" />
        <el-table-column prop="status" label="任务状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="instruction" label="标注说明" min-width="200" show-overflow-tooltip />
        <el-table-column prop="assignedAt" label="指派时间" width="180" align="center" />
        <el-table-column prop="completedAt" label="完成时间" width="180" align="center">
          <template #default="{ row }">
            {{ row.completedAt || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right" align="center">
          <template #default="{ row }">
            <el-button v-if="row.status === 'pending'" size="small" type="success" @click="handleAnnotate(row)">进行标注</el-button>
            <el-button size="small" type="primary" @click="handleAssign(row)">重新指派</el-button>
            <el-button size="small" type="info" @click="handleView(row)">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.pageNum"
          v-model:page-size="pagination.pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="pagination.total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    
    <!-- 指派对话框 -->
    <el-dialog v-model="assignDialogVisible" title="重新指派任务" width="500px">
      <el-form :model="assignForm" label-width="100px">
        <el-form-item label="任务名称">
          <el-input v-model="assignForm.taskName" disabled />
        </el-form-item>
        <el-form-item label="指派给">
          <el-select v-model="assignForm.assignedTo" placeholder="请选择HR" style="width: 100%">
            <el-option 
              v-for="hr in hrList" 
              :key="hr.userId" 
              :label="hr.realName" 
              :value="hr.userId" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="assignForm.deadline"
            type="datetime"
            placeholder="选择截止日期"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="assignForm.remark" type="textarea" :rows="3" placeholder="请输入备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssign" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="任务详情" width="700px">
      <el-descriptions :column="2" border v-if="currentTask">
        <el-descriptions-item label="任务ID">{{ currentTask.taskId }}</el-descriptions-item>
        <el-descriptions-item label="会话ID">{{ currentTask.sessionId }}</el-descriptions-item>
        <el-descriptions-item label="求职者">{{ currentTask.candidateName }}</el-descriptions-item>
        <el-descriptions-item label="应聘岗位">{{ currentTask.jobTitle }}</el-descriptions-item>
        <el-descriptions-item label="指派HR">{{ currentTask.hrName }}</el-descriptions-item>
        <el-descriptions-item label="任务状态">
          <el-tag :type="getStatusType(currentTask.status)">
            {{ getStatusText(currentTask.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="标注说明" :span="2">{{ currentTask.instruction || '暂无说明' }}</el-descriptions-item>
        <el-descriptions-item label="指派时间" :span="2">{{ currentTask.assignedAt || '-' }}</el-descriptions-item>
        <el-descriptions-item label="完成时间" :span="2">{{ currentTask.completedAt || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
    
    <!-- 创建任务对话框 -->
    <el-dialog v-model="createDialogVisible" title="创建标注任务" width="500px">
      <el-form :model="createForm" label-width="100px">
        <el-form-item label="会话ID" required>
          <el-input v-model="createForm.sessionId" placeholder="请输入会话ID" />
        </el-form-item>
        <el-form-item label="指派给" required>
          <el-select v-model="createForm.assignedTo" placeholder="请选择HR" style="width: 100%">
            <el-option 
              v-for="hr in hrList" 
              :key="hr.userId" 
              :label="hr.realName" 
              :value="hr.userId" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="标注说明">
          <el-input v-model="createForm.instruction" type="textarea" :rows="3" placeholder="请输入标注说明" />
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="createForm.deadline"
            type="datetime"
            placeholder="选择截止日期"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreate" :loading="submitLoading">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 标注对话框 -->
    <el-dialog v-model="annotateDialogVisible" title="进行标注" width="800px">
      <div v-if="currentAnnotateTask">
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="会话ID">{{ currentAnnotateTask.sessionId }}</el-descriptions-item>
          <el-descriptions-item label="求职者">{{ currentAnnotateTask.candidateName }}</el-descriptions-item>
          <el-descriptions-item label="应聘岗位" :span="2">{{ currentAnnotateTask.jobTitle }}</el-descriptions-item>
        </el-descriptions>
        
        <el-divider content-position="left">问答内容</el-divider>
        <div class="qa-container">
          <div v-for="(qa, index) in qaList" :key="qa.qaId" class="qa-item">
            <div class="qa-question">
              <strong>问题 {{ index + 1 }}：</strong>{{ qa.questionText }}
            </div>
            <div class="qa-answer">
              <strong>回答：</strong>{{ qa.answerText }}
            </div>
            <div class="qa-score">
              <el-form :model="qa" label-width="80px">
                <el-form-item label="质量评分">
                  <el-input-number 
                    v-model="qa.qualityScore" 
                    :min="0" 
                    :max="100" 
                    :precision="1"
                    placeholder="请输入0-100的分数"
                  />
                </el-form-item>
                <el-form-item label="评语">
                  <el-input 
                    v-model="qa.comment" 
                    type="textarea" 
                    :rows="2"
                    placeholder="请输入对该回答的评价"
                  />
                </el-form-item>
              </el-form>
            </div>
          </div>
        </div>
        
        <el-divider content-position="left">整体评价</el-divider>
        <el-form :model="overallForm" label-width="100px">
          <el-form-item label="综合评分">
            <el-input-number 
              v-model="overallForm.overallScore" 
              :min="0" 
              :max="100" 
              :precision="1"
              placeholder="系统自动计算平均分"
              disabled
            />
          </el-form-item>
          <el-form-item label="综合评价">
            <el-input 
              v-model="overallForm.overallComment" 
              type="textarea" 
              :rows="3"
              placeholder="请输入对候选人的整体评价"
            />
          </el-form-item>
        </el-form>
      </div>
      
      <template #footer>
        <el-button @click="annotateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAnnotation" :loading="submitLoading">提交标注</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getAnnotationTaskList, reassignAnnotationTask, createAnnotationTask, getHRList, submitAnnotation as submitAnnotationApi, getPendingAnnotations } from '@/api/annotation'

const loading = ref(false)
const submitLoading = ref(false)
const tableData = ref([])
const hrList = ref([]) // HR用户列表
const pagination = reactive({
  pageNum: 1,
  pageSize: 10,
  total: 0
})

// 指派对话框
const assignDialogVisible = ref(false)
const assignForm = reactive({
  taskId: null,
  taskName: '',
  assignedTo: '',
  deadline: '',
  remark: ''
})

// 详情对话框
const detailDialogVisible = ref(false)
const currentTask = ref(null)

// 创建任务对话框
const createDialogVisible = ref(false)
const createForm = reactive({
  sessionId: '',
  assignedTo: '',
  instruction: '',
  deadline: ''
})

// 标注对话框
const annotateDialogVisible = ref(false)
const currentAnnotateTask = ref(null)
const qaList = ref([])
const overallForm = reactive({
  overallScore: 0,
  overallComment: ''
})

// 加载任务列表
const loadTaskList = async () => {
  loading.value = true
  try {
    const res = await getAnnotationTaskList({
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
    console.error('加载任务列表失败:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 加载HR列表
const loadHRList = async () => {
  try {
    const res = await getHRList()
    if (res && Array.isArray(res)) {
      hrList.value = res
    }
  } catch (error) {
    console.error('加载HR列表失败:', error)
  }
}

const getStatusType = (status) => {
  const map = {
    pending: 'info',
    in_progress: 'primary',
    completed: 'success',
    overdue: 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    pending: '待处理',
    in_progress: '进行中',
    completed: '已完成',
    overdue: '已逾期'
  }
  return map[status] || status
}

const handleAssign = (row) => {
  assignForm.taskId = row.taskId
  assignForm.taskName = row.sessionId ? `会话${row.sessionId}` : `任务${row.taskId}`
  assignForm.assignedTo = row.hrName || ''
  assignForm.deadline = row.annotationDeadline ? new Date(row.annotationDeadline) : ''
  assignForm.remark = ''
  assignDialogVisible.value = true
}

const submitAssign = async () => {
  if (!assignForm.assignedTo) {
    ElMessage.warning('请选择指派对象')
    return
  }
  
  submitLoading.value = true
  try {
    // 格式化日期为 yyyy-MM-dd HH:mm:ss
    let deadlineStr = ''
    if (assignForm.deadline) {
      const date = new Date(assignForm.deadline)
      deadlineStr = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
    }
    
    const res = await reassignAnnotationTask({
      taskId: assignForm.taskId,
      assignedTo: assignForm.assignedTo,
      deadline: deadlineStr,
      remark: assignForm.remark
    })
    
    // request.js拦截器已经剥离了外层Result
    if (res !== null && res !== undefined) {
      ElMessage.success('重新指派成功')
      assignDialogVisible.value = false
      loadTaskList()
    } else {
      ElMessage.error('操作失败')
    }
  } catch (error) {
    console.error('重新指派失败:', error)
    ElMessage.error('操作失败')
  } finally {
    submitLoading.value = false
  }
}

const handleView = (row) => {
  currentTask.value = row
  detailDialogVisible.value = true
}

// 进行标注
const handleAnnotate = async (row) => {
  currentAnnotateTask.value = row
  
  // 获取该任务对应的QA列表
  try {
    const res = await getPendingAnnotations({ taskId: row.taskId })
    if (res && Array.isArray(res)) {
      qaList.value = res.map(qa => ({
        ...qa,
        qualityScore: null,
        comment: ''
      }))
      
      // 计算初始平均分
      calculateOverallScore()
      annotateDialogVisible.value = true
    } else {
      ElMessage.warning('暂无待标注的问答记录')
    }
  } catch (error) {
    console.error('获取QA列表失败:', error)
    ElMessage.error('加载标注数据失败')
  }
}

// 计算综合评分
const calculateOverallScore = () => {
  const validScores = qaList.value.filter(qa => qa.qualityScore !== null && qa.qualityScore !== undefined)
  if (validScores.length > 0) {
    const sum = validScores.reduce((acc, qa) => acc + qa.qualityScore, 0)
    overallForm.overallScore = (sum / validScores.length).toFixed(1)
  } else {
    overallForm.overallScore = 0
  }
}

// 提交标注
const submitAnnotation = async () => {
  // 验证是否所有QA都已评分
  const unscoredQA = qaList.value.filter(qa => qa.qualityScore === null || qa.qualityScore === undefined)
  if (unscoredQA.length > 0) {
    ElMessage.warning(`还有 ${unscoredQA.length} 个问答未评分，请完成所有评分后再提交`)
    return
  }
  
  submitLoading.value = true
  try {
    const res = await submitAnnotationApi({
      taskId: currentAnnotateTask.value.taskId,
      qaScores: qaList.value.map(qa => ({
        qaId: qa.qaId,
        qualityScore: qa.qualityScore,
        comment: qa.comment
      })),
      overallScore: overallForm.overallScore,
      overallComment: overallForm.overallComment
    })
    
    if (res !== null && res !== undefined) {
      ElMessage.success('标注提交成功')
      annotateDialogVisible.value = false
      loadTaskList()
    } else {
      ElMessage.error('提交失败')
    }
  } catch (error) {
    console.error('提交标注失败:', error)
    ElMessage.error('提交失败')
  } finally {
    submitLoading.value = false
  }
}

// 创建任务
const handleCreate = () => {
  createForm.sessionId = ''
  createForm.assignedTo = ''
  createForm.instruction = ''
  createForm.deadline = ''
  createDialogVisible.value = true
}

const submitCreate = async () => {
  if (!createForm.sessionId) {
    ElMessage.warning('请输入会话ID')
    return
  }
  if (!createForm.assignedTo) {
    ElMessage.warning('请选择指派对象')
    return
  }
  
  submitLoading.value = true
  try {
    // 格式化日期为 yyyy-MM-dd HH:mm:ss
    let deadlineStr = ''
    if (createForm.deadline) {
      const date = new Date(createForm.deadline)
      deadlineStr = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`
    }
    
    const res = await createAnnotationTask({
      sessionId: createForm.sessionId,
      assignedTo: createForm.assignedTo,
      instruction: createForm.instruction,
      deadline: deadlineStr
    })
    
    // request.js拦截器已经剥离了外层Result
    if (res !== null && res !== undefined) {
      ElMessage.success('创建任务成功')
      createDialogVisible.value = false
      loadTaskList()
    } else {
      ElMessage.error('操作失败')
    }
  } catch (error) {
    console.error('创建任务失败:', error)
    ElMessage.error('操作失败')
  } finally {
    submitLoading.value = false
  }
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  pagination.pageNum = 1
  loadTaskList()
}

const handleCurrentChange = (val) => {
  pagination.pageNum = val
  loadTaskList()
}

onMounted(() => {
  loadTaskList()
  loadHRList()
})
</script>

<style scoped>
.annotation-task-container {
  padding: 20px;
}

.card-header {
  font-weight: 500;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.qa-container {
  max-height: 400px;
  overflow-y: auto;
}

.qa-item {
  margin-bottom: 30px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.qa-question {
  margin-bottom: 10px;
  color: #303133;
  line-height: 1.6;
}

.qa-answer {
  margin-bottom: 15px;
  color: #606266;
  line-height: 1.6;
}

.qa-score {
  background-color: #fff;
  padding: 15px;
  border-radius: 4px;
}
</style>
