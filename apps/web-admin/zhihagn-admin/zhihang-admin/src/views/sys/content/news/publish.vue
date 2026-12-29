<template>
  <div class="news-publish-container">
    <!-- 搜索表单 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="资讯分类">
          <el-select v-model="searchForm.category" placeholder="请选择分类" clearable style="width: 160px">
            <el-option label="行业趋势" value="industry_trend" />
            <el-option label="薪资报告" value="salary_report" />
            <el-option label="招聘会通知" value="job_fair" />
            <el-option label="政策解读" value="policy" />
            <el-option label="求职技巧" value="tips" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="发布状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 140px">
            <el-option label="草稿" value="draft" />
            <el-option label="待发布" value="scheduled" />
            <el-option label="已发布" value="published" />
            <el-option label="已下架" value="offline" />
          </el-select>
        </el-form-item>
        <el-form-item label="标题关键词">
          <el-input
            v-model="searchForm.keyword"
            placeholder="请输入标题关键词"
            clearable
            @keyup.enter="handleSearch"
          />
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
          <span>行业动态与资讯发布</span>
          <el-button type="primary" size="small" @click="handleAdd" >
            <el-icon><Plus /></el-icon>
            发布资讯
          </el-button>
        </div>
      </template>

      <el-table
        :data="tableData"
        v-loading="loading"
        class="zh-premium-table"
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="announcementId" label="资讯ID" width="100" align="center" />
        <el-table-column prop="title" label="标题" min-width="250" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" width="120" align="center">
          <template #default="{ row }">
            {{ getCategoryText(row.category) }}
          </template>
        </el-table-column>
        <el-table-column prop="publisherName" label="作者" width="120" align="center" />
        <el-table-column prop="targetRole" label="推送对象" width="120" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="getTargetType(row.targetRole)">
              {{ getTargetText(row.targetRole) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" effect="light">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publishTime" label="发布时间" width="180" align="center">
          <template #default="{ row }">
            {{ row.publishTime || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180" align="center" />
        <el-table-column label="操作" width="320" fixed="right" align="center">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              @click="handleEdit(row)"
              
            >
              编辑
            </el-button>
            <template v-if="row.status === 'draft' || row.status === 'scheduled'">
              <el-button
                size="small"
                type="success"
                @click="handlePublish(row)"
                
              >
                立即发布
              </el-button>
              <el-button
                size="small"
                type="warning"
                @click="handleSchedule(row)"
                
              >
                定时发布
              </el-button>
            </template>
            <template v-if="row.status === 'published'">
              <el-button
                size="small"
                type="info"
                @click="handleOffline(row)"
                
              >
                下架
              </el-button>
              <el-button
                size="small"
                type="primary"
                @click="handlePush(row)"
                
              >
                推送
              </el-button>
            </template>
            <el-button
              size="small"
              type="danger"
              @click="handleDelete(row)"
              
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 批量操作栏 -->
      <div v-if="selectedIds.length > 0" class="batch-actions">
        <el-alert
          :title="`已选择 ${selectedIds.length} 项`"
          type="info"
          :closable="false"
        />
        <el-button
          type="primary"
          size="small"
          @click="handleBatchPush"
          
        >
          批量推送至求职者
        </el-button>
      </div>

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

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="900px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
        class="news-form"
      >
        <el-form-item label="资讯标题" prop="title">
          <el-input
            v-model="formData.title"
            placeholder="请输入资讯标题"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="资讯分类" prop="category">
          <el-select v-model="formData.category" placeholder="请选择分类" style="width: 100%">
            <el-option label="行业趋势" value="industry_trend" />
            <el-option label="薪资报告" value="salary_report" />
            <el-option label="招聘会通知" value="job_fair" />
            <el-option label="政策解读" value="policy" />
            <el-option label="求职技巧" value="tips" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>

        <el-form-item label="推送对象" prop="targetRole">
          <el-select v-model="formData.targetRole" placeholder="请选择推送对象" style="width: 100%">
            <el-option label="所有用户" value="all" />
            <el-option label="仅求职者" value="seeker" />
            <el-option label="仅企业HR" value="company" />
          </el-select>
        </el-form-item>

        <el-form-item label="资讯内容" prop="content">
          <el-input
            v-model="formData.content"
            type="textarea"
            :rows="12"
            placeholder="请输入资讯内容（支持 Markdown 格式）"
            maxlength="10000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="摘要">
          <el-input
            v-model="formData.summary"
            type="textarea"
            :rows="3"
            placeholder="请输入摘要（选填，不填则自动截取前100字）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          保存草稿
        </el-button>
      </template>
    </el-dialog>

    <!-- 定时发布对话框 -->
    <el-dialog
      v-model="scheduleDialogVisible"
      title="定时发布设置"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="scheduleForm" label-width="120px">
        <el-form-item label="发布时间" required>
          <el-date-picker
            v-model="scheduleForm.publishTime"
            type="datetime"
            placeholder="选择发布日期和时间"
            style="width: 100%"
            :disabled-date="disabledDate"
            :disabled-hours="disabledHours"
          />
        </el-form-item>
        <el-alert
          title="提示：定时发布后，系统将在指定时间自动发布该资讯并推送给目标用户。"
          type="info"
          :closable="false"
          show-icon
        />
      </el-form>

      <template #footer>
        <el-button @click="scheduleDialogVisible = false">取消</el-button>
        <el-button type="warning" :loading="scheduleLoading" @click="confirmSchedule">
          确认定时发布
        </el-button>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="currentNews.title || '资讯详情'"
      width="800px"
      :close-on-click-modal="false"
    >
      <div class="detail-container" v-loading="detailLoading">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="资讯ID">
            {{ currentNews.announcementId }}
          </el-descriptions-item>
          <el-descriptions-item label="分类">
            {{ getCategoryText(currentNews.category) }}
          </el-descriptions-item>
          <el-descriptions-item label="作者">
            {{ currentNews.publisherName }}
          </el-descriptions-item>
          <el-descriptions-item label="推送对象">
            {{ getTargetText(currentNews.targetRole) }}
          </el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(currentNews.status)">
              {{ getStatusText(currentNews.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="发布时间">
            {{ currentNews.publishTime || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间" :span="2">
            {{ currentNews.createdAt }}
          </el-descriptions-item>
        </el-descriptions>

        <el-divider content-position="left">资讯摘要</el-divider>
        <div class="summary-content">
          {{ currentNews.summary || '暂无摘要' }}
        </div>

        <el-divider content-position="left">资讯内容</el-divider>
        <div class="content-preview">
          <el-scrollbar max-height="400px">
            <div class="content-text" v-html="formatContent(currentNews.content)"></div>
          </el-scrollbar>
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
import { ElMessage, ElMessageBox } from 'element-plus';
import { Search, Refresh, Plus } from '@element-plus/icons-vue';
import {
  getNewsList,
  getNewsDetail,
  addNews,
  updateNews,
  deleteNews,
  publishNews,
  schedulePublish,
  offlineNews,
  batchPushToSeekers
} from '@/api/news';

// 搜索表单
const searchForm = reactive({
  category: '',
  status: '',
  keyword: ''
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const selectedIds = ref([]);

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 对话框
const dialogVisible = ref(false);
const dialogTitle = ref('');
const submitLoading = ref(false);
const formRef = ref(null);
const formData = reactive({
  announcementId: null,
  title: '',
  category: '',
  targetRole: 'all',
  content: '',
  summary: ''
});

// 表单验证规则
const formRules = {
  title: [
    { required: true, message: '请输入资讯标题', trigger: 'blur' },
    { min: 5, max: 200, message: '标题长度在 5 到 200 个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择资讯分类', trigger: 'change' }
  ],
  targetRole: [
    { required: true, message: '请选择推送对象', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入资讯内容', trigger: 'blur' },
    { min: 10, message: '内容长度不能少于 10 个字符', trigger: 'blur' }
  ]
};

// 定时发布对话框
const scheduleDialogVisible = ref(false);
const scheduleLoading = ref(false);
const scheduleForm = reactive({
  publishTime: ''
});
const currentScheduleId = ref(null);

// 详情对话框
const detailDialogVisible = ref(false);
const detailLoading = ref(false);
const currentNews = ref({});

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

    const res = await getNewsList(params);

    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
    }
  } catch (error) {
    console.error('获取资讯列表失败:', error);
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
  searchForm.category = '';
  searchForm.status = '';
  searchForm.keyword = '';
  handleSearch();
};

// 新增
const handleAdd = () => {
  dialogTitle.value = '发布新资讯';
  formData.announcementId = null;
  formData.title = '';
  formData.category = '';
  formData.targetRole = 'all';
  formData.content = '';
  formData.summary = '';
  dialogVisible.value = true;
};

// 编辑
const handleEdit = async (row) => {
  dialogTitle.value = '编辑资讯';
  try {
    const res = await getNewsDetail(row.announcementId);
    if (res) {
      formData.announcementId = res.announcementId;
      formData.title = res.title;
      formData.category = res.category;
      formData.targetRole = res.targetRole || 'all';
      formData.content = res.content;
      formData.summary = res.summary || '';
      dialogVisible.value = true;
    }
  } catch (error) {
    console.error('获取资讯详情失败:', error);
    ElMessage.error('获取详情失败');
  }
};

// 查看详情
const handleView = async (row) => {
  detailLoading.value = true;
  detailDialogVisible.value = true;

  try {
    const res = await getNewsDetail(row.announcementId);
    if (res) {
      currentNews.value = res;
    }
  } catch (error) {
    console.error('获取资讯详情失败:', error);
    ElMessage.error('获取详情失败');
  } finally {
    detailLoading.value = false;
  }
};

// 立即发布
const handlePublish = (row) => {
  ElMessageBox.confirm(
    `确定要立即发布资讯 "${row.title}" 吗？发布后将推送给目标用户。`,
    '发布确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    }
  ).then(async () => {
    try {
      await publishNews(row.announcementId);
      ElMessage.success('发布成功');
      fetchData();
    } catch (error) {
      console.error('发布失败:', error);
      ElMessage.error('发布失败');
    }
  }).catch(() => {});
};

// 定时发布
const handleSchedule = (row) => {
  currentScheduleId.value = row.announcementId;
  scheduleForm.publishTime = '';
  scheduleDialogVisible.value = true;
};

// 确认定时发布
const confirmSchedule = async () => {
  if (!scheduleForm.publishTime) {
    ElMessage.warning('请选择发布时间');
    return;
  }

  // 检查时间是否在未来
  const selectedTime = new Date(scheduleForm.publishTime).getTime();
  const now = Date.now();
  if (selectedTime <= now) {
    ElMessage.warning('请选择未来的时间');
    return;
  }

  scheduleLoading.value = true;
  try {
    const publishTimeStr = formatDateTime(scheduleForm.publishTime);
    await schedulePublish(currentScheduleId.value, publishTimeStr);
    ElMessage.success('定时发布设置成功');
    scheduleDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('定时发布设置失败:', error);
    ElMessage.error('定时发布设置失败');
  } finally {
    scheduleLoading.value = false;
  }
};

// 下架
const handleOffline = (row) => {
  ElMessageBox.confirm(
    `确定要下架资讯 "${row.title}" 吗？下架后用户将无法查看。`,
    '下架确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await offlineNews(row.announcementId);
      ElMessage.success('下架成功');
      fetchData();
    } catch (error) {
      console.error('下架失败:', error);
      ElMessage.error('下架失败');
    }
  }).catch(() => {});
};

// 推送至求职者
const handlePush = (row) => {
  ElMessageBox.confirm(
    `确定要将资讯 "${row.title}" 推送至求职者仪表盘吗？`,
    '推送确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    }
  ).then(async () => {
    try {
      await batchPushToSeekers([row.announcementId]);
      ElMessage.success('推送成功');
    } catch (error) {
      console.error('推送失败:', error);
      ElMessage.error('推送失败');
    }
  }).catch(() => {});
};

// 批量推送
const handleBatchPush = () => {
  ElMessageBox.confirm(
    `确定要将选中的 ${selectedIds.value.length} 条资讯推送至求职者仪表盘吗？`,
    '批量推送确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    }
  ).then(async () => {
    try {
      await batchPushToSeekers(selectedIds.value);
      ElMessage.success('批量推送成功');
      selectedIds.value = [];
    } catch (error) {
      console.error('批量推送失败:', error);
      ElMessage.error('批量推送失败');
    }
  }).catch(() => {});
};

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除资讯 "${row.title}" 吗？此操作不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteNews(row.announcementId);
      ElMessage.success('删除成功');
      fetchData();
    } catch (error) {
      console.error('删除失败:', error);
      ElMessage.error('删除失败');
    }
  }).catch(() => {});
};

// 选择变化
const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.announcementId);
};

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return;

  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true;
      try {
        const data = {
          title: formData.title,
          category: formData.category,
          targetRole: formData.targetRole,
          content: formData.content,
          summary: formData.summary
        };

        if (formData.announcementId) {
          // 编辑
          await updateNews(formData.announcementId, data);
          ElMessage.success('更新成功');
        } else {
          // 新增
          await addNews(data);
          ElMessage.success('保存成功');
        }

        dialogVisible.value = false;
        fetchData();
      } catch (error) {
        console.error('保存失败:', error);
        ElMessage.error('保存失败');
      } finally {
        submitLoading.value = false;
      }
    }
  });
};

// 对话框关闭后
const handleDialogClosed = () => {
  if (formRef.value) {
    formRef.value.resetFields();
  }
};

// 禁用日期（不能选择今天之前的日期）
const disabledDate = (time) => {
  return time.getTime() < Date.now() - 86400000; // 86400000 = 1天
};

// 禁用小时（可选：禁用非工作时间）
const disabledHours = () => {
  // 这里可以返回需要禁用的小时数组，例如 [0, 1, 2, 3, 4, 5] 禁用凌晨时段
  return [];
};

// 工具函数
const getStatusType = (status) => {
  const map = {
    draft: 'info',
    scheduled: 'warning',
    published: 'success',
    offline: 'danger'
  };
  return map[status] || 'info';
};

const getStatusText = (status) => {
  const map = {
    draft: '草稿',
    scheduled: '待发布',
    published: '已发布',
    offline: '已下架'
  };
  return map[status] || status;
};

const getCategoryText = (category) => {
  const map = {
    industry_trend: '行业趋势',
    salary_report: '薪资报告',
    job_fair: '招聘会通知',
    policy: '政策解读',
    tips: '求职技巧',
    other: '其他'
  };
  return map[category] || category;
};

const getTargetType = (target) => {
  const map = {
    all: '',
    seeker: 'success',
    company: 'warning'
  };
  return map[target] || 'info';
};

const getTargetText = (target) => {
  const map = {
    all: '所有用户',
    seeker: '仅求职者',
    company: '仅企业HR'
  };
  return map[target] || target;
};

const formatContent = (content) => {
  if (!content) return '';
  // 简单的格式化，将换行符转换为 <br>
  return content.replace(/\n/g, '<br>');
};

const formatDateTime = (date) => {
  const d = new Date(date);
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  const hour = String(d.getHours()).padStart(2, '0');
  const minute = String(d.getMinutes()).padStart(2, '0');
  const second = String(d.getSeconds()).padStart(2, '0');
  return `${year}-${month}-${day} ${hour}:${minute}:${second}`;
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
/* ============================================================
   💎 全局容器与玻璃态质感
============================================================ */
.news-publish-container {
  padding: 24px;
  background: linear-gradient(135deg, #f4f7fe 0%, #e9f0fc 100%);
  min-height: calc(100vh - 120px);
  animation: fade-in-up 0.6s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
}

.search-card,
.table-card {
  border: none !important;
  border-radius: 16px !important;
  background: rgba(255, 255, 255, 0.85) !important;
  backdrop-filter: blur(12px) !important;
  box-shadow: 0 4px 20px rgba(28, 42, 75, 0.03), 0 1px 3px rgba(28, 42, 75, 0.01) !important;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  margin-bottom: 24px;
}

.search-card:hover,
.table-card:hover {
  box-shadow: 0 8px 30px rgba(28, 42, 75, 0.06), 0 2px 6px rgba(28, 42, 75, 0.02) !important;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 16px;
  font-weight: 800;
  color: #13213a;
  border-left: 4px solid #2563ff;
  padding-left: 12px;
}

/* ============================================================
   📊 现代化表格定制 (Premium Data Grid)
============================================================ */
:deep(.zh-premium-table) {
  --el-table-border-color: transparent;
  --el-table-header-bg-color: transparent;
  background: transparent !important;
  border-radius: 12px;
  overflow: hidden;
}

/* 表头重绘 */
:deep(.zh-premium-table .el-table__header-wrapper th) {
  background: linear-gradient(180deg, #f8faff 0%, #f0f5ff 100%) !important;
  color: #334155 !important;
  font-weight: 800 !important;
  padding: 14px 0 !important;
  border-bottom: 2px solid #e2e8f0 !important;
}

/* 表格行交互微动效 */
:deep(.zh-premium-table .el-table__row) {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

:deep(.zh-premium-table .el-table__row:hover > td.el-table__cell) {
  background-color: #f8fafc !important;
  transform: scale(1.001) translateY(-1px);
  box-shadow: inset 0 0 0 1px rgba(37, 99, 255, 0.05);
}

:deep(.zh-premium-table .el-table__cell) {
  padding: 16px 0 !important;
  border-bottom: 1px solid rgba(226, 232, 240, 0.6) !important;
  color: #475569;
}

/* ============================================================
   🎨 状态标签强化 (Tags)
============================================================ */
:deep(.el-tag) {
  border: none !important;
  font-weight: 700 !important;
  border-radius: 6px !important;
  padding: 0 12px !important;
  height: 26px !important;
  line-height: 26px !important;
}

:deep(.el-tag--success) {
  background: #ecfdf5 !important;
  color: #10b981 !important;
}

:deep(.el-tag--warning) {
  background: #fffbeb !important;
  color: #f59e0b !important;
}

:deep(.el-tag--danger) {
  background: #fef2f2 !important;
  color: #ef4444 !important;
}

:deep(.el-tag--info) {
  background: #f1f5f9 !important;
  color: #64748b !important;
}

/* ============================================================
   🔘 操作按钮立体化与交互动效 (Action Buttons)
============================================================ */
:deep(.el-button) {
  font-weight: 600;
  border-radius: 8px;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

:deep(.el-button:hover:not(:disabled)) {
  transform: translateY(-1.5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

:deep(.el-button--primary) {
  background: linear-gradient(135deg, #2563ff 0%, #1d4ed8 100%) !important;
  border: none !important;
  box-shadow: 0 4px 12px rgba(37, 99, 255, 0.2) !important;
}

:deep(.el-button--success) {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
  border: none !important;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2) !important;
}

/* ============================================================
   🔧 其他页面布局元素
============================================================ */
.batch-actions {
  margin-top: 15px;
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 12px 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}

.pagination {
  margin-top: 24px;
  justify-content: flex-end;
  padding-right: 10px;
}

/* 关键帧入场动画 */
@keyframes fade-in-up {
  0% {
    opacity: 0;
    transform: translateY(15px);
  }
  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

/* ============================================================
   📋 弹窗与详情样式保留
============================================================ */
.news-form {
  padding-right: 20px;
}

.detail-container {
  max-height: 70vh;
  overflow-y: auto;
}

.summary-content {
  padding: 15px;
  background-color: #f8fafc;
  border-radius: 8px;
  line-height: 1.8;
  border: 1px solid #e2e8f0;
}

.content-preview {
  margin-top: 10px;
}

.content-text {
  line-height: 2;
  white-space: pre-wrap;
  word-wrap: break-word;
  color: #334155;
}
</style>
