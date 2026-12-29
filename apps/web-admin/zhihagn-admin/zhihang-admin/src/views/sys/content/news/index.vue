<template>
  <div class="news-management-container">
    <!-- 搜索表单 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="发布状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态" clearable style="width: 140px">
            <el-option label="草稿" value="draft" />
            <el-option label="待审核" value="pending" />
            <el-option label="已发布" value="published" />
            <el-option label="定时发布" value="scheduled" />
            <el-option label="已下架" value="offline" />
          </el-select>
        </el-form-item>
        <el-form-item label="资讯分类">
          <el-select v-model="searchForm.category" placeholder="请选择分类" clearable style="width: 140px">
            <el-option label="行业动态" value="industry" />
            <el-option label="政策解读" value="policy" />
            <el-option label="技术前沿" value="technology" />
            <el-option label="职场指南" value="career" />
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
          <span>资讯管理</span>
          <div class="header-actions">
            <el-button type="primary" @click="handleAdd">
              <el-icon><Plus /></el-icon>
              新增资讯
            </el-button>
            <el-button type="success" @click="handleBatchPublish" :disabled="selectedRows.length === 0">
              <el-icon><Promotion /></el-icon>
              批量推送 ({{ selectedRows.length }})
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
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="announcementId" label="资讯ID" width="100" align="center" />
        <el-table-column prop="title" label="标题" min-width="250" show-overflow-tooltip />
        <el-table-column prop="category" label="分类" width="120" align="center">
          <template #default="{ row }">
            <el-tag>{{ getCategoryText(row.category) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publisherName" label="作者" width="120" align="center" />
        <el-table-column prop="targetRole" label="推送对象" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="row.targetRole === 'seeker' ? 'success' : 'info'" size="small">
              {{ getTargetRoleText(row.targetRole) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="views" label="浏览量" width="100" align="center" />
        <el-table-column prop="likes" label="点赞数" width="100" align="center" />
        <el-table-column label="发布状态" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" effect="light">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="publishTime" label="发布时间" width="180" align="center">
          <template #default="{ row }">
            {{ formatDateTime(row.publishTime) }}
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180" align="center">
          <template #default="{ row }">
            {{ formatDateTime(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" min-width="350" align="center">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="handleView(row)">查看详情</el-button>
            <el-button size="small" type="success" @click="handlePublish(row)" :disabled="row.status === 'published' || row.status === 'offline'">发布</el-button>
            <el-button size="small" type="warning" @click="handleSchedule(row)" :disabled="row.status !== 'draft' && row.status !== 'scheduled'">定时发布</el-button>
            <el-button size="small" type="danger" @click="handleOffline(row)" :disabled="row.status !== 'published'">下架</el-button>
            <el-button size="small" type="info" @click="handleEdit(row)" :disabled="row.status === 'published'">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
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

    <!-- 新增/编辑资讯对话框 -->
    <el-dialog
      v-model="editDialogVisible"
      :title="isEdit ? '编辑资讯' : '新增资讯'"
      width="900px"
      :close-on-click-modal="false"
    >
      <el-form :model="editForm" label-width="100px" ref="editFormRef" :rules="editRules">
        <el-form-item label="资讯标题" prop="title">
          <el-input v-model="editForm.title" placeholder="请输入资讯标题" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="资讯分类" prop="category">
          <el-select v-model="editForm.category" placeholder="请选择分类" style="width: 100%">
            <el-option label="行业动态" value="industry" />
            <el-option label="政策解读" value="policy" />
            <el-option label="技术前沿" value="technology" />
            <el-option label="职场指南" value="career" />
          </el-select>
        </el-form-item>
        <el-form-item label="作者" prop="publisherName">
          <el-input v-model="editForm.publisherName" placeholder="请输入作者姓名" />
        </el-form-item>
        <el-form-item label="封面图片">
          <el-upload
            class="cover-uploader"
            action="/api/upload/image"
            :show-file-list="false"
            :on-success="handleCoverSuccess"
            :before-upload="beforeCoverUpload"
          >
            <img v-if="editForm.coverImage" :src="editForm.coverImage" class="cover-image" />
            <el-icon v-else class="cover-uploader-icon"><Plus /></el-icon>
          </el-upload>
        </el-form-item>
        <el-form-item label="资讯摘要" prop="summary">
          <el-input
            v-model="editForm.summary"
            type="textarea"
            :rows="3"
            placeholder="请输入资讯摘要（选填）"
            maxlength="500"
            show-word-limit
          />
        </el-form-item>
        <el-form-item label="资讯内容" prop="content">
          <el-input
            v-model="editForm.content"
            type="textarea"
            :rows="10"
            placeholder="请输入资讯正文内容"
          />
        </el-form-item>
        <el-form-item label="发布方式">
          <el-radio-group v-model="editForm.publishType">
            <el-radio label="immediate">立即发布</el-radio>
            <el-radio label="scheduled">定时发布</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item v-if="editForm.publishType === 'scheduled'" label="发布时间" prop="scheduledTime">
          <el-date-picker
            v-model="editForm.scheduledTime"
            type="datetime"
            placeholder="选择发布时间"
            style="width: 100%"
            :disabled-date="disabledDate"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmitEdit" :loading="submitLoading">
          {{ isEdit ? '保存修改' : '创建资讯' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 定时发布对话框 -->
    <el-dialog
      v-model="scheduleDialogVisible"
      title="设置定时发布"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="scheduleForm" label-width="120px">
        <el-form-item label="资讯标题">
          <el-input v-model="scheduleForm.title" disabled />
        </el-form-item>
        <el-form-item label="发布时间" required>
          <el-date-picker
            v-model="scheduleForm.scheduledTime"
            type="datetime"
            placeholder="选择发布时间"
            style="width: 100%"
            :disabled-date="disabledDate"
          />
        </el-form-item>
        <el-form-item label="备注说明">
          <el-input
            v-model="scheduleForm.remark"
            type="textarea"
            :rows="3"
            placeholder="请输入备注说明（选填）"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="scheduleDialogVisible = false">取消</el-button>
        <el-button type="warning" @click="confirmSchedule" :loading="scheduleLoading">
          确认设置
        </el-button>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="currentNews.title || '资讯详情'"
      width="900px"
      :close-on-click-modal="false"
    >
      <div class="detail-container" v-loading="detailLoading">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="资讯ID">{{ currentNews.announcementId }}</el-descriptions-item>
          <el-descriptions-item label="标题">{{ currentNews.title }}</el-descriptions-item>
          <el-descriptions-item label="分类">
            <el-tag>{{ getCategoryText(currentNews.category) }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="作者">{{ currentNews.publisherName }}</el-descriptions-item>
          <el-descriptions-item label="发布状态">
            <el-tag :type="getStatusType(currentNews.status)">
              {{ getStatusText(currentNews.status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="发布时间">{{ currentNews.publishTime || '-' }}</el-descriptions-item>
          <el-descriptions-item label="浏览量">{{ currentNews.views || 0 }}</el-descriptions-item>
          <el-descriptions-item label="点赞数">{{ currentNews.likes || 0 }}</el-descriptions-item>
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
import { Search, Refresh, Plus, Promotion } from '@element-plus/icons-vue';
import {
  getNewsList,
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
  status: '',
  category: '',
  keyword: ''
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const selectedRows = ref([]);

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 编辑对话框
const editDialogVisible = ref(false);
const isEdit = ref(false);
const submitLoading = ref(false);
const editFormRef = ref(null);
const editForm = reactive({
  announcementId: null,
  title: '',
  category: '',
  publisherName: '',
  coverImage: '',
  summary: '',
  content: '',
  publishType: 'immediate',
  scheduledTime: null
});

const editRules = {
  title: [{ required: true, message: '请输入资讯标题', trigger: 'blur' }],
  category: [{ required: true, message: '请选择资讯分类', trigger: 'change' }],
  publisherName: [{ required: true, message: '请输入作者姓名', trigger: 'blur' }],
  content: [{ required: true, message: '请输入资讯内容', trigger: 'blur' }],
  scheduledTime: [
    {
      required: true,
      message: '请选择发布时间',
      trigger: 'change',
      validator: (rule, value, callback) => {
        if (editForm.publishType === 'scheduled' && !value) {
          callback(new Error('请选择发布时间'));
        } else {
          callback();
        }
      }
    }
  ]
};

// 定时发布对话框
const scheduleDialogVisible = ref(false);
const scheduleLoading = ref(false);
const scheduleForm = reactive({
  announcementId: null,
  title: '',
  scheduledTime: null,
  remark: ''
});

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

    console.log('📥 资讯列表API响应:', res);

    if (res && res.records) {
      tableData.value = Array.isArray(res.records) ? res.records : [];
      pagination.total = res.total || 0;
      
      // 调试：打印第一条数据的所有字段
      if (tableData.value.length > 0) {
        console.log(' 第一条数据结构:', JSON.stringify(tableData.value[0], null, 2));
      }
    } else {
      tableData.value = [];
    }
  } catch (error) {
    console.error('获取资讯列表失败:', error);
    ElMessage.error('获取数据失败');
    tableData.value = [];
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
  searchForm.category = '';
  searchForm.keyword = '';
  handleSearch();
};

// 多选
const handleSelectionChange = (selection) => {
  selectedRows.value = selection;
};

// 新增资讯
const handleAdd = () => {
  isEdit.value = false;
  resetEditForm();
  editDialogVisible.value = true;
};

// 编辑资讯
const handleEdit = (row) => {
  isEdit.value = true;
  editForm.announcementId = row.announcementId;
  editForm.title = row.title;
  editForm.category = row.category;
  editForm.publisherName = row.publisherName || '';
  editForm.coverImage = row.coverImage || '';
  editForm.summary = row.summary || '';
  editForm.content = row.content;
  editForm.publishType = row.status === 'scheduled' ? 'scheduled' : 'immediate';
  editForm.scheduledTime = row.publishTime ? new Date(row.publishTime) : null;
  editDialogVisible.value = true;
};

// 提交编辑
const handleSubmitEdit = async () => {
  if (!editFormRef.value) return;

  await editFormRef.value.validate(async (valid) => {
    if (!valid) return;

    submitLoading.value = true;
    try {
      if (isEdit.value) {
        await updateNews(editForm.announcementId, editForm);
        ElMessage.success('资讯更新成功');
      } else {
        await addNews(editForm);
        ElMessage.success('资讯创建成功');
      }
      editDialogVisible.value = false;
      fetchData();
    } catch (error) {
      console.error('保存资讯失败:', error);
      ElMessage.error('保存失败');
    } finally {
      submitLoading.value = false;
    }
  });
};

// 查看详情
const handleView = async (row) => {
  detailLoading.value = true;
  detailDialogVisible.value = true;

  try {
    currentNews.value = { ...row };
  } catch (error) {
    console.error('获取资讯详情失败:', error);
    ElMessage.error('获取详情失败');
  } finally {
    detailLoading.value = false;
  }
};

// 发布资讯
const handlePublish = (row) => {
  ElMessageBox.confirm(
    `确定要发布资讯 "${row.title}" 吗？`,
    '发布确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    }
  ).then(async () => {
    try {
      await publishNews(row.announcementId);
      ElMessage.success('资讯发布成功');
      fetchData();
    } catch (error) {
      console.error('发布失败:', error);
      ElMessage.error('发布失败');
    }
  }).catch(() => {});
};

// 定时发布
const handleSchedule = (row) => {
  scheduleForm.announcementId = row.announcementId;
  scheduleForm.title = row.title;
  scheduleForm.scheduledTime = null;
  scheduleForm.remark = '';
  scheduleDialogVisible.value = true;
};

// 确认定时发布
const confirmSchedule = async () => {
  if (!scheduleForm.scheduledTime) {
    ElMessage.warning('请选择发布时间');
    return;
  }

  scheduleLoading.value = true;
  try {
    await schedulePublish(scheduleForm.announcementId, scheduleForm.scheduledTime);
    ElMessage.success('定时发布设置成功');
    scheduleDialogVisible.value = false;
    fetchData();
  } catch (error) {
    console.error('设置定时发布失败:', error);
    ElMessage.error('设置失败');
  } finally {
    scheduleLoading.value = false;
  }
};

// 下架资讯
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
      ElMessage.success('资讯已下架');
      fetchData();
    } catch (error) {
      console.error('下架失败:', error);
      ElMessage.error('下架失败');
    }
  }).catch(() => {});
};

// 删除资讯
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除资讯 "${row.title}" 吗？删除后无法恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    }
  ).then(async () => {
    try {
      await deleteNews(row.announcementId);
      ElMessage.success('资讯已删除');
      fetchData();
    } catch (error) {
      console.error('删除失败:', error);
      ElMessage.error('删除失败');
    }
  }).catch(() => {});
};

// 批量推送
const handleBatchPublish = () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请先选择要推送的资讯');
    return;
  }

  ElMessageBox.confirm(
    `确定要批量推送 ${selectedRows.value.length} 条资讯吗？`,
    '批量推送确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'success'
    }
  ).then(async () => {
    try {
      const ids = selectedRows.value.map(item => item.announcementId);
      await batchPushToSeekers(ids);
      ElMessage.success(`已推送 ${ids.length} 条资讯`);
      fetchData();
    } catch (error) {
      console.error('批量推送失败:', error);
      ElMessage.error('批量推送失败');
    }
  }).catch(() => {});
};

// 工具函数
const resetEditForm = () => {
  editForm.announcementId = null;
  editForm.title = '';
  editForm.category = '';
  editForm.author = '';
  editForm.coverImage = '';
  editForm.summary = '';
  editForm.content = '';
  editForm.publishType = 'immediate';
  editForm.scheduledTime = null;
  if (editFormRef.value) {
    editFormRef.value.resetFields();
  }
};

const handleCoverSuccess = (res) => {
  editForm.coverImage = res.data.url;
  ElMessage.success('封面上传成功');
};

const beforeCoverUpload = (file) => {
  const isImage = file.type.startsWith('image/');
  const isLt2M = file.size / 1024 / 1024 < 2;

  if (!isImage) {
    ElMessage.error('只能上传图片文件!');
    return false;
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB!');
    return false;
  }
  return true;
};

const disabledDate = (time) => {
  return time.getTime() < Date.now() - 8.64e7; // 不能选择今天之前的日期
};

const getStatusType = (status) => {
  const map = {
    draft: 'info',
    pending: 'warning',
    published: 'success',
    scheduled: '',
    offline: 'danger'
  };
  return map[status] || 'info';
};

const getStatusText = (status) => {
  const map = {
    draft: '草稿',
    pending: '待审核',
    published: '已发布',
    scheduled: '定时发布',
    offline: '已下架'
  };
  return map[status] || status;
};

const getCategoryText = (category) => {
  const map = {
    industry: '行业动态',
    policy: '政策解读',
    technology: '技术前沿',
    career: '职场指南'
  };
  return map[category] || category;
};

const getTargetRoleText = (targetRole) => {
  const map = {
    all: '所有用户',
    seeker: '仅求职者',
    company: '仅企业HR'
  };
  return map[targetRole] || targetRole;
};

const formatDateTime = (dateTime) => {
  if (!dateTime) return '-';
  // LocalDateTime格式：2026-06-04T19:41:44.012169
  return dateTime.replace('T', ' ').substring(0, 19);
};

const formatContent = (content) => {
  if (!content) return '';
  return content.replace(/\n/g, '<br>');
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.news-management-container {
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

.header-actions {
  display: flex;
  gap: 10px;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

/* 确保操作列按钮正确显示 */
.el-table .el-button {
  margin: 2px !important;
  display: inline-flex !important;
  align-items: center !important;
  justify-content: center !important;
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

.cover-uploader {
  border: 1px dashed var(--el-border-color);
  border-radius: 6px;
  cursor: pointer;
  position: relative;
  overflow: hidden;
  transition: var(--el-transition-duration-fast);
}

.cover-uploader:hover {
  border-color: var(--el-color-primary);
}

.cover-uploader-icon {
  font-size: 28px;
  color: #8c939d;
  width: 178px;
  height: 178px;
  text-align: center;
  line-height: 178px;
}

.cover-image {
  width: 178px;
  height: 178px;
  display: block;
  object-fit: cover;
}
</style>
