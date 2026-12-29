<template>
  <div class="question-bank-container">
    <!-- 搜索表单 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="题目分类">
          <el-select v-model="searchForm.category" placeholder="请选择分类" clearable style="width: 160px">
            <el-option
              v-for="item in categories"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="难度等级">
          <el-select v-model="searchForm.difficulty" placeholder="请选择难度" clearable style="width: 140px">
            <el-option label="1星" :value="1" />
            <el-option label="2星" :value="2" />
            <el-option label="3星" :value="3" />
            <el-option label="4星" :value="4" />
            <el-option label="5星" :value="5" />
          </el-select>
        </el-form-item>
        <el-form-item label="题目内容">
          <el-input
            v-model="searchForm.keyword"
            placeholder="请输入题目关键词"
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
          <span>公共面试大题库</span>
          <el-button type="primary" size="small" @click="handleAdd" v-auth="'sys:question:action'">
            <el-icon><Plus /></el-icon>
            新增题目
          </el-button>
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
        <el-table-column prop="questionId" label="题目ID" width="100" align="center" />
        <el-table-column prop="category" label="分类" width="140" align="center" />
        <el-table-column prop="difficulty" label="难度" width="120" align="center">
          <template #default="{ row }">
            <el-rate
              v-model="row.difficulty"
              disabled
              show-score
              text-color="#ff9900"
              score-template="{value} 星"
            />
          </template>
        </el-table-column>
        <el-table-column prop="questionText" label="题目" min-width="250" show-overflow-tooltip />
        <el-table-column prop="referenceAnswer" label="参考答案" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.referenceAnswer">{{ row.referenceAnswer }}</span>
            <span v-else style="color: #909399">暂无答案</span>
          </template>
        </el-table-column>
        <el-table-column prop="usageCount" label="使用次数" width="100" align="center" />
        <el-table-column prop="avgScore" label="平均分" width="100" align="center">
          <template #default="{ row }">
            {{ row.avgScore ? row.avgScore.toFixed(1) : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="createdAt" label="创建时间" width="180" align="center" />
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <el-button
              size="small"
              type="primary"
              @click="handleEdit(row)"
              v-auth="'sys:question:action'"
            >
              编辑
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="handleDelete(row)"
              v-auth="'sys:question:action'"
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
        <el-button type="danger" size="small" @click="handleBatchDelete" v-auth="'sys:question:action'">
          批量删除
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
      width="800px"
      :close-on-click-modal="false"
      @closed="handleDialogClosed"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
        class="question-form"
      >
        <el-form-item label="题目分类" prop="category">
          <el-select v-model="formData.category" placeholder="请选择分类" style="width: 100%">
            <el-option
              v-for="item in categories"
              :key="item.value"
              :label="item.label"
              :value="item.value"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="难度等级" prop="difficulty">
          <el-rate
            v-model="formData.difficulty"
            show-text
            :texts="['1星', '2星', '3星', '4星', '5星']"
          />
        </el-form-item>

        <el-form-item label="题目内容" prop="questionText">
          <el-input
            v-model="formData.questionText"
            type="textarea"
            :rows="4"
            placeholder="请输入题目内容"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>

        <el-form-item label="参考答案" prop="referenceAnswer">
          <el-input
            v-model="formData.referenceAnswer"
            type="textarea"
            :rows="6"
            placeholder="请输入参考答案（可选）"
            maxlength="2000"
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Search, Refresh, Plus } from '@element-plus/icons-vue';
import {
  getQuestionList,
  getQuestionDetail,
  addQuestion,
  updateQuestion,
  deleteQuestion,
  batchDeleteQuestions,
  getCategories
} from '@/api/question';

// 搜索表单
const searchForm = reactive({
  category: '',
  difficulty: null,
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

// 分类列表
const categories = ref([
  { label: 'JavaScript', value: 'JavaScript' },
  { label: 'Vue.js', value: 'Vue.js' },
  { label: 'React', value: 'React' },
  { label: 'Node.js', value: 'Node.js' },
  { label: 'TypeScript', value: 'TypeScript' },
  { label: 'Java', value: 'Java' },
  { label: 'Python', value: 'Python' },
  { label: 'Go', value: 'Go' },
  { label: '数据库', value: 'Database' },
  { label: '算法与数据结构', value: 'Algorithm' },
  { label: '操作系统', value: 'OS' },
  { label: '计算机网络', value: 'Network' },
  { label: '设计模式', value: 'DesignPattern' },
  { label: '系统架构', value: 'Architecture' },
  { label: '其他', value: 'Other' }
]);

// 对话框
const dialogVisible = ref(false);
const dialogTitle = ref('');
const submitLoading = ref(false);
const formRef = ref(null);
const formData = reactive({
  questionId: null,
  category: '',
  difficulty: 3,
  questionText: '',
  referenceAnswer: ''
});

// 表单验证规则
const formRules = {
  category: [
    { required: true, message: '请选择题目分类', trigger: 'change' }
  ],
  difficulty: [
    { required: true, message: '请选择难度等级', trigger: 'change' }
  ],
  questionText: [
    { required: true, message: '请输入题目内容', trigger: 'blur' },
    { min: 5, max: 1000, message: '题目长度在 5 到 1000 个字符', trigger: 'blur' }
  ]
};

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

    const res = await getQuestionList(params);

    if (res && res.records) {
      tableData.value = res.records;
      pagination.total = res.total || 0;
    }
  } catch (error) {
    console.error('获取题库列表失败:', error);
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
  searchForm.difficulty = null;
  searchForm.keyword = '';
  handleSearch();
};

// 新增
const handleAdd = () => {
  dialogTitle.value = '新增题目';
  formData.questionId = null;
  formData.category = '';
  formData.difficulty = 3;
  formData.questionText = '';
  formData.referenceAnswer = '';
  dialogVisible.value = true;
};

// 编辑
const handleEdit = async (row) => {
  dialogTitle.value = '编辑题目';
  try {
    const res = await getQuestionDetail(row.questionId);
    if (res) {
      formData.questionId = res.questionId;
      formData.category = res.category;
      formData.difficulty = res.difficulty;
      formData.questionText = res.questionText;
      formData.referenceAnswer = res.referenceAnswer || '';
      dialogVisible.value = true;
    }
  } catch (error) {
    console.error('获取题目详情失败:', error);
    ElMessage.error('获取题目详情失败');
  }
};

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除题目 "${row.questionText.substring(0, 50)}${row.questionText.length > 50 ? '...' : ''}" 吗？`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await deleteQuestion(row.questionId);
      ElMessage.success('删除成功');
      fetchData();
    } catch (error) {
      console.error('删除失败:', error);
      ElMessage.error('删除失败');
    }
  }).catch(() => {});
};

// 批量删除
const handleBatchDelete = () => {
  ElMessageBox.confirm(
    `确定要删除选中的 ${selectedIds.value.length} 道题目吗？`,
    '批量删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await batchDeleteQuestions(selectedIds.value);
      ElMessage.success('批量删除成功');
      selectedIds.value = [];
      fetchData();
    } catch (error) {
      console.error('批量删除失败:', error);
      ElMessage.error('批量删除失败');
    }
  }).catch(() => {});
};

// 选择变化
const handleSelectionChange = (selection) => {
  selectedIds.value = selection.map(item => item.questionId);
};

// 提交表单
const handleSubmit = async () => {
  if (!formRef.value) return;

  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitLoading.value = true;
      try {
        const data = {
          category: formData.category,
          difficulty: formData.difficulty,
          questionText: formData.questionText,
          referenceAnswer: formData.referenceAnswer
        };

        if (formData.questionId) {
          // 编辑
          await updateQuestion(formData.questionId, data);
          ElMessage.success('更新成功');
        } else {
          // 新增
          await addQuestion(data);
          ElMessage.success('新增成功');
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

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.question-bank-container {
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

.question-form {
  padding-right: 20px;
}
</style>
