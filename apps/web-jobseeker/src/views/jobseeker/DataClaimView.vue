<template>
  <div class="data-claim">
    <el-card class="claim-card">
      <template #header>
        <span>数据认领与激活</span>
      </template>

      <!-- 步骤指示器 -->
      <el-steps :active="currentStep" finish-status="success" align-center style="margin-bottom: 30px">
        <el-step title="查找匹配记录" description="输入身份证号查找" />
        <el-step title="选择认领记录" description="确认要认领的数据" />
        <el-step title="提交申请" description="等待管理员审核" />
        <el-step title="激活数据" description="完成数据激活" />
      </el-steps>

      <!-- 步骤1：查找匹配记录 -->
      <div v-if="currentStep === 0" class="step-content">
        <el-form :model="searchForm" label-width="120px">
          <el-form-item label="身份证号">
            <el-input v-model="searchForm.idCard" placeholder="请输入18位身份证号" maxlength="18" clearable />
          </el-form-item>
          <el-form-item label="数据源类型">
            <el-select v-model="searchForm.dataSource" placeholder="请选择">
              <el-option label="基础台账（Record1）" value="record1" />
              <el-option label="详细服务台账（Record2）" value="record2" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" :loading="searching" @click="handleSearch">查找匹配记录</el-button>
          </el-form-item>
        </el-form>

        <!-- 搜索结果 -->
        <el-table v-if="matchedRecords.length > 0" :data="matchedRecords" border stripe style="margin-top: 20px">
          <el-table-column prop="name" label="姓名" width="100" />
          <el-table-column prop="idcard_number" label="身份证号" width="180" />
          <el-table-column prop="phone" label="联系电话" width="120" />
          <el-table-column prop="education_degree" label="学历" width="100" />
          <el-table-column prop="employment_company_name" label="就业单位" min-width="150" show-overflow-tooltip />
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="selectRecord(row)">选择认领</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-empty v-else-if="hasSearched" description="未找到匹配的记录，请检查身份证号是否正确" />
      </div>

      <!-- 步骤2：选择认领记录 -->
      <div v-if="currentStep === 1" class="step-content">
        <el-alert title="请确认以下信息是否准确" type="info" :closable="false" style="margin-bottom: 20px" />

        <el-descriptions v-if="selectedRecord" :column="2" border>
          <el-descriptions-item label="姓名">{{ selectedRecord.name }}</el-descriptions-item>
          <el-descriptions-item label="身份证号">{{ selectedRecord.idcard_number }}</el-descriptions-item>
          <el-descriptions-item label="联系电话">{{ selectedRecord.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学历">{{ selectedRecord.education_degree || '-' }}</el-descriptions-item>
          <el-descriptions-item label="就业单位" :span="2">{{ selectedRecord.employment_company_name || '-' }}</el-descriptions-item>
        </el-descriptions>

        <div style="margin-top: 20px; text-align: center">
          <el-button @click="currentStep = 0">返回重新查找</el-button>
          <el-button type="primary" @click="handleSubmit">确认并提交认领申请</el-button>
        </div>
      </div>

      <!-- 步骤3：提交成功 -->
      <div v-if="currentStep === 2" class="step-content">
        <el-result icon="success" title="认领申请已提交" sub-title="请耐心等待管理员审核，审核通过后可激活数据">
          <template #extra>
            <el-button type="primary" @click="viewMyClaims">查看我的认领记录</el-button>
            <el-button @click="resetSearch">继续认领其他数据</el-button>
          </template>
        </el-result>
      </div>

      <!-- 步骤4：激活数据 -->
      <div v-if="currentStep === 3" class="step-content">
        <h3>待激活的认领记录</h3>
        <el-table :data="approvedClaims" border stripe>
          <el-table-column prop="name" label="姓名" width="100" />
          <el-table-column prop="data_source" label="数据源" width="120">
            <template #default="{ row }">
              {{ row.data_source === 'record1' ? '基础台账' : '详细台账' }}
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="申请时间" width="180" />
          <el-table-column prop="reviewed_at" label="审核时间" width="180" />
          <el-table-column label="操作" width="120">
            <template #default="{ row }">
              <el-button type="success" size="small" @click="handleActivate(row)">激活数据</el-button>
            </template>
          </el-table-column>
        </el-table>

        <div style="margin-top: 20px">
          <el-button @click="currentStep = 0">返回继续认领</el-button>
        </div>
      </div>
    </el-card>

    <!-- 我的认领记录对话框 -->
    <el-dialog v-model="showMyClaims" title="我的认领记录" width="900px">
      <el-tabs v-model="claimsTab">
        <el-tab-pane label="待审核" name="pending">
          <el-table :data="pendingClaims" border stripe>
            <el-table-column prop="name" label="姓名" width="100" />
            <el-table-column prop="data_source" label="数据源" width="120">
              <template #default="{ row }">
                {{ row.data_source === 'record1' ? '基础台账' : '详细台账' }}
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="申请时间" width="180" />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="danger" size="small" @click="handleCancel(row)">取消申请</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="已通过" name="approved">
          <el-table :data="approvedClaimsList" border stripe>
            <el-table-column prop="name" label="姓名" width="100" />
            <el-table-column prop="data_source" label="数据源" width="120">
              <template #default="{ row }">
                {{ row.data_source === 'record1' ? '基础台账' : '详细台账' }}
              </template>
            </el-table-column>
            <el-table-column prop="reviewed_at" label="审核时间" width="180" />
            <el-table-column label="操作" width="120">
              <template #default>
                <el-button type="success" size="small" @click="goToActivate">去激活</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
        <el-tab-pane label="已拒绝" name="rejected">
          <el-table :data="rejectedClaims" border stripe>
            <el-table-column prop="name" label="姓名" width="100" />
            <el-table-column prop="data_source" label="数据源" width="120">
              <template #default="{ row }">
                {{ row.data_source === 'record1' ? '基础台账' : '详细台账' }}
              </template>
            </el-table-column>
            <el-table-column prop="review_remark" label="拒绝原因" min-width="200" show-overflow-tooltip />
            <el-table-column prop="reviewed_at" label="审核时间" width="180" />
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { findMatchingRecords, submitDataClaim, getMyClaims, cancelClaim, activateClaim, type ExternalRecordMatchItem, type DataClaimRecord } from '../../api/dataClaim'

const currentStep = ref(0)
const searching = ref(false)
const hasSearched = ref(false)
const matchedRecords = ref<ExternalRecordMatchItem[]>([])
const selectedRecord = ref<ExternalRecordMatchItem | null>(null)
const showMyClaims = ref(false)
const claimsTab = ref('pending')

const searchForm = reactive({
  idCard: '',
  dataSource: 'record1' as 'record1' | 'record2'
})

// 我的认领记录
const allClaims = ref<DataClaimRecord[]>([])

const pendingClaims = computed(() => allClaims.value.filter(c => c.status === 'pending'))
const approvedClaims = computed(() => allClaims.value.filter(c => c.status === 'approved'))
const approvedClaimsList = computed(() => approvedClaims.value)
const rejectedClaims = computed(() => allClaims.value.filter(c => c.status === 'rejected'))

async function handleSearch() {
  if (!searchForm.idCard || searchForm.idCard.length !== 18) {
    ElMessage.warning('请输入正确的18位身份证号')
    return
  }

  searching.value = true
  try {
    const res = await findMatchingRecords(searchForm.idCard, searchForm.dataSource)
    matchedRecords.value = res.records
    hasSearched.value = true

    if (res.total === 0) {
      ElMessage.info('未找到匹配的记录')
    } else {
      ElMessage.success(`找到 ${res.total} 条匹配记录`)
    }
  } catch (error) {
    ElMessage.error('查询失败，请稍后重试')
  } finally {
    searching.value = false
  }
}

function selectRecord(record: ExternalRecordMatchItem) {
  selectedRecord.value = record
  currentStep.value = 1
}

async function handleSubmit() {
  if (!selectedRecord.value) return

  try {
    await submitDataClaim({
      data_source: searchForm.dataSource,
      external_record_id: selectedRecord.value.id,
      id_card: searchForm.idCard,
      name: selectedRecord.value.name
    })

    ElMessage.success('认领申请已提交')
    currentStep.value = 2
  } catch (error) {
    ElMessage.error('提交失败，请稍后重试')
  }
}

async function viewMyClaims() {
  showMyClaims.value = true
  try {
    const res = await getMyClaims()
    allClaims.value = res.claims
  } catch (error) {
    ElMessage.error('获取认领记录失败')
  }
}

function resetSearch() {
  searchForm.idCard = ''
  searchForm.dataSource = 'record1'
  matchedRecords.value = []
  selectedRecord.value = null
  hasSearched.value = false
  currentStep.value = 0
}

async function handleCancel(row: DataClaimRecord) {
  try {
    await ElMessageBox.confirm('确定要取消此认领申请吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await cancelClaim(row.id)
    ElMessage.success('已取消认领申请')

    // 刷新列表
    const res = await getMyClaims()
    allClaims.value = res.claims
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('取消失败，请稍后重试')
    }
  }
}

function goToActivate() {
  showMyClaims.value = false
  currentStep.value = 3
}

async function handleActivate(row: DataClaimRecord) {
  try {
    await activateClaim(row.id)
    ElMessage.success('数据激活成功')

    // 从列表中移除
    allClaims.value = allClaims.value.filter(c => c.id !== row.id)
  } catch (error) {
    ElMessage.error('激活失败，请稍后重试')
  }
}
</script>

<style scoped>
.data-claim {
  padding: 20px;
}

.claim-card {
  max-width: 1000px;
  margin: 0 auto;
}

.step-content {
  margin-top: 20px;
}
</style>
