<template>
  <div class="market-monitor-container">
    <!-- 数据统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
              <el-icon :size="32"><WarningFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.todayBlockCount || 0 }}</div>
              <div class="stat-label">今日拦截次数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
              <el-icon :size="32"><CircleCloseFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.currentHighRiskIPCount || 0 }}</div>
              <div class="stat-label">当前高危 IP 数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
              <el-icon :size="32"><UserFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ statistics.maliciousAccountCount || 0 }}</div>
              <div class="stat-label">恶意刷屏账号数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 实时状态控制条 -->
    <el-card class="control-card" shadow="hover">
      <div class="control-header">
        <div class="control-left">
          <span class="control-label">自动刷新</span>
          <el-switch
            v-model="autoRefresh"
            @change="handleAutoRefreshChange"
            inline-prompt
            active-text="开启"
            inactive-text="关闭"
            style="--el-switch-on-color: #13ce66; --el-switch-off-color: #dcdfe6;"
          />
          <span v-if="autoRefresh" class="refresh-hint">（每 10 秒自动刷新）</span>
        </div>
        
        <div class="control-right">
          <el-radio-group v-model="severityFilter" @change="handleSeverityChange" size="default">
            <el-radio-button value="">全部级别</el-radio-button>
            <el-radio-button value="P0">
              <el-icon><CircleCloseFilled /></el-icon> 致命 P0
            </el-radio-button>
            <el-radio-button value="P1">
              <el-icon><WarningFilled /></el-icon> 高危 P1
            </el-radio-button>
            <el-radio-button value="P2">
              <el-icon><InfoFilled /></el-icon> 中危 P2
            </el-radio-button>
          </el-radio-group>
        </div>
      </div>
    </el-card>

    <!-- 核心预警表格区 -->
    <el-card class="table-card" shadow="hover">
      <template #header>
        <div class="table-header">
          <el-tabs v-model="statusFilter" @tab-click="handleStatusChange">
            <el-tab-pane name="active">
              <template #label>
                <span>
                  <el-badge :value="activeCount" :hidden="activeCount === 0" type="danger">
                    未处理
                  </el-badge>
                </span>
              </template>
            </el-tab-pane>
            <el-tab-pane label="已拦截" name="resolved"></el-tab-pane>
            <el-tab-pane label="已忽略" name="acknowledged"></el-tab-pane>
          </el-tabs>
          
          <div class="batch-actions">
            <el-button
              type="danger"
              :disabled="selectedAlerts.length === 0"
              @click="handleBatchBlock"
            >
              <el-icon><CircleCloseFilled /></el-icon>
              一键批量断流/封禁（{{ selectedAlerts.length }}）
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        :data="tableData"
        v-loading="loading"
        border
        stripe
        @selection-change="handleSelectionChange"
        :row-class-name="getRowClassName"
        style="width: 100%"
      >
        <el-table-column type="selection" width="55" align="center" />
        
        <el-table-column label="预警ID" prop="alertId" align="center" width="120" />
        
        <el-table-column label="预警级别" align="center" width="120">
          <template #default="scope">
            <el-tag
              :type="getSeverityType(scope.row.level)"
              effect="dark"
              size="large"
              :class="{ 'p0-flash': scope.row.level === 'P0' }"
            >
              {{ scope.row.level }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="触发时间" align="center" width="180">
          <template #default="scope">
            {{ formatTime(scope.row.createdAt) }}
          </template>
        </el-table-column>
        
        <el-table-column label="预警来源" min-width="200">
          <template #default="scope">
            <div class="subject-info">
              <el-tag size="small" type="info">
                {{ scope.row.source || '-' }}
              </el-tag>
              <span class="subject-name">{{ scope.row.message || '-' }}</span>
            </div>
          </template>
        </el-table-column>

        <el-table-column label="监管目标" width="180">
          <template #default="scope">
            <div class="target-cell">
              <strong>{{ getSubjectTypeName(scope.row.targetType) }}</strong>
              <span>{{ scope.row.targetIp || (scope.row.targetUserId ? `用户 ${scope.row.targetUserId}` : '-') }}</span>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column label="违规规则" min-width="250" show-overflow-tooltip>
          <template #default="scope">
            <div class="rule-info">
              <el-icon v-if="scope.row.level === 'P0'" class="rule-icon" color="#f56c6c"><CircleCloseFilled /></el-icon>
              <el-icon v-else-if="scope.row.level === 'P1'" class="rule-icon" color="#e6a23c"><WarningFilled /></el-icon>
              <el-icon v-else class="rule-icon" color="#909399"><InfoFilled /></el-icon>
              <span>{{ scope.row.ruleName || scope.row.source }}</span>
            </div>
            <div class="rule-detail" v-if="scope.row.message">{{ scope.row.message }}</div>
          </template>
        </el-table-column>
        
        <el-table-column label="当前状态" align="center" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="light">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="操作" align="center" width="280" fixed="right">
          <template #default="scope">
            <!-- 未处理状态的预警显示完整操作 -->
            <template v-if="scope.row.status === 'active'">
              <el-button
                type="danger"
                size="small"
                @click="handleImmediateBlock(scope.row)"
              >
                立即断流
              </el-button>
              <el-button
                type="info"
                size="small"
                @click="handleMarkFalsePositive(scope.row)"
              >
                标记误报
              </el-button>
            </template>
            
            <!-- 已拦截状态显示撤销操作 -->
            <template v-else-if="scope.row.status === 'resolved'">
              <el-button
                type="warning"
                size="small"
                @click="handleRevokeBlock(scope.row)"
              >
                撤销封禁
              </el-button>
            </template>
            
            <!-- 所有状态都显示详情 -->
            <el-button
              type="primary"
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

    <!-- 预警详情抽屉 -->
    <el-drawer
      v-model="detailDrawerVisible"
      title="预警详情 - 证据链展示"
      size="60%"
      destroy-on-close
    >
      <div v-loading="detailLoading" class="drawer-content">
        <template v-if="currentAlert">
          <!-- 基本信息 -->
          <el-card shadow="never" class="info-card">
            <template #header>
              <div class="card-header">
                <span>📋 预警基本信息</span>
                <el-tag :type="getSeverityType(currentAlert.level)" effect="dark">
                  {{ getSeverityText(currentAlert.level) }}
                </el-tag>
              </div>
            </template>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="预警ID">{{ currentAlert.alertId }}</el-descriptions-item>
              <el-descriptions-item label="预警级别">
                <el-tag :type="getSeverityType(currentAlert.level)">
                  {{ getSeverityText(currentAlert.level) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="预警来源">{{ currentAlert.source || '行为监控' }}</el-descriptions-item>
              <el-descriptions-item label="监管目标">
                {{ getSubjectTypeName(currentAlert.targetType) }} / {{ currentAlert.targetIp || (currentAlert.targetUserId ? `用户 ${currentAlert.targetUserId}` : '-') }}
              </el-descriptions-item>
              <el-descriptions-item label="当前状态">
                <el-tag :type="getStatusType(currentAlert.status)">
                  {{ getStatusText(currentAlert.status) }}
                </el-tag>
              </el-descriptions-item>
              <el-descriptions-item label="创建时间" :span="2">{{ formatTime(currentAlert.createdAt) }}</el-descriptions-item>
              <el-descriptions-item label="预警内容" :span="2">
                <el-alert
                  :title="currentAlert.message"
                  type="warning"
                  show-icon
                  :closable="false"
                />
              </el-descriptions-item>
            </el-descriptions>
          </el-card>

          <!-- 证据链信息 -->
          <el-card shadow="never" class="info-card" style="margin-top: 16px;">
            <template #header>
              <span>🔍 违规证据链</span>
            </template>
            <div class="evidence-box">
              <el-timeline>
                <el-timeline-item
                  timestamp="触发规则"
                  placement="top"
                  type="danger"
                >
                  <el-card>
                    <p><strong>规则名称：</strong>{{ currentAlert.source || '高频发布检测' }}</p>
                    <p><strong>触发条件：</strong>短时间内连续发布超过阈值</p>
                    <p><strong>触发时间：</strong>{{ formatTime(currentAlert.createdAt) }}</p>
                  </el-card>
                </el-timeline-item>
                <el-timeline-item
                  timestamp="系统判定"
                  placement="top"
                  type="warning"
                >
                  <el-card>
                    <p><strong>判定结果：</strong>疑似恶意刷屏/异常操作</p>
                    <p><strong>风险等级：</strong>{{ getSeverityText(currentAlert.level) }}</p>
                    <p><strong>建议措施：</strong>立即断流并人工审核</p>
                  </el-card>
                </el-timeline-item>
                <el-timeline-item
                  v-if="currentAlert.handlerName"
                  timestamp="处理记录"
                  placement="top"
                  type="success"
                >
                  <el-card>
                    <p><strong>处理人：</strong>{{ currentAlert.handlerName }}</p>
                    <p><strong>处理时间：</strong>{{ formatTime(currentAlert.resolvedAt) }}</p>
                    <p><strong>处理备注：</strong>{{ currentAlert.resolveNote || '已确认并处理' }}</p>
                  </el-card>
                </el-timeline-item>
              </el-timeline>
            </div>
          </el-card>

          <!-- 操作建议 -->
          <el-card shadow="never" class="info-card" style="margin-top: 16px;">
            <template #header>
              <span>💡 处理建议</span>
            </template>
            <el-alert
              title="推荐操作流程"
              type="info"
              :closable="false"
              show-icon
            >
              <ol>
                <li>查看该主体的历史行为记录，确认是否为首次违规</li>
                <li>如果是误报，点击【标记误报】解除限制</li>
                <li>如果确认为恶意行为，点击【立即断流】封禁账号</li>
                <li>对于P0/P1级别预警，建议在5分钟内完成处理</li>
              </ol>
            </el-alert>
          </el-card>
        </template>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import {
  WarningFilled,
  UserFilled,
  CircleCloseFilled,
  InfoFilled
} from '@element-plus/icons-vue';
import {
  getMonitorAlertList,
  getMonitorStatistics,
  batchBlockAlerts,
  immediateBlockAlert,
  markAsFalsePositive,
  revokeBlockAlert,
  getAlertDetail
} from '@/api/monitor';

// 统计数据
const statistics = reactive({
  todayBlockCount: 0,
  currentHighRiskIPCount: 0,
  maliciousAccountCount: 0
});

// 自动刷新控制
const autoRefresh = ref(false);
let refreshTimer = null;

// 筛选条件
const severityFilter = ref('');
const statusFilter = ref('active');
const activeCount = ref(0);

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const selectedAlerts = ref([]);

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 详情抽屉
const detailDrawerVisible = ref(false);
const detailLoading = ref(false);
const currentAlert = ref(null);

// 获取统计数据
const fetchStatistics = async () => {
  try {
    const res = await getMonitorStatistics();
    if (res) {
      Object.assign(statistics, res);
    }
  } catch (error) {
    console.error('获取统计数据失败:', error);
  }
};

// 获取预警列表
const fetchAlertList = async () => {
  loading.value = true;
  try {
    const params = {
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize,
      status: statusFilter.value,
      level: severityFilter.value || undefined
    };

    const res = await getMonitorAlertList(params);
    
    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
      
      // 更新未处理数量
      if (statusFilter.value === 'active') {
        activeCount.value = res.total || 0;
      }
    } else {
      ElMessage.error('获取预警列表失败');
    }
  } catch (error) {
    console.error('获取预警列表失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    loading.value = false;
  }
};

// 自动刷新控制
const handleAutoRefreshChange = (val) => {
  if (val) {
    refreshTimer = setInterval(() => {
      fetchAlertList();
      fetchStatistics();
    }, 10000);
  } else {
    if (refreshTimer) {
      clearInterval(refreshTimer);
      refreshTimer = null;
    }
  }
};

// 预警级别筛选
const handleSeverityChange = () => {
  pagination.pageNum = 1;
  fetchAlertList();
};

// 状态筛选切换
const handleStatusChange = () => {
  pagination.pageNum = 1;
  fetchAlertList();
};

// 多选
const handleSelectionChange = (selection) => {
  selectedAlerts.value = selection;
};

// 批量断流
const handleBatchBlock = async () => {
  if (selectedAlerts.value.length === 0) {
    ElMessage.warning('请至少选择一条预警');
    return;
  }

  try {
    await ElMessageBox.confirm(
      `确定要对选中的 ${selectedAlerts.value.length} 个预警执行批量断流/封禁吗？此操作将立即生效！`,
      '高危操作确认',
      {
        confirmButtonText: '确认断流',
        cancelButtonText: '取消',
        type: 'warning'
      }
    );

    const alertIds = selectedAlerts.value.map(item => item.alertId);
    const userIds = selectedAlerts.value.map(item => item.targetUserId).filter(Boolean);
    await batchBlockAlerts({
      alertIds,
      userIds: userIds.length ? [...new Set(userIds)] : undefined,
      action: 'block',
      reason: '管理员批量断流操作'
    });

    ElMessage.success('批量断流操作成功');
    fetchAlertList();
    fetchStatistics();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('批量断流失败:', error);
      ElMessage.error('批量断流操作失败');
    }
  }
};

// 立即断流
const handleImmediateBlock = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要对预警 ${row.alertId} 执行立即断流吗？`,
      '高危操作确认',
      {
        confirmButtonText: '确认断流',
        cancelButtonText: '取消',
        type: 'warning'
      }
    );

    await immediateBlockAlert({
      alertId: row.alertId,
      userId: row.targetUserId,
      reason: '管理员立即断流操作'
    });

    ElMessage.success('立即断流操作成功');
    fetchAlertList();
    fetchStatistics();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('立即断流失败:', error);
      ElMessage.error('立即断流操作失败');
    }
  }
};

// 标记误报
const handleMarkFalsePositive = async (row) => {
  try {
    const { value: reason } = await ElMessageBox.prompt(
      '请输入标记为误报的原因说明',
      '标记误报',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        inputPattern: /.+/,
        inputErrorMessage: '请输入原因'
      }
    );

    await markAsFalsePositive({
      alertId: row.alertId,
      reason: reason
    });

    ElMessage.success('已标记为误报');
    fetchAlertList();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('标记误报失败:', error);
      ElMessage.error('标记误报失败');
    }
  }
};

// 撤销封禁
const handleRevokeBlock = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要撤销对预警 ${row.alertId} 的封禁吗？这将解除对该主体的限制。`,
      '撤销封禁确认',
      {
        confirmButtonText: '确认撤销',
        cancelButtonText: '取消',
        type: 'warning'
      }
    );

    await revokeBlockAlert({
      alertId: row.alertId,
      userId: row.targetUserId,
      reason: '管理员撤销封禁操作'
    });
    
    ElMessage.success('已撤销封禁，预警已重新打开');
    statusFilter.value = 'active';
    fetchAlertList();
    fetchStatistics();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('撤销封禁失败:', error);
      ElMessage.error('撤销封禁操作失败');
    }
  }
};

// 查看详情
const handleViewDetail = async (row) => {
  detailDrawerVisible.value = true;
  detailLoading.value = true;
  
  try {
    const res = await getAlertDetail(row.alertId);
    if (res) {
      currentAlert.value = res;
    } else {
      ElMessage.error('获取预警详情失败');
    }
  } catch (error) {
    console.error('获取预警详情失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    detailLoading.value = false;
  }
};

// 获取行类名
const getRowClassName = ({ row }) => {
  if (row.level === 'P0') {
    return 'p0-row';
  }
  return '';
};

// 预警级别标签类型
const getSeverityType = (severity) => {
  const map = {
    P0: 'danger',
    P1: 'warning',
    P2: 'info'
  };
  return map[severity] || 'info';
};

// 预警级别文本
const getSeverityText = (severity) => {
  const map = {
    P0: '致命',
    P1: '高危',
    P2: '中危'
  };
  return map[severity] || severity;
};

// 涉事主体类型标签
const getSubjectTypeTag = (type) => {
  const map = {
    company: '',
    hr: 'success',
    ip: 'warning'
  };
  return map[type] || 'info';
};

// 涉事主体类型名称
const getSubjectTypeName = (type) => {
  const map = {
    company: '企业',
    hr: 'HR账号',
    ip: 'IP地址'
  };
  return map[type] || type;
};

// 状态标签类型
const getStatusType = (status) => {
  const map = {
    active: 'danger',
    resolved: 'success',
    acknowledged: 'info'
  };
  return map[status] || 'info';
};

// 状态文本
const getStatusText = (status) => {
  const map = {
    active: '未处理',
    resolved: '已拦截',
    acknowledged: '已忽略'
  };
  return map[status] || status;
};

// 格式化时间
const formatTime = (time) => {
  if (!time) return '-';
  const date = new Date(time);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hour = String(date.getHours()).padStart(2, '0');
  const minute = String(date.getMinutes()).padStart(2, '0');
  const second = String(date.getSeconds()).padStart(2, '0');
  return `${year}-${month}-${day} ${hour}:${minute}:${second}`;
};

// 分页
const handleSizeChange = (val) => {
  pagination.pageSize = val;
  fetchAlertList();
};

const handleCurrentChange = (val) => {
  pagination.pageNum = val;
  fetchAlertList();
};

// 生命周期
onMounted(() => {
  fetchStatistics();
  fetchAlertList();
});

onBeforeUnmount(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer);
    refreshTimer = null;
  }
});
</script>

<style scoped lang="scss">
.market-monitor-container {
  padding: 20px;
  background-color: var(--zh-bg-body, #f5f7fa);
}

// 统计卡片
.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  :deep(.el-card__body) {
    padding: 20px;
  }
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 20px;
}

.stat-icon {
  width: 64px;
  height: 64px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--zh-text-primary, #303133);
  line-height: 1;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: var(--zh-text-secondary, #909399);
}

// 控制条
.control-card {
  margin-bottom: 20px;
}

.control-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.control-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.control-label {
  font-weight: 500;
  font-size: 15px;
  color: var(--zh-text-primary, #303133);
}

.refresh-hint {
  font-size: 12px;
  color: var(--zh-text-secondary, #909399);
}

// 表格区
.table-card {
  :deep(.el-card__header) {
    padding: 0;
    border-bottom: 1px solid var(--zh-border-color, #e4e7ed);
  }
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
}

.batch-actions {
  flex-shrink: 0;
}

// 主体信息
.subject-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.subject-name {
  font-weight: 500;
  color: var(--zh-text-primary, #303133);
}

.subject-ip {
  font-size: 12px;
  color: var(--zh-text-secondary, #909399);
  font-family: monospace;
}

.target-cell {
  display: grid;
  gap: 4px;

  strong {
    font-size: 13px;
    color: var(--zh-text-primary, #303133);
  }

  span {
    font-size: 12px;
    color: var(--zh-text-secondary, #909399);
  }
}

// 规则信息
.rule-info {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}

.rule-icon {
  flex-shrink: 0;
}

.rule-detail {
  font-size: 12px;
  color: var(--zh-text-secondary, #909399);
  margin-top: 4px;
}

// 分页
.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

// P0 级别闪烁动画
.p0-flash {
  animation: p0-flash 1.5s ease-in-out infinite;
}

@keyframes p0-flash {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

// P0 行样式
:deep(.el-table__row.p0-row) {
  background-color: rgba(245, 108, 108, 0.05);
  
  &:hover {
    background-color: rgba(245, 108, 108, 0.1) !important;
  }
}

// 详情抽屉样式
.drawer-content {
  padding: 0 16px;
  
  .info-card {
    :deep(.el-card__header) {
      padding: 16px 20px;
      border-bottom: 1px solid var(--el-border-color-lighter);
      
      .card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-weight: 600;
        font-size: 16px;
      }
    }
    
    :deep(.el-card__body) {
      padding: 20px;
    }
  }
  
  .evidence-box {
    :deep(.el-timeline-item__timestamp) {
      color: var(--el-text-color-regular);
      font-size: 13px;
    }
    
    :deep(.el-card) {
      background-color: var(--el-fill-color-lighter);
      border: none;
      
      p {
        margin: 8px 0;
        font-size: 14px;
        
        strong {
          color: var(--el-text-color-primary);
          margin-right: 8px;
        }
      }
    }
  }
}
</style>
