<template>
  <div class="resource-mgr-container">
    <!-- 上半部分：学生能力软肋分析 -->
    <el-card class="weakness-card">
      <template #header>
        <div class="card-header">
          <span>🎓 高校学生群体能力软肋分析</span>
          <el-button size="small" @click="refreshWeakness">
            <el-icon><Refresh /></el-icon>
            刷新数据
          </el-button>
        </div>
      </template>

      <el-table
        :data="weaknessData"
        v-loading="weaknessLoading"
        border
        stripe
        style="width: 100%"
        @selection-change="handleWeaknessSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column prop="universityName" label="高校名称" width="180" align="center" />
        <el-table-column prop="department" label="院系/专业" width="180" align="center" />
        <el-table-column prop="studentCount" label="学生人数" width="120" align="center" />
        <el-table-column label="能力软肋" min-width="300">
          <template #default="{ row }">
            <div class="weakness-tags">
              <el-tag
                v-for="(item, index) in row.weaknesses"
                :key="index"
                type="danger"
                size="small"
                class="weakness-tag"
              >
                {{ item.skill }} (薄弱度: {{ item.weaknessScore }}%)
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="reportTime" label="上报时间" width="180" align="center" />
        <el-table-column label="操作" width="150" align="center" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              @click="handleAssignToGroup(row)"
              v-auth="'sys:resource:action'"
            >
              分配微课
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 下半部分：微课资源库与批量分发 -->
    <el-card class="resource-card">
      <template #header>
        <div class="card-header">
          <span>📚 微课与岗位知识图谱资源库</span>
          <el-button type="primary" size="small" @click="handleAdd" v-auth="'sys:resource:action'">
            <el-icon><Plus /></el-icon>
            新增资源
          </el-button>
        </div>
      </template>

      <!-- 搜索表单 -->
      <el-form :model="searchForm" inline class="search-form">
        <el-form-item label="资源类型">
          <el-select v-model="searchForm.type" placeholder="请选择类型" clearable style="width: 140px">
            <el-option label="视频课程" value="video" />
            <el-option label="图文教程" value="article" />
            <el-option label="实战项目" value="project" />
            <el-option label="知识卡片" value="card" />
            <el-option label="测验题" value="quiz" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度等级">
          <el-select v-model="searchForm.difficulty" placeholder="请选择难度" clearable style="width: 120px">
            <el-option label="初级" value="beginner" />
            <el-option label="中级" value="intermediate" />
            <el-option label="高级" value="advanced" />
          </el-select>
        </el-form-item>
        <el-form-item label="技能标签">
          <el-select v-model="searchForm.tag" placeholder="请选择标签" clearable style="width: 160px">
            <el-option
              v-for="tag in availableTags"
              :key="tag"
              :label="tag"
              :value="tag"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="资源标题">
          <el-input
            v-model="searchForm.keyword"
            placeholder="请输入关键词"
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

      <!-- 资源表格 -->
      <div class="table-toolbar">
        <el-alert
          title="提示：拖拽行可调整资源推荐顺序，数值越小越靠前"
          type="info"
          :closable="false"
          show-icon
          style="margin-bottom: 10px"
        />
        <el-button size="small" @click="handleSaveSortOrder" :loading="savingSort">
          <el-icon><Check /></el-icon>
          保存排序
        </el-button>
      </div>

      <el-table
        ref="resourceTableRef"
        :data="tableData"
        v-loading="loading"
        border
        stripe
        row-key="resourceId"
        style="width: 100%"
        @selection-change="handleResourceSelectionChange"
      >
        <el-table-column type="selection" width="55" align="center" />
        <el-table-column label="拖拽" width="60" align="center">
          <template #default>
            <el-icon class="drag-handle"><Rank /></el-icon>
          </template>
        </el-table-column>
        <el-table-column prop="sortOrder" label="排序" width="80" align="center">
          <template #default="{ row }">
            <el-tag size="small">{{ row.sortOrder ?? '-' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="resourceId" label="资源ID" width="100" align="center" />
        <el-table-column prop="title" label="资源标题" min-width="220" show-overflow-tooltip />
        <el-table-column prop="type" label="类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getTypeTag(row.type)" size="small">{{ getTypeText(row.type) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getDifficultyTag(row.difficulty)" size="small">
              {{ getDifficultyText(row.difficulty) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="技能标签" min-width="200">
          <template #default="{ row }">
            <el-tag
              v-for="tag in parseTags(row.tags)"
              :key="tag"
              size="small"
              class="skill-tag"
            >
              {{ tag }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="durationMinutes" label="时长(分钟)" width="100" align="center" />
        <el-table-column prop="viewCount" label="学习人数" width="100" align="center" />
        <el-table-column prop="createdAt" label="创建时间" width="180" align="center" />
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              @click="handleEdit(row)"
              v-auth="'sys:resource:action'"
            >
              编辑
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="handleDelete(row)"
              v-auth="'sys:resource:action'"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 批量操作栏 -->
      <div v-if="selectedResources.length > 0 || selectedGroups.length > 0" class="batch-actions">
        <el-alert
          :title="`已选择 ${selectedResources.length} 个资源，${selectedGroups.length} 个学生群体`"
          type="success"
          :closable="false"
          show-icon
        />
        <el-button
          type="primary"
          size="small"
          @click="handleBatchAssign"
          :disabled="selectedResources.length === 0 || selectedGroups.length === 0"
          v-auth="'sys:resource:action'"
        >
          <el-icon><Promotion /></el-icon>
          一键批量分发至学生控制台
        </el-button>
      </div>

      <!-- 分页 -->
      <el-pagination
        v-model:current-page="pagination.pageNum"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="fetchResourceData"
        @current-change="fetchResourceData"
        class="pagination"
      />
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="800px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
        class="resource-form"
      >
        <el-form-item label="资源标题" prop="title">
          <el-input
            v-model="formData.title"
            placeholder="请输入资源标题"
            maxlength="200"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="资源类型" prop="type">
          <el-select v-model="formData.type" placeholder="请选择类型" style="width: 100%">
            <el-option label="视频课程" value="video" />
            <el-option label="图文教程" value="article" />
            <el-option label="实战项目" value="project" />
            <el-option label="知识卡片" value="card" />
            <el-option label="测验题" value="quiz" />
          </el-select>
        </el-form-item>

        <el-form-item label="难度等级" prop="difficulty">
          <el-select v-model="formData.difficulty" placeholder="请选择难度" style="width: 100%">
            <el-option label="初级" value="beginner" />
            <el-option label="中级" value="intermediate" />
            <el-option label="高级" value="advanced" />
          </el-select>
        </el-form-item>

        <el-form-item label="技能标签" prop="tags">
          <el-select
            v-model="formData.tags"
            multiple
            filterable
            allow-create
            default-first-option
            placeholder="请输入或选择技能标签"
            style="width: 100%"
          >
            <el-option
              v-for="tag in availableTags"
              :key="tag"
              :label="tag"
              :value="tag"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="资源链接" prop="url">
          <el-input
            v-model="formData.url"
            placeholder="请输入资源URL（视频链接、文档链接等）"
          />
        </el-form-item>

        <el-form-item label="时长(分钟)">
          <el-input-number
            v-model="formData.durationMinutes"
            :min="1"
            :max="600"
            placeholder="请输入时长"
          />
        </el-form-item>

        <el-form-item label="资源描述">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="4"
            placeholder="请输入资源描述（选填）"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 批量分配确认对话框 -->
    <el-dialog
      v-model="assignDialogVisible"
      title="⚠️ 批量分配微课任务确认"
      width="700px"
      :close-on-click-modal="false"
    >
      <div class="assign-confirm">
        <el-alert
          title="即将执行批量分配操作"
          type="warning"
          :closable="false"
          show-icon
        >
          <p>系统将为所选学生群体的所有学生分配选中的微课资源作为待办学习任务。</p>
        </el-alert>

        <el-descriptions :column="1" border class="assign-info">
          <el-descriptions-item label="目标学生群体">
            <div v-for="group in selectedGroups" :key="group.id" class="group-item">
              <el-tag size="small">{{ group.universityName }}</el-tag>
              <span>{{ group.department }} - {{ group.studentCount }}人</span>
            </div>
          </el-descriptions-item>
          <el-descriptions-item label="分配微课数量">
            {{ selectedResources.length }} 个资源
          </el-descriptions-item>
          <el-descriptions-item label="预计覆盖学生数">
            {{ totalStudentCount }} 人
          </el-descriptions-item>
          <el-descriptions-item label="任务截止时间">
            <el-date-picker
              v-model="assignForm.deadline"
              type="date"
              placeholder="选择截止日期"
              :disabled-date="disabledDate"
              style="width: 200px"
            />
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <template #footer>
        <el-button @click="assignDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="assignLoading" @click="confirmAssign">
          确认分配
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, nextTick } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Search, Refresh, Plus, Promotion, Rank, Check } from '@element-plus/icons-vue';
import Sortable from 'sortablejs';
import {
  getResourceList,
  getResourceDetail,
  addResource,
  updateResource,
  deleteResource,
  getStudentWeakness,
  assignMicroCourses,
  getTags,
  batchUpdateSortOrder
} from '@/api/resource';

// ==================== 上半部分：学生能力软肋 ====================
const weaknessData = ref([]);
const weaknessLoading = ref(false);
const selectedGroups = ref([]);

// 获取学生能力软肋数据
const fetchWeaknessData = async () => {
  weaknessLoading.value = true;
  try {
    const res = await getStudentWeakness();
    if (res && res.length > 0) {
      weaknessData.value = res;
    }
  } catch (error) {
    console.error('获取学生能力软肋数据失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    weaknessLoading.value = false;
  }
};

// 刷新数据
const refreshWeakness = () => {
  fetchWeaknessData();
  ElMessage.success('数据已刷新');
};

// 选择变化
const handleWeaknessSelectionChange = (selection) => {
  selectedGroups.value = selection;
};

// 为指定群体分配微课
const handleAssignToGroup = (row) => {
  selectedGroups.value = [row];
  assignDialogVisible.value = true;
};

// ==================== 下半部分：微课资源库 ====================
// 搜索表单
const searchForm = reactive({
  type: '',
  difficulty: '',
  tag: '',
  keyword: ''
});

// 表格数据
const tableData = ref([]);
const loading = ref(false);
const selectedResources = ref([]);

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 20,
  total: 0
});

// 可用标签
const availableTags = ref([
  'Java', 'Python', 'JavaScript', 'Vue.js', 'React', 'Node.js',
  '数据结构', '算法', '数据库', '操作系统', '计算机网络',
  '项目经验', '面试技巧', '简历优化', '沟通能力', '团队协作'
]);

// 对话框
const dialogVisible = ref(false);
const dialogTitle = ref('');
const submitLoading = ref(false);
const formRef = ref(null);
const formData = reactive({
  resourceId: null,
  title: '',
  type: '',
  difficulty: 'beginner',
  tags: [],
  url: '',
  durationMinutes: 30,
  description: ''
});

// 表单验证规则
const formRules = {
  title: [
    { required: true, message: '请输入资源标题', trigger: 'blur' },
    { min: 5, max: 200, message: '标题长度在 5 到 200 个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择资源类型', trigger: 'change' }
  ],
  difficulty: [
    { required: true, message: '请选择难度等级', trigger: 'change' }
  ],
  tags: [
    { required: true, message: '请至少选择一个技能标签', trigger: 'change', type: 'array' }
  ],
  url: [
    { required: true, message: '请输入资源链接', trigger: 'blur' }
  ]
};

// 分配对话框
const assignDialogVisible = ref(false);
const assignLoading = ref(false);
const assignForm = reactive({
  deadline: ''
});

// 拖拽排序相关
const resourceTableRef = ref(null);
const savingSort = ref(false);
let sortableInstance = null;

// 计算总学生数
const totalStudentCount = computed(() => {
  return selectedGroups.value.reduce((sum, group) => sum + (group.studentCount || 0), 0);
});

// 获取资源数据
const fetchResourceData = async () => {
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

    const res = await getResourceList(params);

    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
    }
  } catch (error) {
    console.error('获取资源列表失败:', error);
    ElMessage.error('获取数据失败');
  } finally {
    loading.value = false;
  }
};

// 搜索
const handleSearch = () => {
  pagination.pageNum = 1;
  fetchResourceData();
};

// 重置
const handleReset = () => {
  searchForm.type = '';
  searchForm.difficulty = '';
  searchForm.tag = '';
  searchForm.keyword = '';
  handleSearch();
};

// 新增
const handleAdd = () => {
  dialogTitle.value = '新增微课资源';
  formData.resourceId = null;
  formData.title = '';
  formData.type = '';
  formData.difficulty = 'beginner';
  formData.tags = [];
  formData.url = '';
  formData.durationMinutes = 30;
  formData.description = '';
  dialogVisible.value = true;
};

// 编辑
const handleEdit = async (row) => {
  dialogTitle.value = '编辑微课资源';
  try {
    const res = await getResourceDetail(row.resourceId);
    if (res) {
      formData.resourceId = res.resourceId;
      formData.title = res.title;
      formData.type = res.type;
      formData.difficulty = res.difficulty;
      formData.tags = res.tags || [];
      formData.url = res.url;
      formData.durationMinutes = res.durationMinutes || 30;
      formData.description = res.description || '';
      dialogVisible.value = true;
    }
  } catch (error) {
    console.error('获取资源详情失败:', error);
    ElMessage.error('获取详情失败');
  }
};

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除资源 "${row.title}" 吗？此操作不可恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteResource(row.resourceId);
      ElMessage.success('删除成功');
      fetchResourceData();
    } catch (error) {
      console.error('删除失败:', error);
      ElMessage.error('删除失败');
    }
  }).catch(() => {});
};

// 资源选择变化
const handleResourceSelectionChange = (selection) => {
  selectedResources.value = selection;
};

// 批量分配
const handleBatchAssign = () => {
  if (selectedResources.value.length === 0) {
    ElMessage.warning('请至少选择一个资源');
    return;
  }
  if (selectedGroups.value.length === 0) {
    ElMessage.warning('请至少选择一个学生群体');
    return;
  }
  assignForm.deadline = '';
  assignDialogVisible.value = true;
};

// 确认分配
const confirmAssign = async () => {
  if (!assignForm.deadline) {
    ElMessage.warning('请选择任务截止时间');
    return;
  }

  assignLoading.value = true;
  try {
    const data = {
      resourceIds: selectedResources.value.map(r => r.resourceId),
      groupIds: selectedGroups.value.map(g => g.id),
      deadline: assignForm.deadline
    };

    await assignMicroCourses(data);
    ElMessage.success(`已成功分配 ${selectedResources.value.length} 个微课至 ${totalStudentCount.value} 名学生`);
    assignDialogVisible.value = false;
    selectedResources.value = [];
    selectedGroups.value = [];
  } catch (error) {
    console.error('分配失败:', error);
    ElMessage.error('分配失败');
  } finally {
    assignLoading.value = false;
  }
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
          type: formData.type,
          difficulty: formData.difficulty,
          tags: formData.tags,
          url: formData.url,
          durationMinutes: formData.durationMinutes,
          description: formData.description
        };

        if (formData.resourceId) {
          // 编辑
          await updateResource(formData.resourceId, data);
          ElMessage.success('更新成功');
        } else {
          // 新增
          await addResource(data);
          ElMessage.success('新增成功');
        }

        dialogVisible.value = false;
        fetchResourceData();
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
  return time.getTime() < Date.now() - 86400000;
};

// 保存排序
const handleSaveSortOrder = async () => {
  savingSort.value = true;
  try {
    // 构建排序数据：只传递 resourceIds 数组（按顺序）
    const resourceIds = tableData.value.map(item => item.resourceId);

    // 调用批量更新排序API
    await batchUpdateSortOrder(resourceIds);
    ElMessage.success('排序保存成功');
    fetchResourceData(); // 重新加载数据
  } catch (error) {
    console.error('保存排序失败:', error);
    ElMessage.error('保存排序失败');
  } finally {
    savingSort.value = false;
  }
};

// 解析技能标签（处理 JSON 字符串或数组）
const parseTags = (tags) => {
  if (!tags) return [];
  // 如果已经是数组，直接返回
  if (Array.isArray(tags)) return tags;
  // 如果是字符串，尝试解析 JSON
  if (typeof tags === 'string') {
    try {
      const parsed = JSON.parse(tags);
      return Array.isArray(parsed) ? parsed : [tags];
    } catch (error) {
      // 解析失败，按逗号分割
      return tags.split(',').map(t => t.trim()).filter(t => t);
    }
  }
  return [tags];
};

// 工具函数
const getTypeTag = (type) => {
  const map = {
    video: 'success',
    article: '',
    project: 'warning',
    card: 'info',
    quiz: 'danger'
  };
  return map[type] || 'info';
};

const getTypeText = (type) => {
  const map = {
    video: '视频课程',
    article: '图文教程',
    project: '实战项目',
    card: '知识卡片',
    quiz: '测验题'
  };
  return map[type] || type;
};

const getDifficultyTag = (difficulty) => {
  const map = {
    beginner: 'success',
    intermediate: '',
    advanced: 'danger'
  };
  return map[difficulty] || 'info';
};

const getDifficultyText = (difficulty) => {
  const map = {
    beginner: '初级',
    intermediate: '中级',
    advanced: '高级'
  };
  return map[difficulty] || difficulty;
};

onMounted(() => {
  fetchWeaknessData();
  fetchResourceData();
});
</script>

<style scoped>
.resource-mgr-container {
  padding: 20px;
  background-color: var(--zh-bg-body);
}

.weakness-card {
  margin-bottom: 20px;
}

.resource-card {
  margin-top: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.search-form {
  margin-bottom: 20px;
}

.weakness-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.weakness-tag {
  margin: 2px;
}

.skill-tag {
  margin: 2px;
}

.batch-actions {
  margin-top: 15px;
  display: flex;
  align-items: center;
  gap: 15px;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

.resource-form {
  padding-right: 20px;
}

.assign-confirm {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.group-item {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 5px 0;
}
</style>
