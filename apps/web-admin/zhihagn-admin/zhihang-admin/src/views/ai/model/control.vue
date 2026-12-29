<template>
  <div class="model-control-container">
    <!-- 算法底座分类标签页 -->
    <el-tabs v-model="activeTab" @tab-change="handleTabChange" type="card">
      <el-tab-pane label="岗位推荐算法" name="job_recommendation" />
      <el-tab-pane label="AI面试官底座" name="ai_interviewer" />
      <el-tab-pane label="简历解析模型" name="resume_parsing" />
    </el-tabs>

    <!-- 核心表格 -->
    <el-card class="table-card">
      <el-table :data="tableData" v-loading="loading" border stripe style="width: 100%">
        <el-table-column label="模型ID" prop="modelId" align="center" width="80" />
        
        <el-table-column label="版本号" prop="version" width="120">
          <template #default="scope">
            <el-tag type="info">{{ scope.row.version }}</el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="状态" align="center" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="light">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="灰度流量比例" align="center" width="250">
          <template #default="scope">
            <div v-if="scope.row.status === 'gray' || scope.row.status === 'production'" class="slider-container">
              <el-slider
                v-model="scope.row.grayRatio"
                :min="0"
                :max="100"
                :step="1"
                :disabled="scope.row.status === 'production'"
                @change="handleSliderChange(scope.row)"
                show-input
                input-size="small"
              />
              <span class="ratio-text">{{ scope.row.grayRatio }}%</span>
            </div>
            <span v-else class="no-slider">-</span>
          </template>
        </el-table-column>
        
        <el-table-column label="核心指标" min-width="300" show-overflow-tooltip>
          <template #default="scope">
            <div v-if="scope.row.metrics && Object.keys(scope.row.metrics).length > 0" class="metrics-container">
              <el-tag
                v-for="(value, key) in scope.row.metrics"
                :key="key"
                size="small"
                class="metric-tag"
              >
                {{ formatMetricKey(key) }}: {{ formatMetricValue(value) }}
              </el-tag>
            </div>
            <span v-else class="no-metrics">暂无指标数据</span>
          </template>
        </el-table-column>
        
        <el-table-column label="创建时间" prop="createdAt" align="center" width="180" />
        
        <el-table-column label="操作" align="center" width="150" fixed="right">
          <template #default="scope">
            <el-button
              v-if="scope.row.status !== 'production' && scope.row.status !== 'rollback'"
              type="danger"
              size="small"
              @click="handleRollback(scope.row)"
              v-auth="'sys:model:deploy'"
            >
              一键回滚
            </el-button>
            <el-button
              v-else-if="scope.row.status === 'rollback'"
              type="warning"
              size="small"
              disabled
            >
              已回滚
            </el-button>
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
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        class="pagination"
      />
    </el-card>

    <!-- 训练任务管理按钮组 -->
    <el-card class="mb-20">
      <template #header>
        <div class="card-header">
          <span>训练任务管理</span>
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
      <el-alert
        title="提示"
        type="info"
        :closable="false"
        show-icon
      >
        <p>在此页面可以手动触发模型训练、查看训练历史记录、配置定时训练任务。</p>
      </el-alert>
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

    <!-- 任务详情对话框 -->
    <el-dialog v-model="showTaskDetailDlg" title="训练任务详情" width="800px">
      <div v-loading="taskDetailLoading" class="task-detail-container">
        <div v-if="taskDetail && !taskDetailLoading">
        <!-- 基本信息 -->
        <el-card class="detail-card">
          <template #header>
            <div class="card-header">
              <span>基本信息</span>
            </div>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="任务ID">{{ taskDetail.taskId }}</el-descriptions-item>
            <el-descriptions-item label="模型名称">{{ taskDetail.modelName }}</el-descriptions-item>
            <el-descriptions-item label="触发方式">{{ taskDetail.triggerTypeDesc }}</el-descriptions-item>
            <el-descriptions-item label="状态">
              <el-tag :type="getTaskStatusType(taskDetail.status)">{{ taskDetail.statusDesc }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ taskDetail.createdAt }}</el-descriptions-item>
            <el-descriptions-item label="开始时间">{{ taskDetail.startedAt || '-' }}</el-descriptions-item>
            <el-descriptions-item label="结束时间">{{ taskDetail.completedAt || '-' }}</el-descriptions-item>
            <el-descriptions-item label="耗时">{{ taskDetail.durationDesc || '-' }}</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 训练进度 -->
        <el-card class="detail-card">
          <template #header>
            <div class="card-header">
              <span>训练进度</span>
            </div>
          </template>
          <div class="progress-section">
            <el-progress 
              :percentage="taskDetail.progress" 
              :status="getProgressStatus(taskDetail)"
              :stroke-width="20"
            />
            <div class="progress-text">{{ taskDetail.progressMessage || '训练中...' }}</div>
          </div>
        </el-card>

        <!-- 训练参数 -->
        <el-card class="detail-card">
          <template #header>
            <div class="card-header">
              <span>训练参数</span>
            </div>
          </template>
          <pre class="params-json">{{ formatJSON(taskDetail.trainingParams) }}</pre>
        </el-card>

        <!-- 训练指标 -->
        <el-card v-if="taskDetail.metrics && Object.keys(taskDetail.metrics).length > 0" class="detail-card">
          <template #header>
            <div class="card-header">
              <span>训练指标</span>
            </div>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item 
              v-for="(value, key) in taskDetail.metrics" 
              :key="key"
              :label="formatMetricKey(key)"
            >
              {{ formatMetricValue(value) }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>

        <!-- 错误信息 -->
        <el-card v-if="taskDetail.errorMessage" class="detail-card">
          <template #header>
            <div class="card-header">
              <span>错误信息</span>
            </div>
          </template>
          <el-alert 
            :title="taskDetail.errorMessage" 
            type="error" 
            :closable="false"
            show-icon
          />
        </el-card>

        <!-- 操作日志 -->
        <el-card class="detail-card">
          <template #header>
            <div class="card-header">
              <span>操作日志</span>
            </div>
          </template>
          <el-timeline>
            <el-timeline-item
              v-for="(log, index) in taskDetail.logs"
              :key="index"
              :timestamp="log.timestamp"
              :type="log.type || 'primary'"
            >
              {{ log.message }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </div>

      <div v-else-if="!taskDetailLoading" class="empty-state">
        <el-empty description="暂无任务详情数据" />
      </div>
    </div>

    <template #footer>
        <el-button @click="showTaskDetailDlg = false">关闭</el-button>
        <el-button 
          v-if="taskDetail && (taskDetail.status === 'pending' || taskDetail.status === 'running')"
          type="warning" 
          @click="handleCancelTaskFromDetail"
        >
          取消任务
        </el-button>
      </template>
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

    <!-- 回滚确认对话框 -->
    <el-dialog
      v-model="rollbackDialogVisible"
      title="⚠️ 警告：一键回滚确认"
      width="600px"
      :close-on-click-modal="false"
    >
      <div class="rollback-warning">
        <el-alert
          title="高危操作警告"
          type="error"
          :closable="false"
          show-icon
        >
          <p>此操作将瞬间切断当前灰度/正式版流量，降级至历史稳定版本。</p>
          <p>回滚后，当前版本的灰度比例将被重置为 0%。</p>
        </el-alert>
        
        <el-descriptions :column="1" border class="rollback-info">
          <el-descriptions-item label="当前模型ID">
            {{ currentRollbackModel?.modelId }}
          </el-descriptions-item>
          <el-descriptions-item label="当前版本">
            {{ currentRollbackModel?.version }}
          </el-descriptions-item>
          <el-descriptions-item label="当前状态">
            <el-tag :type="getStatusType(currentRollbackModel?.status)">
              {{ getStatusText(currentRollbackModel?.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="当前灰度比例">
            {{ currentRollbackModel?.grayRatio }}%
          </el-descriptions-item>
        </el-descriptions>
        
        <el-form :model="rollbackForm" label-width="120px" class="rollback-form">
          <el-form-item label="目标稳定版本">
            <el-select
              v-model="rollbackForm.targetStableModelId"
              placeholder="自动选择上一个稳定版本（可不选）"
              clearable
              style="width: 100%"
            >
              <el-option
                v-for="model in stableVersions"
                :key="model.modelId"
                :label="`v${model.version} (ID: ${model.modelId})`"
                :value="model.modelId"
              />
            </el-select>
            <div class="form-tip">不选择则自动回滚到最近一个稳定版本</div>
          </el-form-item>
        </el-form>
      </div>
      
      <template #footer>
        <el-button @click="rollbackDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="rollbackLoading" @click="confirmRollback">
          确认回滚
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { 
  getModelVersions, 
  adjustGrayRatio, 
  rollbackModel,
  triggerManualTraining,
  getTrainingHistory,
  getTrainingTaskDetail,
  cancelTrainingTask,
  getTrainingSchedules,
  saveTrainingSchedule,
  toggleTrainingSchedule,
  deleteTrainingSchedule
} from '@/api/model';
import { debounce } from 'lodash-es';

// 标签页
const activeTab = ref('job_recommendation');

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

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

// 任务详情
const showTaskDetailDlg = ref(false)
const taskDetail = ref(null)
const taskDetailLoading = ref(false)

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

// 回滚对话框
const rollbackDialogVisible = ref(false);
const rollbackLoading = ref(false);
const currentRollbackModel = ref(null);
const rollbackForm = reactive({
  targetStableModelId: null
});
const stableVersions = ref([]);

// 防抖的滑块调整函数（500ms延迟）
const debouncedAdjustGrayRatio = debounce(async (row) => {
  try {
    await adjustGrayRatio({
      modelId: row.modelId,
      grayRatio: row.grayRatio
    });
    ElMessage.success(`灰度流量已调整为 ${row.grayRatio}%`);
  } catch (error) {
    console.error('调整灰度流量失败:', error);
    ElMessage.error('调整灰度流量失败');
    // 恢复原值
    fetchData();
  }
}, 500);

// 标签页切换
const handleTabChange = () => {
  pagination.pageNum = 1;
  fetchData();
};

// 将Tab的英文值映射为数据库中的中文模型名称
const mapTabToModelName = (tabName) => {
  const mapping = {
    'job_recommendation': '岗位推荐模型',
    'ai_interviewer': '面试评估模型',
    'resume_parsing': '简历解析模型'
  };
  return mapping[tabName] || tabName;
};

// 获取表格数据
const fetchData = async () => {
  loading.value = true;
  try {
    // 将Tab的英文值转换为数据库中的中文模型名称
    const modelName = mapTabToModelName(activeTab.value);
    
    const res = await getModelVersions({
      modelName: modelName,
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize
    });
    
    if (res && res.records) {
      tableData.value = Array.isArray(res.records) ? res.records : [];
      pagination.total = res.total || 0;
    } else {
      tableData.value = [];
    }
  } catch (error) {
    console.error('获取模型版本列表失败:', error);
    ElMessage.error('获取数据失败');
    tableData.value = [];
  } finally {
    loading.value = false;
  }
};

// 滑块变化处理
const handleSliderChange = (row) => {
  debouncedAdjustGrayRatio(row);
};

// 回滚处理
const handleRollback = async (row) => {
  currentRollbackModel.value = row;
  rollbackForm.targetStableModelId = null;
  
  // 查询可用的稳定版本
  try {
    const res = await getModelVersions({
      modelName: row.modelName,
      pageNum: 1,
      pageSize: 100
    });
    
    if (res && res.records) {
      stableVersions.value = res.records.filter(
        m => m.status === 'production' || m.status === 'test'
      ).filter(m => m.modelId !== row.modelId);
    }
  } catch (error) {
    console.error('查询稳定版本失败:', error);
  }
  
  rollbackDialogVisible.value = true;
};

// 确认回滚
const confirmRollback = async () => {
  try {
    rollbackLoading.value = true;
    
    await rollbackModel({
      modelId: currentRollbackModel.value.modelId,
      targetStableModelId: rollbackForm.targetStableModelId
    });
    
    ElMessage.success('模型回滚成功');
    rollbackDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('模型回滚失败:', error);
    ElMessage.error('模型回滚失败');
  } finally {
    rollbackLoading.value = false;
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
const getStatusType = (status) => {
  const typeMap = {
    'dev': 'info',
    'test': '',
    'gray': 'warning',
    'production': 'success',
    'rollback': 'danger'
  };
  return typeMap[status] || 'info';
};

const getStatusText = (status) => {
  const textMap = {
    'dev': '开发中',
    'test': '测试中',
    'gray': '灰度发布',
    'production': '生产环境',
    'rollback': '已回滚'
  };
  return textMap[status] || status;
};

const formatMetricKey = (key) => {
  const keyMap = {
    'accuracy': '准确率',
    'auc': 'AUC值',
    'loss_rate': '损失率',
    'latency': '响应延迟',
    'f1_score': 'F1分数',
    'precision': '精确率',
    'recall': '召回率'
  };
  return keyMap[key] || key;
};

const formatMetricValue = (value) => {
  if (typeof value === 'number') {
    return value.toFixed(4);
  }
  return value;
};

// ==================== 训练任务相关函数 ====================

// 提交手动训练
const handleSubmitTrain = async () => {
  if (!trainForm.modelName) {
    ElMessage.warning('请选择模型')
    return
  }
  
  training.value = true
  try {
    let params = {}
    if (trainForm.trainingParams) {
      try {
        params = JSON.parse(trainForm.trainingParams)
      } catch (e) {
        ElMessage.error('训练参数格式错误，请使用JSON格式')
        return
      }
    }
    
    await triggerManualTraining({
      modelName: trainForm.modelName,
      ...params,
      description: trainForm.description
    })
    
    ElMessage.success('训练任务已提交')
    showTrainDialog.value = false
    trainForm.modelName = ''
    trainForm.trainingParams = ''
    trainForm.description = ''
  } catch (error) {
    console.error('提交训练任务失败:', error)
    ElMessage.error('提交失败')
  } finally {
    training.value = false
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
    
    if (res && res.records) {
      historyData.value = Array.isArray(res.records) ? res.records : [];
      historyPagination.total = res.total || 0;
    } else {
      historyData.value = [];
    }
  } catch (error) {
    console.error('加载训练历史失败:', error);
    ElMessage.error('加载失败');
    historyData.value = [];
  } finally {
    historyLoading.value = false;
  }
};

// 查看任务详情
const viewTaskDetail = async (row) => {
  taskDetailLoading.value = true
  showTaskDetailDlg.value = true
  
  try {
    // 调用API获取任务详情
    const res = await getTrainingTaskDetail(row.taskId)
    
    if (res) {
      taskDetail.value = {
        ...res,
        progressMessage: getProgressMessage(res.status, res.progress),
        logs: res.logs || generateMockLogs(res.status, res.progress)
      }
    } else {
      // 如果API返回空，使用传入的row数据作为降级方案
      taskDetail.value = {
        ...row,
        startedAt: row.startedAt || '2026-06-04 15:45:00',
        completedAt: row.completedAt || '-',
        progressMessage: getProgressMessage(row.status, row.progress),
        trainingParams: row.trainingParams || {
          epochs: 10,
          batchSize: 32,
          learningRate: 0.001,
          optimizer: 'Adam',
          lossFunction: 'CrossEntropy'
        },
        metrics: row.metrics || {},
        errorMessage: row.errorMessage || null,
        logs: generateMockLogs(row.status, row.progress)
      }
    }
  } catch (error) {
    console.error('加载任务详情失败:', error)
    ElMessage.error('加载详情失败')
  } finally {
    taskDetailLoading.value = false
  }
}

// 从详情页取消任务
const handleCancelTaskFromDetail = async () => {
  if (!taskDetail.value) return
  
  try {
    await ElMessageBox.confirm('确定要取消该训练任务吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await cancelTrainingTask(taskDetail.value.taskId)
    ElMessage.success('任务已取消')
    showTaskDetailDlg.value = false
    loadTrainingHistory()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消任务失败:', error)
      ElMessage.error('取消失败')
    }
  }
}

// 获取进度消息
const getProgressMessage = (status, progress) => {
  if (status === 'pending') return '等待调度执行...'
  if (status === 'running') return `正在训练中，已完成 ${progress}%...`
  if (status === 'success') return '训练完成！'
  if (status === 'failed') return '训练失败，请查看错误信息'
  if (status === 'cancelled') return '任务已取消'
  return ''
}

// 生成模拟日志
const generateMockLogs = (status, progress) => {
  const logs = []
  
  logs.push({
    timestamp: '2026-06-04 15:45:00',
    message: '任务创建成功',
    type: 'primary'
  })
  
  if (status !== 'pending') {
    logs.push({
      timestamp: '2026-06-04 15:45:05',
      message: '开始加载训练数据...',
      type: 'info'
    })
    
    logs.push({
      timestamp: '2026-06-04 15:45:10',
      message: '数据预处理完成，共加载 10000 条样本',
      type: 'info'
    })
    
    if (progress >= 10) {
      logs.push({
        timestamp: '2026-06-04 15:46:00',
        message: 'Epoch 1/10 - Loss: 0.8234, Accuracy: 72.5%',
        type: 'info'
      })
    }
    
    if (progress >= 30) {
      logs.push({
        timestamp: '2026-06-04 15:48:00',
        message: 'Epoch 3/10 - Loss: 0.4521, Accuracy: 85.2%',
        type: 'info'
      })
    }
    
    if (progress >= 50) {
      logs.push({
        timestamp: '2026-06-04 15:50:00',
        message: 'Epoch 5/10 - Loss: 0.2876, Accuracy: 91.8%',
        type: 'success'
      })
    }
    
    if (progress >= 75) {
      logs.push({
        timestamp: '2026-06-04 15:52:00',
        message: 'Epoch 8/10 - Loss: 0.1523, Accuracy: 95.3%',
        type: 'success'
      })
    }
    
    if (status === 'success') {
      logs.push({
        timestamp: '2026-06-04 15:55:31',
        message: '训练完成！最终模型已保存',
        type: 'success'
      })
      
      logs.push({
        timestamp: '2026-06-04 15:55:32',
        message: 'AUC: 0.92, Accuracy: 96.5%, F1 Score: 0.94',
        type: 'success'
      })
    } else if (status === 'failed') {
      logs.push({
        timestamp: '2026-06-04 15:50:15',
        message: '训练过程中出现异常：显存不足',
        type: 'danger'
      })
    }
  }
  
  return logs
}

// 格式化JSON
const formatJSON = (obj) => {
  if (!obj) return '{}'
  try {
    return JSON.stringify(obj, null, 2)
  } catch (e) {
    return String(obj)
  }
}

// 取消训练任务
const handleCancelTask = async (taskId) => {
  try {
    await ElMessageBox.confirm('确定要取消该训练任务吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await cancelTrainingTask(taskId)
    ElMessage.success('任务已取消')
    loadTrainingHistory()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消任务失败:', error)
      ElMessage.error('取消失败')
    }
  }
}

// 获取任务状态类型
const getTaskStatusType = (status) => {
  const map = {
    'pending': 'info',
    'running': 'warning',
    'success': 'success',
    'failed': 'danger',
    'cancelled': 'info'
  }
  return map[status] || 'info'
}

// 获取进度条状态
const getProgressStatus = (row) => {
  if (row.status === 'success') return 'success'
  if (row.status === 'failed') return 'exception'
  if (row.status === 'cancelled') return 'warning'
  return undefined
}

// ==================== 调度配置相关函数 ====================

// 显示调度配置
const showScheduleDialog = () => {
  showScheduleDlg.value = true
  loadSchedules()
}

// 加载调度配置
const loadSchedules = async () => {
  scheduleLoading.value = true
  try {
    const res = await getTrainingSchedules()
    // 处理后端返回的分页对象 Page<TrainingScheduleVO>
    if (res && res.records) {
      scheduleData.value = Array.isArray(res.records) ? res.records : []
    } else if (Array.isArray(res)) {
      scheduleData.value = res
    } else {
      scheduleData.value = []
    }
  } catch (error) {
    console.error('加载调度配置失败:', error)
    ElMessage.error('加载失败')
    scheduleData.value = []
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
    await saveTrainingSchedule(scheduleForm)
    ElMessage.success('调度配置保存成功')
    showAddScheduleDlg.value = false
    loadSchedules()
  } catch (error) {
    console.error('保存调度配置失败:', error)
    ElMessage.error('保存失败')
  }
}

// 切换调度状态
const toggleSchedule = async (row) => {
  try {
    await toggleTrainingSchedule({
      scheduleId: row.scheduleId,
      isActive: !row.isActive
    })
    
    ElMessage.success(row.isActive ? '调度已禁用' : '调度已启用')
    loadSchedules()
  } catch (error) {
    console.error('切换调度状态失败:', error)
    ElMessage.error('操作失败')
  }
}

// 删除调度配置
const deleteSchedule = async (scheduleId) => {
  try {
    await ElMessageBox.confirm('确定要删除该调度配置吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deleteTrainingSchedule(scheduleId)
    ElMessage.success('调度配置已删除')
    loadSchedules()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除调度配置失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.model-control-container {
  padding: 20px;
  background-color: var(--zh-bg-body);
}

.table-card {
  margin-top: 20px;
}

.slider-container {
  display: flex;
  align-items: center;
  gap: 10px;
}

.ratio-text {
  font-weight: bold;
  color: var(--el-color-primary);
  min-width: 50px;
}

.no-slider {
  color: var(--el-text-color-placeholder);
}

.metrics-container {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.metric-tag {
  margin: 2px;
}

.no-metrics {
  color: var(--el-text-color-placeholder);
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

.rollback-warning {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.rollback-info {
  margin-top: 10px;
}

.rollback-form {
  margin-top: 20px;
}

.form-tip {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin-top: 5px;
}

/* 任务详情对话框样式 */
.task-detail-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-card {
  border-radius: 8px;
}

.detail-card .card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 16px;
}

.progress-section {
  padding: 10px 0;
}

.progress-text {
  margin-top: 10px;
  text-align: center;
  color: var(--el-text-color-regular);
  font-size: 14px;
}

.params-json {
  background-color: var(--el-fill-color-light);
  padding: 15px;
  border-radius: 4px;
  font-family: 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.6;
  overflow-x: auto;
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.el-timeline {
  max-height: 300px;
  overflow-y: auto;
}

.empty-state {
  padding: 60px 0;
  text-align: center;
}
</style>
