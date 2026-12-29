<template>
  <div class="talent-search">
    <!-- 人才库统计区域 -->
    <el-card class="statistics-card" v-loading="statsLoading">
      <template #header>
        <div class="card-header">
          <span>人才库统计概览</span>
          <el-button type="primary" size="small" @click="loadStatistics" :loading="statsLoading">刷新统计</el-button>
        </div>
      </template>

      <!-- 核心指标 -->
      <el-row :gutter="20" v-if="statistics">
        <el-col :span="8">
          <el-statistic title="总人数" :value="statistics.total_count" />
        </el-col>
        <el-col :span="8">
          <el-statistic title="已就业" :value="statistics.employed_count" />
        </el-col>
        <el-col :span="8">
          <el-statistic title="未就业" :value="statistics.unemployed_count" />
        </el-col>
      </el-row>

      <el-divider />

      <!-- 学历分布和热门技能 -->
      <el-row :gutter="20">
        <el-col :span="12">
          <h3>学历分布</h3>
          <el-table :data="educationDistribution" size="small" max-height="400">
            <el-table-column prop="label" label="学历" />
            <el-table-column prop="value" label="人数" />
          </el-table>
        </el-col>
        <el-col :span="12">
          <h3>热门技能 TOP 10</h3>
          <el-table :data="statistics?.top_skills || []" size="small" max-height="400">
            <el-table-column prop="skill" label="技能" />
            <el-table-column prop="count" label="人数" />
          </el-table>
        </el-col>
      </el-row>
    </el-card>

    <!-- 搜索表单 -->
    <el-card class="search-card">
      <template #header>
        <div class="card-header">
          <span>外部人才库检索</span>
        </div>
      </template>

      <!-- 搜索表单 -->
      <el-form :model="searchForm" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="关键词">
              <el-input v-model="searchForm.keyword" placeholder="姓名/技能/公司" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="姓名">
              <el-input v-model="searchForm.name" placeholder="请输入姓名" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="学历要求">
              <el-select v-model="searchForm.education" placeholder="请选择" clearable>
                <el-option label="本科" value="本科" />
                <el-option label="硕士" value="硕士" />
                <el-option label="博士" value="博士" />
                <el-option label="大专" value="大专" />
                <el-option label="高中" value="高中" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="技能要求">
              <el-input v-model="searchForm.skill" placeholder="请输入技能" clearable />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="就业状态">
              <el-select v-model="searchForm.employment_status" placeholder="请选择">
                <el-option label="全部" value="all" />
                <el-option label="已就业" value="employed" />
                <el-option label="未就业" value="unemployed" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="数据源">
              <el-select v-model="searchForm.data_source" placeholder="请选择">
                <el-option label="全部" value="both" />
                <el-option label="基础台账" value="record1" />
                <el-option label="详细台账" value="record2" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24" style="text-align: right">
            <el-button @click="handleReset">重置</el-button>
            <el-button type="primary" :loading="loading" @click="handleSearch">搜索</el-button>
          </el-col>
        </el-row>
      </el-form>
    </el-card>

    <!-- 搜索结果 -->
    <el-card class="result-card" v-if="searchResult.total > 0">
      <template #header>
        <div class="card-header">
          <span>搜索结果（共 {{ searchResult.total }} 条）</span>
        </div>
      </template>

      <el-table :data="searchResult.talents" v-loading="loading" stripe>
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="gender" label="性别" width="60" />
        <el-table-column prop="age" label="年龄" width="60" />
        <el-table-column prop="education" label="学历" width="100" />
        <el-table-column prop="skills" label="技能" min-width="150" show-overflow-tooltip />
        <el-table-column prop="company" label="当前公司" min-width="150" show-overflow-tooltip />
        <el-table-column prop="employment_status" label="就业状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.employment_status === '已就业' ? 'success' : 'info'">
              {{ row.employment_status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="phone" label="联系电话" width="120" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleViewDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="searchForm.page"
        v-model:page-size="searchForm.page_size"
        :total="searchResult.total"
        layout="total, prev, pager, next, jumper"
        @current-change="handleSearch"
        class="pagination"
      />
    </el-card>

    <!-- 人才详情对话框 -->
    <el-dialog v-model="detailVisible" title="人才详情" width="700px">
      <el-descriptions v-if="talentDetail" :column="2" border>
        <el-descriptions-item label="姓名">{{ talentDetail.name }}</el-descriptions-item>
        <el-descriptions-item label="性别">{{ talentDetail.gender || '-' }}</el-descriptions-item>
        <el-descriptions-item label="年龄">{{ talentDetail.age || '-' }}</el-descriptions-item>
        <el-descriptions-item label="所在地">{{ talentDetail.location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="学历">{{ talentDetail.education || '-' }}</el-descriptions-item>
        <el-descriptions-item label="专业">{{ talentDetail.major || '-' }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ talentDetail.phone || '-' }}</el-descriptions-item>
        <el-descriptions-item label="邮箱">{{ talentDetail.email || '-' }}</el-descriptions-item>
        <el-descriptions-item label="身份证号" :span="2">{{ talentDetail.id_card_masked || '-' }}</el-descriptions-item>
        <el-descriptions-item label="技能" :span="2">{{ talentDetail.skills || '-' }}</el-descriptions-item>
        <el-descriptions-item label="工作经验" :span="2">{{ talentDetail.work_experience || '-' }}</el-descriptions-item>
        <el-descriptions-item label="当前公司">{{ talentDetail.company || '-' }}</el-descriptions-item>
        <el-descriptions-item label="职位">{{ talentDetail.position || '-' }}</el-descriptions-item>
        <el-descriptions-item label="薪资">{{ talentDetail.salary || '-' }}</el-descriptions-item>
        <el-descriptions-item label="就业状态">
          <el-tag :type="talentDetail.employment_status === '已就业' ? 'success' : 'info'">
            {{ talentDetail.employment_status }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="劳动能力">{{ talentDetail.labour_force_flag === '1' ? '有劳动能力' : '无劳动能力' }}</el-descriptions-item>
        <el-descriptions-item label="数据源">{{ talentDetail.data_source === 'record1' ? '基础台账' : '详细台账' }}</el-descriptions-item>
        <el-descriptions-item label="更新时间" :span="2">{{ talentDetail.updated_at || '-' }}</el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { searchTalent, getTalentDetail, getTalentStatistics, type TalentSearchParams, type TalentItem, type TalentDetail, type TalentStatistics } from '../../api/talent'

const searchForm = reactive<TalentSearchParams>({
  keyword: '',
  name: '',
  education: '',
  skill: '',
  employment_status: 'all',
  data_source: 'both',
  page: 1,
  page_size: 20
})

const loading = ref(false)
const statsLoading = ref(false)
const searchResult = reactive<{ talents: TalentItem[]; total: number }>({ talents: [], total: 0 })
const detailVisible = ref(false)
const talentDetail = ref<TalentDetail | null>(null)
const statistics = ref<TalentStatistics | null>(null)

const educationDistribution = computed(() => {
  if (!statistics.value?.education_distribution) return []
  return Object.entries(statistics.value.education_distribution).map(([label, value]) => ({ label, value }))
})

async function handleSearch() {
  loading.value = true
  try {
    const res = await searchTalent(searchForm)
    searchResult.talents = res.talents
    searchResult.total = res.total
  } catch (error) {
    ElMessage.error('搜索失败')
  } finally {
    loading.value = false
  }
}

function handleReset() {
  searchForm.keyword = ''
  searchForm.name = ''
  searchForm.education = ''
  searchForm.skill = ''
  searchForm.employment_status = 'all'
  searchForm.data_source = 'both'
  searchForm.page = 1
  searchResult.talents = []
  searchResult.total = 0
}

async function handleViewDetail(row: TalentItem) {
  try {
    talentDetail.value = await getTalentDetail(row.id, row.data_source)
    detailVisible.value = true
  } catch (error) {
    ElMessage.error('获取详情失败')
  }
}

async function loadStatistics() {
  statsLoading.value = true
  try {
    statistics.value = await getTalentStatistics()
  } catch (error) {
    console.error('获取统计信息失败:', error)
    const errorMsg = error instanceof Error ? error.message : String(error)
    
    // 显示详细错误信息
    if (errorMsg.includes('422')) {
      ElMessage.warning('请求参数错误，请刷新页面重试')
    } else if (errorMsg.includes('403') || errorMsg.includes('Forbidden') || errorMsg.includes('HR权限')) {
      ElMessage.warning('当前账号无HR权限，请使用HR账号登录')
    } else if (errorMsg.includes('401') || errorMsg.includes('Unauthorized')) {
      ElMessage.warning('登录已过期，请重新登录')
    } else {
      ElMessage.error(`获取统计信息失败: ${errorMsg}`)
    }
  } finally {
    statsLoading.value = false
  }
}

// 页面加载时自动获取统计数据
import { onMounted } from 'vue'
onMounted(() => {
  loadStatistics()
})
</script>

<style scoped>
.talent-search {
  padding: 20px;
}

.statistics-card, .search-card, .result-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

h3 {
  margin: 16px 0 12px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}
</style>
