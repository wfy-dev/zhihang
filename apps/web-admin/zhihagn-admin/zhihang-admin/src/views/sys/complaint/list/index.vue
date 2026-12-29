<template>
  <div class="complaint-arbitration-container">
    <!-- 多维检索与过滤区 -->
    <el-card class="search-card" shadow="hover">
      <div class="filter-header">
        <span class="filter-title">客诉争议工单检索</span>
      </div>
      
      <!-- 状态页签 -->
      <el-tabs v-model="activeTab" @tab-click="handleTabClick" class="status-tabs">
        <el-tab-pane name="pending">
          <template #label>
            <span>
              <el-badge :value="pendingCount" :hidden="pendingCount === 0" type="danger">
                待处理
              </el-badge>
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="处理中" name="processing"></el-tab-pane>
        <el-tab-pane label="已裁决" name="resolved"></el-tab-pane>
        <el-tab-pane label="已驳回" name="rejected"></el-tab-pane>
      </el-tabs>
      
      <!-- 筛选表单 -->
      <el-form :model="searchForm" inline class="filter-form">
        <el-form-item label="投诉对象类型">
          <el-select v-model="searchForm.targetType" placeholder="请选择" clearable style="width: 160px">
            <el-option label="企业" value="company"></el-option>
            <el-option label="岗位" value="job"></el-option>
            <el-option label="求职者" value="seeker"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="提交时间">
          <el-date-picker
            v-model="searchForm.dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
            style="width: 240px"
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

    <!-- 核心工单表格 -->
    <el-card class="table-card" shadow="hover">
      <el-table 
        :data="tableData" 
        v-loading="loading" 
        border
        stripe
        style="width: 100%"
      >
        <el-table-column label="客诉单号" prop="complaintId" align="center" width="120"></el-table-column>
        <el-table-column label="举报人" align="center" width="120">
          <template #default="scope">
            <span>{{ desensitizeName(scope.row.complainantName) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="被举报对象" min-width="180">
          <template #default="scope">
            <div class="target-info">
              <el-tag size="small" :type="getTargetTypeTag(scope.row.targetType)">
                {{ getTargetTypeName(scope.row.targetType) }}
              </el-tag>
              <span class="target-name">{{ scope.row.targetName }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="投诉原因概要" min-width="200" show-overflow-tooltip>
          <template #default="scope">
            {{ scope.row.reason || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" align="center" width="120">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)" effect="light">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="提交时间" align="center" width="170">
          <template #default="scope">
            {{ formatTime(scope.row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" width="150" fixed="right">
          <template #default="scope">
            <el-button 
              type="primary" 
              size="small"
              v-auth="'sys:complaint:verdict'"
              @click="handleArbitrate(scope.row)"
            >
              审阅与裁决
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

    <!-- 证据审阅与仲裁抽屉 -->
    <complaint-arbitration-drawer
      v-model="drawerVisible"
      :complaint-id="selectedComplaintId"
      @refresh="fetchData"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { Search, Refresh } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import ComplaintArbitrationDrawer from '@/views/market/complaint/components/ComplaintArbitrationDrawer.vue';
import { getComplaintList } from '@/api/complaint';

// 状态页签
const activeTab = ref('pending');
const pendingCount = ref(0);

// 搜索表单
const searchForm = reactive({
  targetType: '',
  dateRange: []
});

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);

// 抽屉
const drawerVisible = ref(false);
const selectedComplaintId = ref(null);

// 获取数据
const fetchData = async () => {
  loading.value = true;
  try {
    const params = {
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize,
      status: activeTab.value,
      targetType: searchForm.targetType || undefined
    };
    
    // 处理时间范围
    if (searchForm.dateRange && searchForm.dateRange.length === 2) {
      params.startTime = searchForm.dateRange[0] + ' 00:00:00';
      params.endTime = searchForm.dateRange[1] + ' 23:59:59';
    }
    
    const res = await getComplaintList(params);
    
    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
      
      // 更新待处理数量
      if (activeTab.value === 'pending') {
        pendingCount.value = res.total || 0;
      }
    } else {
      ElMessage.error('获取数据失败');
    }
  } catch (error) {
    console.error('获取客诉列表失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchData();
});

// 页签切换
const handleTabClick = () => {
  pagination.pageNum = 1;
  fetchData();
};

// 搜索
const handleSearch = () => {
  pagination.pageNum = 1;
  fetchData();
};

// 重置
const handleReset = () => {
  searchForm.targetType = '';
  searchForm.dateRange = [];
  handleSearch();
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

// 审阅与裁决
const handleArbitrate = (row) => {
  selectedComplaintId.value = row.complaintId;
  drawerVisible.value = true;
};

// 工具函数
const desensitizeName = (name) => {
  if (!name || name.length < 2) return '*';
  return name.charAt(0) + '*'.repeat(name.length - 1);
};

const getTargetTypeName = (type) => {
  const map = {
    company: '企业',
    job: '岗位',
    seeker: '求职者'
  };
  return map[type] || type;
};

const getTargetTypeTag = (type) => {
  const map = {
    company: '',
    job: 'success',
    seeker: 'warning'
  };
  return map[type] || 'info';
};

const getStatusType = (status) => {
  const map = {
    pending: 'danger',
    processing: 'warning',
    resolved: 'success',
    rejected: 'info'
  };
  return map[status] || 'info';
};

const getStatusText = (status) => {
  const map = {
    pending: '待处理',
    processing: '处理中',
    resolved: '已裁决',
    rejected: '已驳回'
  };
  return map[status] || status;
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
</script>

<style scoped lang="scss">
.complaint-arbitration-container {
  padding: 20px;
  background-color: var(--zh-bg-body, #f5f7fa);
}

.search-card {
  margin-bottom: 20px;
}

.filter-header {
  margin-bottom: 15px;
}

.filter-title {
  font-weight: 500;
  font-size: 16px;
  color: var(--zh-text-primary, #303133);
}

.status-tabs {
  margin-bottom: 20px;
}

.filter-form {
  margin-top: 15px;
}

.table-card {
  margin-bottom: 20px;
}

.target-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.target-name {
  font-weight: 500;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>