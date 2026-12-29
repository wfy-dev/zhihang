<template>
  <div class="ai-quality-container">
    <!-- 数据统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-value">{{ stats.todaySessionCount }}</div>
            <div class="stat-label">今日AI面试场次</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-value">{{ stats.avgDeviationRate }}%</div>
            <div class="stat-label">人机评分平均偏差率</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-value">{{ stats.pendingAnnotationCount }}</div>
            <div class="stat-label">待标注任务数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-value">{{ stats.completedAnnotationCount }}</div>
            <div class="stat-label">已完成标注数</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 筛选区 -->
    <el-card class="filter-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="时间范围">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="标注状态">
          <el-select v-model="searchForm.annotationStatus" placeholder="请选择" clearable style="width: 140px">
            <el-option label="全部" value=""></el-option>
            <el-option label="未标注" value="pending"></el-option>
            <el-option label="已标注" value="completed"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            搜索
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 核心表格 -->
    <el-card class="table-card">
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <span>面试监控列表</span>
          <el-button type="primary" @click="handleCreateTask">
            <el-icon><Plus /></el-icon>
            创建标注任务
          </el-button>
        </div>
      </template>
      
      <el-table :data="tableData" v-loading="loading" border stripe style="width: 100%">
        <el-table-column label="面试会话ID" prop="sessionId" align="center" width="120" />
        
        <el-table-column label="求职者" prop="candidateName" width="120" />
        
        <el-table-column label="应聘岗位" prop="jobTitle" width="180" show-overflow-tooltip />
        
        <el-table-column label="AI评分" align="center" width="100">
          <template #default="scope">
            <el-tag :type="getScoreType(scope.row.aiScore)">
              {{ scope.row.aiScore || '-' }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="HR标注分" align="center" width="100">
          <template #default="scope">
            <span v-if="scope.row.hrScore">{{ scope.row.hrScore }}</span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        
        <el-table-column label="偏差值" align="center" width="100">
          <template #default="scope">
            <span v-if="scope.row.deviation !== null" :class="getDeviationClass(scope.row.deviation)">
              {{ scope.row.deviation }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        
        <el-table-column label="标注状态" align="center" width="100">
          <template #default="scope">
            <el-tag :type="scope.row.annotationStatus === 'completed' ? 'success' : 'warning'">
              {{ scope.row.annotationStatus === 'completed' ? '已标注' : '未标注' }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="面试时间" prop="interviewTime" align="center" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.interviewTime) }}
          </template>
        </el-table-column>
        
        <el-table-column label="操作" align="center" width="300" fixed="right">
          <template #default="scope">
            <el-button
              v-if="scope.row.annotationStatus === 'pending'"
              type="success"
              size="small"
              @click="handleAnnotate(scope.row)"
            >
              进行标注
            </el-button>
            <el-button
              v-if="scope.row.annotationStatus === 'pending'"
              type="primary"
              size="small"
              @click="handleAssignAnnotation(scope.row)"
            >
              指派标注
            </el-button>
            <el-button
              type="info"
              size="small"
              @click="handleViewDetail(scope.row)"
            >
              查看详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="pagination.pageNum"
          v-model:page-size="pagination.pageSize"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>

    <!-- 指派标注对话框 -->
    <el-dialog
      v-model="assignDialogVisible"
      title="指派标注任务"
      width="500px"
    >
      <el-form :model="assignForm" :rules="assignRules" ref="assignFormRef" label-width="100px">
        <el-form-item label="选择HR" prop="hrId">
          <el-select v-model="assignForm.hrId" placeholder="请选择HR" style="width: 100%">
            <el-option
              v-for="hr in hrList"
              :key="hr.userId"
              :label="hr.username"
              :value="hr.userId"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="标注说明" prop="instruction">
          <el-input
            v-model="assignForm.instruction"
            type="textarea"
            :rows="4"
            placeholder="请输入标注说明，例如：请对该候选人的技术能力进行详细标注"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAssignAnnotation" :loading="assigning">确定指派</el-button>
      </template>
    </el-dialog>
    
    <!-- 创建标注任务对话框 -->
    <el-dialog
      v-model="createTaskDialogVisible"
      title="创建标注任务"
      width="500px"
    >
      <el-form :model="createTaskForm" :rules="createTaskRules" ref="createTaskFormRef" label-width="100px">
        <el-form-item label="会话ID" prop="sessionId">
          <el-input v-model="createTaskForm.sessionId" placeholder="请输入面试会话ID" />
        </el-form-item>
        <el-form-item label="选择HR" prop="hrId">
          <el-select v-model="createTaskForm.hrId" placeholder="请选择HR" style="width: 100%">
            <el-option
              v-for="hr in hrList"
              :key="hr.userId"
              :label="hr.username"
              :value="hr.userId"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="标注说明" prop="instruction">
          <el-input
            v-model="createTaskForm.instruction"
            type="textarea"
            :rows="4"
            placeholder="请输入标注说明，例如：请对该候选人的技术能力进行详细标注"
          />
        </el-form-item>
        <el-form-item label="截止时间">
          <el-date-picker
            v-model="createTaskForm.deadline"
            type="datetime"
            placeholder="选择截止日期"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createTaskDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCreateTask" :loading="creating">确定创建</el-button>
      </template>
    </el-dialog>
    
    <!-- 进行标注对话框 -->
    <el-dialog
      v-model="annotateDialogVisible"
      title="进行标注"
      width="800px"
    >
      <div v-if="currentAnnotateSession">
        <el-descriptions :column="2" border style="margin-bottom: 20px;">
          <el-descriptions-item label="会话ID">{{ currentAnnotateSession.sessionId }}</el-descriptions-item>
          <el-descriptions-item label="求职者">{{ currentAnnotateSession.candidateName }}</el-descriptions-item>
          <el-descriptions-item label="应聘岗位" :span="2">{{ currentAnnotateSession.jobTitle }}</el-descriptions-item>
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
        <el-button type="primary" @click="submitAnnotation" :loading="annotating">提交标注</el-button>
      </template>
    </el-dialog>
    
    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="面试详情"
      width="900px"
    >
      <div v-if="currentDetailSession">
        <!-- 基本信息 -->
        <el-descriptions :column="3" border style="margin-bottom: 20px;">
          <el-descriptions-item label="会话ID">{{ currentDetailSession.sessionId }}</el-descriptions-item>
          <el-descriptions-item label="求职者">{{ currentDetailSession.candidateName }}</el-descriptions-item>
          <el-descriptions-item label="应聘岗位">{{ currentDetailSession.jobTitle }}</el-descriptions-item>
          <el-descriptions-item label="AI评分">
            <el-tag :type="getScoreType(currentDetailSession.aiScore)">
              {{ currentDetailSession.aiScore || '-' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="HR标注分">
            <span v-if="currentDetailSession.hrScore">{{ currentDetailSession.hrScore }}</span>
            <span v-else>-</span>
          </el-descriptions-item>
          <el-descriptions-item label="偏差值">
            <span v-if="currentDetailSession.deviation !== null" :class="getDeviationClass(currentDetailSession.deviation)">
              {{ currentDetailSession.deviation }}
            </span>
            <span v-else>-</span>
          </el-descriptions-item>
          <el-descriptions-item label="标注状态">
            <el-tag :type="currentDetailSession.annotationStatus === 'completed' ? 'success' : 'warning'">
              {{ currentDetailSession.annotationStatus === 'completed' ? '已标注' : '未标注' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="面试时间" :span="2">{{ formatTime(currentDetailSession.interviewTime) }}</el-descriptions-item>
        </el-descriptions>
        
        <!-- 问答详情 -->
        <el-divider content-position="left">问答记录（共{{ qaDetailList.length }}条）</el-divider>
        <div class="qa-container">
          <div v-for="(qa, index) in qaDetailList" :key="qa.qaId" class="qa-item">
            <div class="qa-header">
              <el-tag type="primary" size="small">问题 {{ index + 1 }}</el-tag>
              <el-tag v-if="qa.aiScore" :type="getScoreType(qa.aiScore)" size="small" style="margin-left: 10px;">
                AI评分: {{ qa.aiScore }}
              </el-tag>
              <el-tag v-if="qa.qualityScore" type="success" size="small" style="margin-left: 10px;">
                HR评分: {{ qa.qualityScore }}
              </el-tag>
            </div>
            <div class="qa-question">
              <strong>问题：</strong>{{ qa.questionText }}
            </div>
            <div class="qa-answer">
              <strong>回答：</strong>{{ qa.answerText }}
            </div>
            <div v-if="qa.comment" class="qa-comment">
              <strong>HR评语：</strong>{{ qa.comment }}
            </div>
          </div>
          
          <el-empty v-if="qaDetailList.length === 0" description="暂无问答记录" />
        </div>
      </div>
      
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Search, Refresh, Plus } from '@element-plus/icons-vue';
import { 
  getDeviationStats, 
  getInterviewSessions, 
  assignAnnotationTask
} from '@/api/aiQuality';
import { 
  createAnnotationTask, 
  submitAnnotation as submitAnnotationAPI,
  getPendingAnnotations
} from '@/api/annotation';
import request from '@/utils/request';

// 统计数据
const stats = reactive({
  todaySessionCount: 0,
  avgDeviationRate: 0,
  pendingAnnotationCount: 0,
  completedAnnotationCount: 0
});

// 搜索表单
const searchForm = reactive({
  dateRange: [],
  annotationStatus: ''
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 指派标注对话框
const assignDialogVisible = ref(false);
const assigning = ref(false);
const assignForm = reactive({
  sessionId: null,
  hrId: null,
  instruction: ''
});
const assignRules = {
  hrId: [{ required: true, message: '请选择HR', trigger: 'change' }],
  instruction: [{ required: true, message: '请填写标注说明', trigger: 'blur' }]
};
const hrList = ref([]);
const assignFormRef = ref(null);

// 创建任务对话框
const createTaskDialogVisible = ref(false);
const creating = ref(false);
const createTaskForm = reactive({
  sessionId: '',
  hrId: null,
  instruction: '',
  deadline: ''
});
const createTaskRules = {
  sessionId: [{ required: true, message: '请输入会话ID', trigger: 'blur' }],
  hrId: [{ required: true, message: '请选择HR', trigger: 'change' }],
  instruction: [{ required: true, message: '请填写标注说明', trigger: 'blur' }]
};
const createTaskFormRef = ref(null);

// 标注对话框
const annotateDialogVisible = ref(false);
const annotating = ref(false);
const currentAnnotateSession = ref(null);
const qaList = ref([]);
const overallForm = reactive({
  overallScore: 0,
  overallComment: ''
});

// 详情对话框
const detailDialogVisible = ref(false);
const currentDetailSession = ref(null);
const qaDetailList = ref([]);

// 获取统计数据
const fetchStats = async () => {
  try {
    const params = {};
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.startTime = searchForm.dateRange[0] + ' 00:00:00';
      params.endTime = searchForm.dateRange[1] + ' 23:59:59';
    }
    
    const res = await getDeviationStats(params);
    if (res) {
      Object.assign(stats, res);
    }
  } catch (error) {
    console.error('获取统计数据失败:', error);
  }
};

// 获取表格数据
const fetchData = async () => {
  loading.value = true;
  try {
    const params = {
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize,
      startTime: searchForm.dateRange?.[0] ? searchForm.dateRange[0] + ' 00:00:00' : undefined,
      endTime: searchForm.dateRange?.[1] ? searchForm.dateRange[1] + ' 23:59:59' : undefined,
      annotationStatus: searchForm.annotationStatus || undefined
    };
    
    const res = await getInterviewSessions(params);
    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
    }
  } catch (error) {
    console.error('获取数据失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    loading.value = false;
  }
};

// 获取HR列表
const fetchHRList = async () => {
  try {
    // 🌟 Mock注入public.sql中存在的3个核心HR人员（临时方案，待后端提供真实接口）
    hrList.value = [
      { userId: 301, username: 'hr_xiaowang (贵州筑梦高新)' },
      { userId: 302, username: 'hr_lisa (北京航宇智源)' },
      { userId: 303, username: 'hr_badguy (皮包壳工作室)' }
    ];
  } catch (error) {
    console.error('获取HR列表失败:', error);
    hrList.value = [];
  }
};

// 搜索
const handleSearch = () => {
  pagination.pageNum = 1;
  fetchData();
  fetchStats();
};

// 重置
const handleReset = () => {
  searchForm.dateRange = [];
  searchForm.annotationStatus = '';
  handleSearch();
};

// 指派标注
const handleAssignAnnotation = (row) => {
  assignForm.sessionId = row.sessionId;
  assignForm.hrId = null;
  assignForm.instruction = '';
  assignDialogVisible.value = true;
};

// 提交指派
const submitAssignAnnotation = async () => {
  try {
    await assignFormRef.value.validate();
    assigning.value = true;
    
    await assignAnnotationTask(assignForm);
    
    ElMessage.success('指派成功');
    assignDialogVisible.value = false;
    fetchData();
    fetchStats();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('指派失败:', error);
      ElMessage.error('指派失败');
    }
  } finally {
    assigning.value = false;
  }
};

// 创建任务
const handleCreateTask = () => {
  createTaskForm.sessionId = '';
  createTaskForm.hrId = null;
  createTaskForm.instruction = '';
  createTaskForm.deadline = '';
  createTaskDialogVisible.value = true;
};

// 提交创建任务
const submitCreateTask = async () => {
  try {
    await createTaskFormRef.value.validate();
    creating.value = true;
    
    // 格式化日期
    let deadlineStr = '';
    if (createTaskForm.deadline) {
      const date = new Date(createTaskForm.deadline);
      deadlineStr = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}:${String(date.getSeconds()).padStart(2, '0')}`;
    }
    
    await createAnnotationTask({
      sessionId: createTaskForm.sessionId,
      assignedTo: createTaskForm.hrId,
      instruction: createTaskForm.instruction,
      deadline: deadlineStr
    });
    
    ElMessage.success('创建任务成功');
    createTaskDialogVisible.value = false;
    fetchData();
    fetchStats();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('创建任务失败:', error);
      ElMessage.error('创建任务失败');
    }
  } finally {
    creating.value = false;
  }
};

// 进行标注
const handleAnnotate = async (row) => {
  currentAnnotateSession.value = row;
  
  try {
    // 使用AIAgentQuality API获取会话详情，其中包含QA记录
    const res = await request({
      url: `/admin/ai/quality/sessions/${row.sessionId}`,
      method: 'get'
    });
    
    if (res && res.qaRecords && Array.isArray(res.qaRecords)) {
      qaList.value = res.qaRecords.map(qa => ({
        ...qa,
        qualityScore: null,
        comment: ''
      }));
      
      // 计算初始平均分
      calculateOverallScore();
      annotateDialogVisible.value = true;
    } else {
      ElMessage.warning('暂无待标注的问答记录');
    }
  } catch (error) {
    console.error('获取QA列表失败:', error);
    ElMessage.error('加载标注数据失败');
  }
};

// 计算综合评分
const calculateOverallScore = () => {
  const validScores = qaList.value.filter(qa => qa.qualityScore !== null && qa.qualityScore !== undefined);
  if (validScores.length > 0) {
    const sum = validScores.reduce((acc, qa) => acc + qa.qualityScore, 0);
    overallForm.overallScore = (sum / validScores.length).toFixed(1);
  } else {
    overallForm.overallScore = 0;
  }
};

// 提交标注
const submitAnnotation = async () => {
  // 验证是否所有QA都已评分
  const unscoredQA = qaList.value.filter(qa => qa.qualityScore === null || qa.qualityScore === undefined);
  if (unscoredQA.length > 0) {
    ElMessage.warning(`还有 ${unscoredQA.length} 个问答未评分，请完成所有评分后再提交`);
    return;
  }
  
  annotating.value = true;
  try {
    await submitAnnotationAPI({
      sessionId: currentAnnotateSession.value.sessionId,
      qaScores: qaList.value.map(qa => ({
        qaId: qa.qaId,
        qualityScore: qa.qualityScore,
        comment: qa.comment
      })),
      overallScore: overallForm.overallScore,
      overallComment: overallForm.overallComment
    });
    
    ElMessage.success('标注提交成功');
    annotateDialogVisible.value = false;
    fetchData();
    fetchStats();
  } catch (error) {
    console.error('提交标注失败:', error);
    ElMessage.error('提交失败');
  } finally {
    annotating.value = false;
  }
};

// 查看详情
const handleViewDetail = (row) => {
  currentDetailSession.value = row;
  
  // 获取该会话的QA列表
  fetchQADetail(row.sessionId);
  
  detailDialogVisible.value = true;
};

// 获取QA详情
const fetchQADetail = async (sessionId) => {
  try {
    // 使用AIAgentQuality API获取会话详情，其中包含QA记录
    const res = await request({
      url: `/admin/ai/quality/sessions/${sessionId}`,
      method: 'get'
    });
    
    if (res && res.qaRecords && Array.isArray(res.qaRecords)) {
      qaDetailList.value = res.qaRecords;
    } else {
      qaDetailList.value = [];
    }
  } catch (error) {
    console.error('获取QA详情失败:', error);
    qaDetailList.value = [];
  }
};

// 分页
const handleSizeChange = (val) => {
  pagination.pageSize = val;
  fetchData();
};

const handleCurrentChange = (val) => {
  pagination.pageNum = val;
  fetchData();
};

// 工具函数
const getScoreType = (score) => {
  if (!score) return 'info';
  if (score >= 90) return 'success';
  if (score >= 80) return '';
  if (score >= 60) return 'warning';
  return 'danger';
};

const getDeviationClass = (deviation) => {
  if (deviation > 20) return 'text-danger';
  if (deviation > 10) return 'text-warning';
  return 'text-success';
};

const formatTime = (time) => {
  if (!time) return '-';
  const date = new Date(time);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hour = String(date.getHours()).padStart(2, '0');
  const minute = String(date.getMinutes()).padStart(2, '0');
  return `${year}-${month}-${day} ${hour}:${minute}`;
};

onMounted(() => {
  fetchStats();
  fetchData();
  fetchHRList();
});
</script>

<style scoped>
.ai-quality-container {
  padding: 20px;
  background-color: var(--zh-bg-body);
}

.stats-row {
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
  padding: 20px 0;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: var(--zh-color-primary);
  margin-bottom: 10px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.filter-card {
  margin-bottom: 20px;
}

.table-card {
  margin-bottom: 20px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.text-danger {
  color: #f56c6c;
  font-weight: bold;
}

.text-warning {
  color: #e6a23c;
  font-weight: bold;
}

.text-success {
  color: #67c23a;
  font-weight: bold;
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

.qa-header {
  margin-bottom: 10px;
  display: flex;
  align-items: center;
}

.qa-comment {
  margin-top: 10px;
  padding: 10px;
  background-color: #ecf5ff;
  border-left: 3px solid #409eff;
  color: #606266;
  line-height: 1.6;
}
</style>
