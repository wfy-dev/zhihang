<template>
  <div class="audit-container">
    <!-- 搜索表单 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="操作人">
          <el-input
            v-model="searchForm.operatorName"
            placeholder="请输入操作人姓名"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="操作类型">
          <el-select v-model="searchForm.action" placeholder="请选择操作类型" clearable style="width: 180px">
            <el-option
              v-for="item in operationTypes"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="所属模块">
          <el-select v-model="searchForm.module" placeholder="请选择模块" clearable style="width: 160px">
            <el-option
              v-for="item in modules"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="目标对象">
          <el-input
            v-model="searchForm.targetType"
            placeholder="如：company/user/job"
            clearable
            style="width: 140px"
          />
        </el-form-item>
        <el-form-item label="执行结果">
          <el-select v-model="searchForm.result" placeholder="请选择" clearable style="width: 120px">
            <el-option label="成功" value="success" />
            <el-option label="失败" value="failure" />
          </el-select>
        </el-form-item>
        <el-form-item label="IP地址">
          <el-input
            v-model="searchForm.ipAddress"
            placeholder="请输入IP地址"
            clearable
            style="width: 150px"
          />
        </el-form-item>
        <el-form-item label="操作时间">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            style="width: 240px"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">
            <el-icon><Search /></el-icon>
            查询
          </el-button>
          <el-button @click="handleReset">
            <el-icon><Refresh /></el-icon>
            重置
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 数据表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>🔒 操作日志全量审计</span>
          <div class="header-actions">
            <el-badge :value="sensitiveCount" :hidden="sensitiveCount === 0" class="badge">
              <span class="header-title">敏感操作监控</span>
            </el-badge>
            <el-button type="success" size="small" @click="handleExport" :loading="exportLoading">
              <el-icon><Download /></el-icon>
              导出日志
            </el-button>
          </div>
        </div>
      </template>

      <el-table
        :data="tableData"
        v-loading="loading"
        border
        stripe
        style="width: 100%"
      >
        <el-table-column prop="logId" label="日志ID" width="100" align="center" />
        <el-table-column prop="operatorName" label="操作人" width="120" align="center" show-overflow-tooltip />
        <el-table-column prop="action" label="操作类型" width="160" align="center">
          <template #default="{ row }">
            <el-tag :type="getActionTag(row.action)" size="small">
              {{ getActionText(row.action) }}
            </el-tag>
            <el-tag v-if="isSensitiveAction(row.action)" type="danger" size="small" style="margin-left: 5px">
              敏感
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="module" label="所属模块" width="120" align="center">
          <template #default="{ row }">
            {{ getModuleText(row.module) }}
          </template>
        </el-table-column>
        <el-table-column label="目标对象" width="150" align="center">
          <template #default="{ row }">
            <span v-if="row.targetType && row.targetId">
              {{ row.targetType }} #{{ row.targetId }}
            </span>
            <span v-else style="color: #909399">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="details" label="操作详情" min-width="250" show-overflow-tooltip>
          <template #default="{ row }">
            {{ formatDetails(row.details) }}
          </template>
        </el-table-column>
        <el-table-column prop="ipAddress" label="IP地址" width="140" align="center" />
        <el-table-column prop="createdAt" label="操作时间" width="180" align="center" />
        <el-table-column label="操作" width="100" fixed="right" align="center">
          <template #default="{ row }">
            <el-button link type="primary" @click="handleViewDetail(row)">
              详情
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
        @size-change="fetchData"
        @current-change="fetchData"
        class="pagination"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="操作日志详情" width="700px">
      <el-descriptions :column="1" border v-if="currentLog">
        <el-descriptions-item label="日志ID">{{ currentLog.logId }}</el-descriptions-item>
        <el-descriptions-item label="操作人ID">{{ currentLog.operatorId }}</el-descriptions-item>
        <el-descriptions-item label="操作人姓名">{{ currentLog.operatorName }}</el-descriptions-item>
        <el-descriptions-item label="操作类型">
          <el-tag :type="getActionTag(currentLog.action)">
            {{ getActionText(currentLog.action) }}
          </el-tag>
          <el-tag v-if="isSensitiveAction(currentLog.action)" type="danger" style="margin-left: 5px">
            敏感操作
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="所属模块">{{ getModuleText(currentLog.module) }}</el-descriptions-item>
        <el-descriptions-item label="目标类型">{{ currentLog.targetType || '-' }}</el-descriptions-item>
        <el-descriptions-item label="目标ID">{{ currentLog.targetId || '-' }}</el-descriptions-item>
        <el-descriptions-item label="操作详情">
          <pre class="json-content">{{ formatJson(currentLog.details) }}</pre>
        </el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ currentLog.ipAddress }}</el-descriptions-item>
        <el-descriptions-item label="操作时间">{{ currentLog.createdAt }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue';
import { Search, Refresh, Download } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import {
  getOperationLogList,
  getOperationLogDetail,
  exportOperationLogs,
  getOperationTypes,
  getModules
} from '@/api/operationLog';

// 搜索表单
const searchForm = reactive({
  operatorName: '',
  action: '',
  module: '',
  targetType: '',
  result: '',
  ipAddress: '',
  dateRange: []
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const exportLoading = ref(false);

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 详情对话框
const detailVisible = ref(false);
const currentLog = ref(null);

// 操作类型列表
const operationTypes = ref([
  { label: '调整企业信用分', value: 'adjust_company_credit' },
  { label: '冻结/解封账号', value: 'freeze_user' },
  { label: '强制下架岗位', value: 'force_offline_job' },
  { label: '手动调分', value: 'manual_adjust_score' },
  { label: '审核通过', value: 'audit_approve' },
  { label: '审核拒绝', value: 'audit_reject' },
  { label: '删除数据', value: 'delete_data' },
  { label: '权限变更', value: 'change_permission' },
  { label: '系统配置修改', value: 'update_system_config' }
]);

// 模块列表
const modules = ref([
  { label: '企业管理', value: 'company' },
  { label: '求职者管理', value: 'seeker' },
  { label: '岗位管理', value: 'job' },
  { label: '面经管理', value: 'experience' },
  { label: '系统设置', value: 'system' },
  { label: '权限管理', value: 'permission' }
]);

// 计算敏感操作数量
const sensitiveCount = computed(() => {
  return tableData.value.filter(item => isSensitiveAction(item.action)).length;
});

// 获取数据
const fetchData = async () => {
  loading.value = true;
  try {
    const params = {
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize,
      operatorName: searchForm.operatorName || undefined,
      action: searchForm.action || undefined,
      module: searchForm.module || undefined,
      targetType: searchForm.targetType || undefined,
      result: searchForm.result || undefined,
      ipAddress: searchForm.ipAddress || undefined,
      startDate: searchForm.dateRange?.[0] || undefined,
      endDate: searchForm.dateRange?.[1] || undefined
    };

    // 过滤空值
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null || params[key] === undefined) {
        delete params[key];
      }
    });

    const res = await getOperationLogList(params);

    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
    }
  } catch (error) {
    console.error('获取操作日志失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    loading.value = false;
  }
};

// 搜索
const handleSearch = () => {
  pagination.pageNum = 1;
  fetchData();
};

// 重置
const handleReset = () => {
  searchForm.operatorName = '';
  searchForm.action = '';
  searchForm.module = '';
  searchForm.targetType = '';
  searchForm.result = '';
  searchForm.ipAddress = '';
  searchForm.dateRange = [];
  handleSearch();
};

// 查看详情
const handleViewDetail = async (row) => {
  try {
    const res = await getOperationLogDetail(row.logId);
    if (res) {
      currentLog.value = res;
      detailVisible.value = true;
    }
  } catch (error) {
    console.error('获取日志详情失败:', error);
    ElMessage.error('获取详情失败');
  }
};

// 导出日志
const handleExport = async () => {
  exportLoading.value = true;
  try {
    const params = {
      operatorName: searchForm.operatorName || undefined,
      action: searchForm.action || undefined,
      module: searchForm.module || undefined,
      startDate: searchForm.dateRange?.[0] || undefined,
      endDate: searchForm.dateRange?.[1] || undefined
    };

    const blob = await exportOperationLogs(params);
    
    // 创建下载链接
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `操作日志_${new Date().getTime()}.xlsx`;
    link.click();
    window.URL.revokeObjectURL(url);
    
    ElMessage.success('导出成功');
  } catch (error) {
    console.error('导出失败:', error);
    ElMessage.error('导出失败');
  } finally {
    exportLoading.value = false;
  }
};

// 判断是否为敏感操作
const isSensitiveAction = (action) => {
  const sensitiveActions = [
    'adjust_company_credit',
    'freeze_user',
    'force_offline_job',
    'manual_adjust_score',
    'delete_data',
    'change_permission'
  ];
  return sensitiveActions.includes(action);
};

// 工具函数
const getActionTag = (action) => {
  if (isSensitiveAction(action)) return 'danger';
  const map = {
    'audit_approve': 'success',
    'audit_reject': 'warning'
  };
  return map[action] || 'info';
};

const getActionText = (action) => {
  const map = {
    'adjust_company_credit': '调整企业信用分',
    'freeze_user': '冻结/解封账号',
    'force_offline_job': '强制下架岗位',
    'manual_adjust_score': '手动调分',
    'audit_approve': '审核通过',
    'audit_reject': '审核拒绝',
    'delete_data': '删除数据',
    'change_permission': '权限变更',
    'update_system_config': '系统配置修改'
  };
  return map[action] || action;
};

const getModuleText = (module) => {
  const map = {
    'company': '企业管理',
    'seeker': '求职者管理',
    'job': '岗位管理',
    'experience': '面经管理',
    'system': '系统设置',
    'permission': '权限管理'
  };
  return map[module] || module;
};

const formatDetails = (details) => {
  if (!details) return '-';
  if (typeof details === 'string') {
    try {
      const obj = JSON.parse(details);
      return JSON.stringify(obj);
    } catch (e) {
      return details;
    }
  }
  return JSON.stringify(details);
};

const formatJson = (jsonStr) => {
  if (!jsonStr) return '-';
  try {
    if (typeof jsonStr === 'string') {
      return JSON.stringify(JSON.parse(jsonStr), null, 2);
    }
    return JSON.stringify(jsonStr, null, 2);
  } catch (e) {
    return jsonStr;
  }
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped lang="scss">
.audit-container {
  padding: 20px;
  background-color: var(--zh-bg-body);

  .search-card {
    margin-bottom: 20px;
  }

  .table-card {
    margin-top: 0;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: 500;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 20px;
  }

  .badge {
    margin-right: 10px;
  }

  .header-title {
    margin-left: 10px;
  }

  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
  }

  .json-content {
    margin: 0;
    white-space: pre-wrap;
    word-wrap: break-word;
    font-family: 'Courier New', monospace;
    font-size: 12px;
    max-height: 200px;
    overflow-y: auto;
  }
}
</style>
