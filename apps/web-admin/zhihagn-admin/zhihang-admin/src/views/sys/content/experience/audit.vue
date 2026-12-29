<template>
  <div class="experience-audit-container">
    <!-- 搜索表单 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="审核状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 140px">
            <el-option label="待审核" value="pending" />
            <el-option label="已通过" value="approved" />
            <el-option label="已拒绝" value="rejected" />
            <el-option label="已下架" value="offline" />
          </el-select>
        </el-form-item>
        <el-form-item label="面试企业">
          <el-input
            v-model="searchForm.companyName"
            placeholder="请输入企业名称"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="职位类别">
          <el-input
            v-model="searchForm.jobCategory"
            placeholder="请输入职位类别"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="标题关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="请输入标题关键词"
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="是否精华">
          <el-select v-model="searchForm.isEssence" placeholder="请选择" clearable style="width: 120px">
            <el-option label="是" :value="true" />
            <el-option label="否" :value="false" />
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

    <!-- 数据表格 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>面经社区合规审核</span>
          <el-badge :value="pendingCount" :hidden="pendingCount === 0" class="badge">
            <span class="header-title">待审核队列</span>
          </el-badge>
        </div>
      </template>

      <el-table
        :data="tableData"
        v-loading="loading"
        border
        stripe
        style="width: 100%"
      >
        <el-table-column prop="postId" label="面经ID" width="100" align="center" />
        <el-table-column prop="title" label="标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="userName" label="作者" width="120" align="center" />
        <el-table-column prop="companyName" label="面试企业" width="150" align="center" />
        <el-table-column prop="jobCategory" label="职位类别" width="140" align="center" />
        <el-table-column prop="views" label="浏览量" width="100" align="center" />
        <el-table-column prop="likes" label="点赞数" width="100" align="center" />
        <el-table-column prop="collects" label="收藏数" width="100" align="center" />
        <el-table-column label="状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" effect="light">
              {{ getStatusText(row.status) }}
            </el-tag>
            <el-tag v-if="row.isEssence" type="warning" size="small" style="margin-left: 5px">
              精华
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="提交时间" width="180" align="center" />
        <el-table-column label="操作" width="280" fixed="right" align="center">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              @click="handleView(row)"
            >
              查看详情
            </el-button>
            <template v-if="row.status === 'pending'">
              <el-button
                size="small"
                type="success"
                @click="handleApprove(row)"
                v-auth="'sys:experience:action'"
              >
                通过
              </el-button>
              <el-button
                size="small"
                type="warning"
                @click="handleReject(row)"
                v-auth="'sys:experience:action'"
              >
                拒绝
              </el-button>
            </template>
            <template v-if="row.status === 'approved'">
              <el-button
                v-if="!row.isEssence"
                size="small"
                type="warning"
                @click="handleSetEssence(row)"
                v-auth="'sys:experience:action'"
              >
                精华置顶
              </el-button>
              <el-button
                v-else
                size="small"
                type="info"
                @click="handleCancelEssence(row)"
                v-auth="'sys:experience:action'"
              >
                取消精华
              </el-button>
              <el-button
                size="small"
                type="danger"
                @click="handleOffline(row)"
                v-auth="'sys:experience:action'"
              >
                下架
              </el-button>
            </template>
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

    <!-- 面经详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="currentExperience.title || '面经详情'"
      width="900px"
      :close-on-click-modal="false"
    >
      <div class="detail-container" v-loading="detailLoading">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="面经ID">
            {{ currentExperience.postId }}
          </el-descriptions-item>
          <el-descriptions-item label="作者">
            {{ currentExperience.userName }}
          </el-descriptions-item>
          <el-descriptions-item label="面试企业">
            {{ currentExperience.companyName || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="职位类别">
            {{ currentExperience.jobCategory || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="浏览量">
            {{ currentExperience.views || 0 }}
          </el-descriptions-item>
          <el-descriptions-item label="点赞数">
            {{ currentExperience.likes || 0 }}
          </el-descriptions-item>
          <el-descriptions-item label="收藏数">
            {{ currentExperience.collects || 0 }}
          </el-descriptions-item>
          <el-descriptions-item label="审核状态">
            <el-tag :type="getStatusType(currentExperience.status)">
              {{ getStatusText(currentExperience.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="是否精华">
            <el-tag v-if="currentExperience.isEssence" type="warning">精华</el-tag>
            <el-tag v-else type="info">普通</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="提交时间">
            {{ currentExperience.createdAt }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">面经摘要</el-divider>
        <div class="summary-content">
          {{ currentExperience.summary || '暂无摘要' }}
        </div>

        <el-divider content-position="left">面经内容</el-divider>
        <div class="content-preview">
          <el-scrollbar max-height="400px">
            <div class="content-text" v-html="formatContent(currentExperience.content)"></div>
          </el-scrollbar>
        </div>

        <el-divider content-position="left">审核历史</el-divider>
        <el-timeline v-if="currentExperience.auditHistory && currentExperience.auditHistory.length > 0">
          <el-timeline-item
            v-for="(item, index) in currentExperience.auditHistory"
            :key="index"
            :timestamp="item.time"
            placement="top"
          >
            <el-card>
              <p><strong>操作：</strong>{{ item.action }}</p>
              <p v-if="item.operator"><strong>操作人：</strong>{{ item.operator }}</p>
              <p v-if="item.reason"><strong>原因：</strong>{{ item.reason }}</p>
            </el-card>
          </el-timeline-item>
        </el-timeline>
        <el-empty v-else description="暂无审核历史" :image-size="80" />
      </div>

      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button
          v-if="currentExperience.status === 'pending'"
          type="success"
          @click="handleApproveFromDetail"
          v-auth="'sys:experience:action'"
        >
          审核通过
        </el-button>
      </template>
    </el-dialog>

    <!-- 拒绝原因对话框 -->
    <el-dialog
      v-model="rejectDialogVisible"
      title="拒绝面经"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="rejectForm" label-width="100px">
        <el-form-item label="拒绝原因" required>
          <el-input
            v-model="rejectForm.reason"
            type="textarea"
            :rows="4"
            placeholder="请输入拒绝原因，将通知用户"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="rejectDialogVisible = false">取消</el-button>
        <el-button type="warning" :loading="rejectLoading" @click="confirmReject">
          确认拒绝
        </el-button>
      </template>
    </el-dialog>

    <!-- 精华置顶设置对话框 -->
    <el-dialog
      v-model="essenceDialogVisible"
      title="设置精华置顶"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="essenceForm" label-width="120px">
        <el-form-item label="置顶时长">
          <el-select v-model="essenceForm.duration" placeholder="请选择置顶时长" style="width: 100%">
            <el-option label="3天" :value="3" />
            <el-option label="7天" :value="7" />
            <el-option label="15天" :value="15" />
            <el-option label="30天" :value="30" />
            <el-option label="永久" :value="999" />
          </el-select>
        </el-form-item>
        <el-form-item label="推荐语">
          <el-input
            v-model="essenceForm.recommendReason"
            type="textarea"
            :rows="3"
            placeholder="请输入推荐语（选填）"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="essenceDialogVisible = false">取消</el-button>
        <el-button type="warning" :loading="essenceLoading" @click="confirmSetEssence">
          确认设置
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Search, Refresh } from '@element-plus/icons-vue';
import {
  getExperienceList,
  getExperienceDetail,
  approveExperience,
  rejectExperience,
  deleteExperience,
  setEssence,
  cancelEssence
} from '@/api/experience';

// 搜索表单
const searchForm = reactive({
  status: '',
  companyName: '',
  jobCategory: '',
  keyword: '',
  isEssence: null
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const pendingCount = ref(0);

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 详情对话框
const detailDialogVisible = ref(false);
const detailLoading = ref(false);
const currentExperience = ref({});

// 拒绝对话框
const rejectDialogVisible = ref(false);
const rejectLoading = ref(false);
const rejectForm = reactive({
  reason: ''
});
const currentRejectId = ref(null);

// 精华设置对话框
const essenceDialogVisible = ref(false);
const essenceLoading = ref(false);
const essenceForm = reactive({
  duration: 7,
  recommendReason: ''
});
const currentEssenceId = ref(null);

// 获取表格数据
const fetchData = async () => {
  loading.value = true;
  try {
    const params = {
      ...searchForm,
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize
    };

    // 过滤空值
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null || params[key] === undefined) {
        delete params[key];
      }
    });

    const res = await getExperienceList(params);

    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;

      // 统计待审核数量
      if (pagination.pageNum === 1) {
        pendingCount.value = res.records.filter(item => item.status === 'pending').length;
      }
    }
  } catch (error) {
    console.error('获取面经列表失败:', error);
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
  searchForm.status = '';
  searchForm.companyName = '';
  searchForm.jobCategory = '';
  searchForm.keyword = '';
  searchForm.isEssence = null;
  handleSearch();
};

// 查看详情
const handleView = async (row) => {
  detailLoading.value = true;
  detailDialogVisible.value = true;

  try {
    const res = await getExperienceDetail(row.postId);
    if (res) {
      currentExperience.value = res;
    }
  } catch (error) {
    console.error('获取面经详情失败:', error);
    ElMessage.error('获取详情失败');
  } finally {
    detailLoading.value = false;
  }
};

// 审核通过
const handleApprove = (row) => {
  ElMessageBox.confirm(
    `确定要通过面经 "${row.title}" 吗？`,
    '审核通过确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    }
  ).then(async () => {
    try {
      await approveExperience(row.postId);
      ElMessage.success('审核通过');
      fetchData();
    } catch (error) {
      console.error('审核失败:', error);
      ElMessage.error('审核失败');
    }
  }).catch(() => {});
};

// 从详情页审核通过
const handleApproveFromDetail = async () => {
  try {
    await approveExperience(currentExperience.value.postId);
    ElMessage.success('审核通过');
    detailDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('审核失败:', error);
    ElMessage.error('审核失败');
  }
};

// 拒绝面经
const handleReject = (row) => {
  currentRejectId.value = row.postId;
  rejectForm.reason = '';
  rejectDialogVisible.value = true;
};

// 确认拒绝
const confirmReject = async () => {
  if (!rejectForm.reason.trim()) {
    ElMessage.warning('请输入拒绝原因');
    return;
  }

  rejectLoading.value = true;
  try {
    await rejectExperience(currentRejectId.value, rejectForm.reason);
    ElMessage.success('已拒绝该面经');
    rejectDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('拒绝失败:', error);
    ElMessage.error('拒绝失败');
  } finally {
    rejectLoading.value = false;
  }
};

// 设置精华置顶
const handleSetEssence = (row) => {
  currentEssenceId.value = row.postId;
  essenceForm.duration = 7;
  essenceForm.recommendReason = '';
  essenceDialogVisible.value = true;
};

// 确认设置精华
const confirmSetEssence = async () => {
  essenceLoading.value = true;
  try {
    await setEssence(currentEssenceId.value, essenceForm);
    ElMessage.success('已设置为精华置顶');
    essenceDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('设置精华失败:', error);
    ElMessage.error('设置精华失败');
  } finally {
    essenceLoading.value = false;
  }
};

// 取消精华
const handleCancelEssence = (row) => {
  ElMessageBox.confirm(
    `确定要取消面经 "${row.title}" 的精华置顶吗？`,
    '取消精华确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await cancelEssence(row.postId);
      ElMessage.success('已取消精华置顶');
      fetchData();
    } catch (error) {
      console.error('取消精华失败:', error);
      ElMessage.error('取消精华失败');
    }
  }).catch(() => {});
};

// 下架面经
const handleOffline = (row) => {
  ElMessageBox.confirm(
    `确定要下架面经 "${row.title}" 吗？下架后用户将无法查看。`,
    '下架确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteExperience(row.postId);
      ElMessage.success('面经已下架');
      fetchData();
    } catch (error) {
      console.error('下架失败:', error);
      ElMessage.error('下架失败');
    }
  }).catch(() => {});
};

// 工具函数
const getStatusType = (status) => {
  const map = {
    pending: 'warning',
    approved: 'success',
    rejected: 'danger',
    offline: 'info'
  };
  return map[status] || 'info';
};

const getStatusText = (status) => {
  const map = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝',
    offline: '已下架'
  };
  return map[status] || status;
};

const formatContent = (content) => {
  if (!content) return '';
  // 简单的格式化，将换行符转换为 <br>
  return content.replace(/\n/g, '<br>');
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.experience-audit-container {
  padding: 20px;
  background-color: var(--zh-bg-body);
}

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

.header-title {
  margin-left: 10px;
}

.badge {
  margin-right: 20px;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

.detail-container {
  max-height: 70vh;
  overflow-y: auto;
}

.summary-content {
  padding: 15px;
  background-color: var(--el-fill-color-light);
  border-radius: 4px;
  line-height: 1.8;
}

.content-preview {
  margin-top: 10px;
}

.content-text {
  line-height: 2;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.el-timeline {
  margin-top: 15px;
}
</style>
