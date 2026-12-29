<template>
  <div class="app-container">
    <!-- 筛选区域 -->
    <el-card class="filter-container" shadow="never">
      <div class="filter-header">
        <i class="el-icon-search"></i>
        <span>筛选搜索</span>
        <el-button style="float: right" type="primary" @click="handleSearch" size="small">
          查询结果
        </el-button>
        <el-button style="float: right; margin-right: 15px" @click="handleReset" size="small">
          重置
        </el-button>
      </div>
      <el-form :model="listQuery" inline size="small" label-width="140px" class="filter-form">
        <el-form-item label="企业名称：">
          <el-input v-model="listQuery.companyName" placeholder="支持模糊搜索"></el-input>
        </el-form-item>
        <el-form-item label="岗位名称：">
          <el-input v-model="listQuery.jobTitle" placeholder="支持模糊搜索"></el-input>
        </el-form-item>
        <el-form-item label="职位类别：">
          <el-select v-model="listQuery.category" placeholder="请选择" clearable>
            <el-option label="Java" value="java"></el-option>
            <el-option label="前端" value="frontend"></el-option>
            <el-option label="销售" value="sales"></el-option>
            <el-option label="兼职" value="part-time"></el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="薪资异常波动：">
          <el-select v-model="listQuery.salaryAnomaly" placeholder="请选择" clearable>
            <el-option label="高薪低要求风险岗" value="high_risk"></el-option>
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 状态页签 -->
    <el-tabs v-model="activeTab" @tab-click="handleTabClick" class="status-tabs">
      <el-tab-pane label="待审核" name="pending"></el-tab-pane>
      <el-tab-pane label="已上架" name="published"></el-tab-pane>
      <el-tab-pane label="已被迫下架" name="banned"></el-tab-pane>
    </el-tabs>

    <!-- 表格区域 -->
    <div class="table-container">
      <el-table :data="list" v-loading="listLoading" border style="width: 100%">
        <el-table-column label="岗位ID" prop="jobId" align="center" width="100"></el-table-column>
        <el-table-column label="所属企业" prop="companyName" align="center" min-width="150"></el-table-column>
        <el-table-column label="岗位名称" align="center" min-width="180">
          <template #default="scope">
            <span v-html="highlightKeywords(scope.row.jobTitle)"></span>
          </template>
        </el-table-column>
        <el-table-column label="工作城市" prop="city" align="center" width="100"></el-table-column>
        <el-table-column label="薪资范围" align="center" width="150">
          <template #default="scope">{{ scope.row.salaryMin }}k - {{ scope.row.salaryMax }}k</template>
        </el-table-column>
        <el-table-column label="被举报次数" prop="complaintCount" align="center" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.complaintCount > 10 ? 'danger' : (scope.row.complaintCount > 5 ? 'warning' : 'info')">
              {{ scope.row.complaintCount }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="当前状态" align="center" width="120">
          <template #default="scope">
            <el-tag :type="statusTagType(scope.row.status)">{{ formatStatus(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" align="center" width="170">
          <template #default="scope">{{ formatTime(scope.row.publishTime) }}</template>
        </el-table-column>
        <el-table-column label="操作" align="center" width="280" fixed="right">
          <template #default="scope">
            <el-button size="small" @click="handleViewDetails(scope.row.jobId)">查看合规详情</el-button>

            <!-- 待审核状态显示 通过/驳回 -->
            <template v-if="scope.row.status === 'pending'">
              <el-button
                type="success"
                size="small"
                v-auth="'sys:job:audit'"
                @click="handleApprove(scope.row.jobId)"
              >
                通过
              </el-button>
              <el-button
                type="danger"
                size="small"
                v-auth="'sys:job:audit'"
                @click="handleReject(scope.row)"
              >
                驳回
              </el-button>
            </template>

            <!-- 已上架状态显示 强制下架 -->
            <el-button
              v-if="scope.row.status === 'published'"
              type="danger"
              size="small"
              v-auth="'sys:job:ban'"
              @click="handleForceTakedown(scope.row)"
            >
              强制下架
            </el-button>

            <el-button
              v-if="scope.row.status === 'banned'"
              type="warning"
              size="small"
              @click="handleViewPunishment(scope.row.jobId)"
            >
              查看处罚追溯
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination-container">
        <el-pagination
          v-model:current-page="listQuery.pageNum"
          v-model:page-size="listQuery.pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>

    <!-- 强制下架对话框 -->
    <el-dialog title="强制下架岗位" v-model="dialogVisible" width="500px">
      <el-form :model="takedownForm" label-width="120px">
        <el-form-item label="岗位名称：">
          <span>{{ takedownForm.jobTitle }}</span>
        </el-form-item>
        <el-form-item label="所属企业：">
          <span>{{ takedownForm.companyName }}</span>
        </el-form-item>
        <el-form-item label="违规类型：">
          <el-radio-group v-model="takedownForm.violationType">
            <el-radio value="false_recruitment">虚假招聘</el-radio>
            <el-radio value="loan_fraud">涉嫌套路贷</el-radio>
            <el-radio value="salary_fraud">薪资欺诈</el-radio>
            <el-radio value="spam">刷屏灌水</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="下架原因：">
          <el-input
            type="textarea"
            :rows="4"
            v-model="takedownForm.banReason"
            placeholder="请填写详细的下架依据与整改要求"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="confirmTakedown">确 定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 审核驳回对话框 -->
    <el-dialog title="驳回岗位发布" v-model="rejectDialogVisible" width="500px">
      <el-form :model="rejectForm" label-width="120px">
        <el-form-item label="岗位名称：">
          <span>{{ rejectForm.jobTitle }}</span>
        </el-form-item>
        <el-form-item label="驳回原因：">
          <el-input
            type="textarea"
            :rows="4"
            v-model="rejectForm.rejectReason"
            placeholder="请填写驳回原因或要求修改的建议"
          ></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="rejectDialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="confirmReject">确 定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 抽屉组件 -->
    <job-audit-drawer v-model:visible="drawerVisible" :job-id="selectedJobId"></job-audit-drawer>
    
    <!-- 处罚历史对话框 -->
    <el-dialog title="下架处罚历史" v-model="historyDialogVisible" width="700px">
      <el-table :data="banHistoryList" border style="width: 100%">
        <el-table-column label="操作人ID" prop="operatorId" align="center" width="120"></el-table-column>
        <el-table-column label="违规类型" align="center" width="150">
          <template #default="scope">
            <el-tag type="danger">{{ getViolationTypeName(scope.row.violationType) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="下架原因" prop="banReason" min-width="200" show-overflow-tooltip></el-table-column>
        <el-table-column label="处罚时间" align="center" width="180">
          <template #default="scope">{{ formatTime(scope.row.createdAt) }}</template>
        </el-table-column>
      </el-table>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="historyDialogVisible = false">关 闭</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import JobAuditDrawer from './components/JobAuditDrawer.vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { getJobRegulateList, banJob, getJobBanHistory, approveJob, rejectJob } from '@/api/job';

const listQuery = reactive({
  pageNum: 1,
  pageSize: 20,
  companyName: '',
  jobTitle: '',
  status: '',
  salaryMin: undefined,
  salaryMax: undefined,
  city: '',
  sortBy: 'complaint_count',
  sortOrder: 'desc'
});

const activeTab = ref('pending'); // 默认显示待审核
const list = ref([]);
const total = ref(0);
const listLoading = ref(false);
const dialogVisible = ref(false);
const rejectDialogVisible = ref(false);
const drawerVisible = ref(false);
const historyDialogVisible = ref(false);
const selectedJobId = ref(null);
const banHistoryList = ref([]);

const takedownForm = reactive({
  jobId: null,
  jobTitle: '',
  companyName: '',
  violationType: '',
  banReason: '',
});

const rejectForm = reactive({
  jobId: null,
  jobTitle: '',
  rejectReason: '',
});

// 获取数据
const fetchData = async () => {
  listLoading.value = true;
  try {
    const params = {
      ...listQuery,
      status: activeTab.value === 'all' ? '' : activeTab.value
    };

    console.log('=== 岗位列表查询调试信息 ===');
    console.log('当前激活的标签页 (activeTab):', activeTab.value);
    console.log('发送给后端的 status 参数:', params.status);
    console.log('完整查询参数:', JSON.stringify(params, null, 2));

    const res = await getJobRegulateList(params);

    console.log('后端返回的数据:', res);
    if (res && res.records) {
      console.log('岗位列表数量:', res.records.length);
      console.log('第一条数据的 status:', res.records[0]?.status);
      console.log('所有数据的 status 分布:', res.records.map(item => item.status).reduce((acc, s) => { acc[s] = (acc[s] || 0) + 1; return acc; }, {}));
      list.value = res.records;
      total.value = res.total || 0;
    } else {
      ElMessage.error('获取数据失败');
    }
  } catch (error) {
    console.error('获取岗位列表失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    listLoading.value = false;
  }
};

onMounted(fetchData);

const handleSearch = () => {
  listQuery.pageNum = 1;
  fetchData();
};

const handleReset = () => {
  Object.assign(listQuery, {
    pageNum: 1,
    companyName: '',
    jobTitle: '',
    status: '',
    salaryMin: undefined,
    salaryMax: undefined,
    city: ''
  });
  fetchData();
};

const handleTabClick = () => {
  listQuery.pageNum = 1;
  fetchData();
};

const handleSizeChange = (val) => {
  listQuery.pageSize = val;
  fetchData();
};

const handleCurrentChange = (val) => {
  listQuery.pageNum = val;
  fetchData();
};

const highlightKeywords = (text) => {
  if (!text) return '';
  const keywords = ['刷单', '兼职日结', '无门槛贷', '套路贷'];
  const regex = new RegExp(keywords.join('|'), 'g');
  return text.replace(regex, (match) => `<strong style="color: red;">${match}</strong>`);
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

const statusTagType = (status) => {
  if (status === 'published') return 'success';
  if (status === 'pending') return 'warning';
  if (status === 'banned') return 'danger';
  if (status === 'rejected') return 'info';
  return 'info';
};

const formatStatus = (status) => {
  if (status === 'published') return '已上架';
  if (status === 'pending') return '待审核';
  if (status === 'banned') return '已被迫下架';
  if (status === 'rejected') return '已驳回';
  return '未知';
};

const handleViewDetails = (id) => {
  selectedJobId.value = id;
  drawerVisible.value = true;
};

// 审核通过
const handleApprove = (jobId) => {
  ElMessageBox.confirm('确认审核通过该岗位发布申请？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await approveJob(jobId);
      ElMessage.success('审核通过成功');
      fetchData();
    } catch (error) {
      console.error('审核通过失败:', error);
      ElMessage.error('审核操作失败');
    }
  }).catch(() => {});
};

// 审核驳回准备
const handleReject = (row) => {
  Object.assign(rejectForm, {
    jobId: row.jobId,
    jobTitle: row.jobTitle,
    rejectReason: '',
  });
  rejectDialogVisible.value = true;
};

// 确认审核驳回
const confirmReject = async () => {
  if (!rejectForm.rejectReason) {
    ElMessage.warning('请填写驳回原因');
    return;
  }

  try {
    await rejectJob({
      jobId: rejectForm.jobId,
      rejectReason: rejectForm.rejectReason
    });

    ElMessage.success('驳回成功');
    rejectDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('驳回失败:', error);
    ElMessage.error('驳回操作失败');
  }
};

const handleForceTakedown = (row) => {
  Object.assign(takedownForm, {
    jobId: row.jobId,
    jobTitle: row.jobTitle,
    companyName: row.companyName,
    violationType: '',
    banReason: '',
  });
  dialogVisible.value = true;
};

const confirmTakedown = async () => {
  if (!takedownForm.violationType || !takedownForm.banReason) {
    ElMessage.warning('请填写完整信息');
    return;
  }
  
  try {
    await banJob({
      jobId: takedownForm.jobId,
      violationType: takedownForm.violationType,
      banReason: takedownForm.banReason
    });
    
    ElMessage.success('下架成功，已通知HR并扣除企业信用分15分');
    dialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('下架失败:', error);
    ElMessage.error('下架失败');
  }
};

const handleViewPunishment = async (jobId) => {
  try {
    const res = await getJobBanHistory(jobId);
    
    if (res && Array.isArray(res)) {
      banHistoryList.value = res;
      selectedJobId.value = jobId;
      historyDialogVisible.value = true;
    } else {
      ElMessage.error('获取处罚历史失败');
    }
  } catch (error) {
    console.error('获取处罚历史失败:', error);
    ElMessage.error('获取处罚历史失败');
  }
};

const getViolationTypeName = (type) => {
  const map = {
    'false_recruitment': '虚假招聘',
    'loan_fraud': '涉嫌套路贷',
    'salary_fraud': '薪资欺诈',
    'spam': '刷屏灌水'
  };
  return map[type] || type;
};
</script>

<style scoped>
.filter-container {
  margin-bottom: 20px;
}
.filter-header {
  margin-bottom: 15px;
  font-weight: 500;
}
.filter-form {
  margin-top: 15px;
}
.status-tabs {
  margin-bottom: 20px;
}
.table-container {
  margin-bottom: 20px;
}
.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>