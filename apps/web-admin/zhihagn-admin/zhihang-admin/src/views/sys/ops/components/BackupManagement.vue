<template>
  <div class="backup-management">
    <!-- Tab切换 -->
    <el-tabs v-model="activeTab" type="border-card">
      <!-- 备份管理 -->
      <el-tab-pane label="备份管理" name="backups">
        <!-- 备份统计 -->
        <el-row :gutter="16" class="stats-row">
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value">{{ stats.totalBackups }}</div>
                <div class="stat-label">总备份数</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value hot">{{ stats.hotBackups }}</div>
                <div class="stat-label">热备份</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value cold">{{ stats.coldBackups }}</div>
                <div class="stat-label">冷备份</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value">{{ stats.totalSize }} GB</div>
                <div class="stat-label">总存储量</div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 操作按钮 -->
        <div class="toolbar">
          <el-button type="primary" @click="showCreateDialog">
            <el-icon><Plus /></el-icon>
            创建备份任务
          </el-button>
          <el-button @click="loadBackups">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>

        <!-- 筛选条件 -->
        <el-form :inline="true" :model="queryParams" class="filter-form">
          <el-form-item label="备份类型">
            <el-select v-model="queryParams.backupType" placeholder="全部类型" clearable style="width: 120px">
              <el-option label="全量备份" value="full" />
              <el-option label="增量备份" value="incremental" />
            </el-select>
          </el-form-item>
          <el-form-item label="存储类型">
            <el-select v-model="queryParams.storageType" placeholder="全部类型" clearable style="width: 120px">
              <el-option label="热备份" value="hot" />
              <el-option label="冷备份" value="cold" />
            </el-select>
          </el-form-item>
          <el-form-item label="备份状态">
            <el-select v-model="queryParams.status" placeholder="全部状态" clearable style="width: 120px">
              <el-option label="待执行" value="pending" />
              <el-option label="执行中" value="running" />
              <el-option label="成功" value="success" />
              <el-option label="失败" value="failed" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleQuery">查询</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>

        <!-- 备份列表 -->
        <el-table :data="backups" v-loading="loading" border>
          <el-table-column prop="backupId" label="备份ID" width="90" align="center" />
          <el-table-column prop="backupName" label="备份名称" min-width="180" show-overflow-tooltip />
          <el-table-column prop="backupType" label="类型" width="100" align="center">
            <template #default="scope">
              <el-tag :type="scope.row.backupType === 'full' ? 'primary' : 'info'" size="small">
                {{ scope.row.backupType === 'full' ? '全量' : '增量' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="storageType" label="存储" width="80" align="center">
            <template #default="scope">
              <el-tag :type="scope.row.storageType === 'hot' ? 'warning' : ''" size="small">
                {{ scope.row.storageType === 'hot' ? '热备' : '冷备' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="backupScope" label="范围" width="100" align="center">
            <template #default="scope">
              {{ getScopeText(scope.row.backupScope) }}
            </template>
          </el-table-column>
          <el-table-column prop="fileSize" label="大小" width="100" align="center">
            <template #default="scope">
              {{ formatFileSize(scope.row.fileSize) }}
            </template>
          </el-table-column>
          <el-table-column prop="status" label="状态" width="100" align="center">
            <template #default="scope">
              <el-tag :type="getStatusType(scope.row.status)">
                {{ getStatusText(scope.row.status) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="operatorName" label="执行人" width="100" align="center" />
          <el-table-column prop="startTime" label="开始时间" width="170" align="center" />
          <el-table-column prop="endTime" label="完成时间" width="170" align="center">
            <template #default="scope">
              {{ scope.row.endTime || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right" align="center">
            <template #default="scope">
              <el-button
                v-if="scope.row.status === 'success'"
                link
                type="primary"
                size="small"
                @click="handleRestore(scope.row)"
              >
                恢复
              </el-button>
              <el-button
                link
                type="info"
                size="small"
                @click="handleViewDetail(scope.row)"
              >
                详情
              </el-button>
              <el-button
                link
                type="danger"
                size="small"
                @click="handleDelete(scope.row)"
              >
                删除
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="pagination.pageNum"
            v-model:page-size="pagination.pageSize"
            :total="pagination.total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="loadBackups"
            @current-change="loadBackups"
          />
        </div>
      </el-tab-pane>

      <!-- 恢复测试历史 -->
      <el-tab-pane label="恢复测试历史" name="tests">
        <!-- 测试统计 -->
        <el-row :gutter="16" class="stats-row">
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value">{{ testStats.totalCount }}</div>
                <div class="stat-label">总测试次数</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value success">{{ testStats.successCount }}</div>
                <div class="stat-label">成功次数</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value failed">{{ testStats.failedCount }}</div>
                <div class="stat-label">失败次数</div>
              </div>
            </el-card>
          </el-col>
          <el-col :span="6">
            <el-card shadow="hover">
              <div class="stat-item">
                <div class="stat-value">{{ testStats.successRate }}</div>
                <div class="stat-label">成功率</div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <!-- 操作按钮 -->
        <div class="toolbar">
          <el-button type="primary" @click="showTestTriggerDialog">
            <el-icon><VideoPlay /></el-icon>
            手动触发测试
          </el-button>
          <el-button @click="loadTestList">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>

        <!-- 筛选条件 -->
        <el-form :inline="true" :model="testQueryParams" class="filter-form">
          <el-form-item label="测试类型">
            <el-select v-model="testQueryParams.testType" placeholder="全部类型" clearable style="width: 120px">
              <el-option label="自动测试" value="auto" />
              <el-option label="手动测试" value="manual" />
              <el-option label="定时测试" value="scheduled" />
            </el-select>
          </el-form-item>
          <el-form-item label="测试状态">
            <el-select v-model="testQueryParams.testStatus" placeholder="全部状态" clearable style="width: 120px">
              <el-option label="待执行" value="pending" />
              <el-option label="执行中" value="running" />
              <el-option label="成功" value="success" />
              <el-option label="失败" value="failed" />
              <el-option label="已取消" value="cancelled" />
            </el-select>
          </el-form-item>
          <el-form-item label="完整性检查">
            <el-select v-model="testQueryParams.dataIntegrityCheck" placeholder="全部" clearable style="width: 140px">
              <el-option label="通过" :value="true" />
              <el-option label="未通过" :value="false" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleTestQuery">查询</el-button>
            <el-button @click="handleTestReset">重置</el-button>
          </el-form-item>
        </el-form>

        <!-- 测试列表 -->
        <el-table :data="testList" v-loading="testLoading" border>
          <el-table-column prop="testId" label="测试ID" width="90" align="center" />
          <el-table-column prop="backupId" label="备份ID" width="100" align="center" />
          <el-table-column prop="testType" label="测试类型" width="100" align="center">
            <template #default="scope">
              <el-tag :type="getTestTypeTag(scope.row.testType)" size="small">
                {{ getTestTypeText(scope.row.testType) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="testStatus" label="测试状态" width="100" align="center">
            <template #default="scope">
              <el-tag :type="getTestStatusType(scope.row.testStatus)">
                {{ getTestStatusText(scope.row.testStatus) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="startTime" label="开始时间" width="170" align="center" />
          <el-table-column prop="endTime" label="结束时间" width="170" align="center">
            <template #default="scope">
              {{ scope.row.endTime || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="durationSeconds" label="耗时(秒)" width="100" align="center">
            <template #default="scope">
              {{ scope.row.durationSeconds || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="dataIntegrityCheck" label="完整性检查" width="120" align="center">
            <template #default="scope">
              <el-tag v-if="scope.row.dataIntegrityCheck" type="success" size="small">通过</el-tag>
              <el-tag v-else-if="scope.row.dataIntegrityCheck === false" type="danger" size="small">未通过</el-tag>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column prop="checksumMatch" label="校验和匹配" width="120" align="center">
            <template #default="scope">
              <el-tag v-if="scope.row.checksumMatch" type="success" size="small">匹配</el-tag>
              <el-tag v-else-if="scope.row.checksumMatch === false" type="danger" size="small">不匹配</el-tag>
              <span v-else>-</span>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150" fixed="right" align="center">
            <template #default="scope">
              <el-button
                link
                type="primary"
                size="small"
                @click="handleViewTestDetail(scope.row)"
              >
                详情
              </el-button>
              <el-button
                v-if="scope.row.testStatus === 'pending'"
                link
                type="danger"
                size="small"
                @click="handleCancelTest(scope.row)"
              >
                取消
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="testPagination.pageNum"
            v-model:page-size="testPagination.pageSize"
            :total="testPagination.total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="loadTestList"
            @current-change="loadTestList"
          />
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 创建备份对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="创建备份任务"
      width="500px"
    >
      <el-form :model="createForm" :rules="createRules" ref="createFormRef" label-width="100px">
        <el-form-item label="备份名称" prop="backupName">
          <el-input v-model="createForm.backupName" placeholder="请输入备份名称" />
        </el-form-item>
        <el-form-item label="备份类型" prop="backupType">
          <el-radio-group v-model="createForm.backupType">
            <el-radio label="full">全量备份</el-radio>
            <el-radio label="incremental">增量备份</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="存储类型" prop="storageType">
          <el-radio-group v-model="createForm.storageType">
            <el-radio label="hot">热备份(快速恢复)</el-radio>
            <el-radio label="cold">冷备份(长期归档)</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备份范围" prop="backupScope">
          <el-checkbox-group v-model="createForm.backupScopeList">
            <el-checkbox label="database">数据库</el-checkbox>
            <el-checkbox label="file">文件存储</el-checkbox>
            <el-checkbox label="config">系统配置</el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="保留天数" prop="retentionDays">
          <el-input-number v-model="createForm.retentionDays" :min="1" :max="365" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="confirmCreate">
          立即执行
        </el-button>
      </template>
    </el-dialog>

    <!-- 恢复备份确认对话框 -->
    <el-dialog
      v-model="restoreDialogVisible"
      title="恢复备份"
      width="500px"
    >
      <el-alert
        title="警告: 恢复操作将覆盖现有数据!"
        type="error"
        :closable="false"
        show-icon
        style="margin-bottom: 16px"
      />
      <el-form :model="restoreForm" label-width="100px">
        <el-form-item label="备份名称">
          <div>{{ currentBackup?.backupName }}</div>
        </el-form-item>
        <el-form-item label="备份时间">
          <div>{{ currentBackup?.startTime }}</div>
        </el-form-item>
        <el-form-item label="备份大小">
          <div>{{ formatFileSize(currentBackup?.fileSize) }}</div>
        </el-form-item>
        <el-form-item label="确认覆盖" required>
          <el-checkbox v-model="restoreForm.confirmOverwrite">
            我已知晓风险,确认覆盖现有数据
          </el-checkbox>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="restoreDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="restoring" @click="confirmRestore">
          确认恢复
        </el-button>
      </template>
    </el-dialog>

    <!-- 备份详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="备份详情"
      width="600px"
    >
      <el-descriptions :column="2" border v-if="currentBackup">
        <el-descriptions-item label="备份ID">{{ currentBackup.backupId }}</el-descriptions-item>
        <el-descriptions-item label="备份名称">{{ currentBackup.backupName }}</el-descriptions-item>
        <el-descriptions-item label="备份类型">
          {{ currentBackup.backupType === 'full' ? '全量备份' : '增量备份' }}
        </el-descriptions-item>
        <el-descriptions-item label="存储类型">
          {{ currentBackup.storageType === 'hot' ? '热备份' : '冷备份' }}
        </el-descriptions-item>
        <el-descriptions-item label="备份范围">
          {{ getScopeText(currentBackup.backupScope) }}
        </el-descriptions-item>
        <el-descriptions-item label="文件大小">
          {{ formatFileSize(currentBackup.fileSize) }}
        </el-descriptions-item>
        <el-descriptions-item label="压缩格式">{{ currentBackup.compressionFormat || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备份状态">
          <el-tag :type="getStatusType(currentBackup.status)">
            {{ getStatusText(currentBackup.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="开始时间" :span="2">{{ currentBackup.startTime }}</el-descriptions-item>
        <el-descriptions-item label="完成时间" :span="2">{{ currentBackup.endTime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="保留天数">{{ currentBackup.retentionDays }} 天</el-descriptions-item>
        <el-descriptions-item label="过期时间">{{ currentBackup.expireAt || '-' }}</el-descriptions-item>
        <el-descriptions-item label="执行人">{{ currentBackup.operatorName }}</el-descriptions-item>
        <el-descriptions-item label="备注说明" :span="2">{{ currentBackup.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 手动触发测试对话框 -->
    <el-dialog
      v-model="testTriggerDialogVisible"
      title="手动触发恢复测试"
      width="500px"
    >
      <el-form :model="triggerForm" label-width="100px">
        <el-form-item label="选择备份">
          <el-select v-model="triggerForm.backupId" placeholder="请选择要测试的备份" style="width: 100%">
            <el-option
              v-for="backup in backups"
              :key="backup.backupId"
              :label="backup.backupName"
              :value="backup.backupId"
            />
          </el-select>
        </el-form-item>
        <el-alert
          title="提示: 恢复测试将在隔离环境中执行，不会影响现有数据。"
          type="info"
          :closable="false"
          show-icon
        />
      </el-form>
      <template #footer>
        <el-button @click="testTriggerDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="triggering" @click="confirmTriggerTest">
          开始测试
        </el-button>
      </template>
    </el-dialog>

    <!-- 测试详情对话框 -->
    <el-dialog
      v-model="testDetailDialogVisible"
      title="测试详情"
      width="700px"
    >
      <el-descriptions :column="2" border v-if="currentTest">
        <el-descriptions-item label="测试ID">{{ currentTest.testId }}</el-descriptions-item>
        <el-descriptions-item label="备份ID">{{ currentTest.backupId }}</el-descriptions-item>
        <el-descriptions-item label="测试类型">
          {{ getTestTypeText(currentTest.testType) }}
        </el-descriptions-item>
        <el-descriptions-item label="测试状态">
          <el-tag :type="getTestStatusType(currentTest.testStatus)">
            {{ getTestStatusText(currentTest.testStatus) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="开始时间" :span="2">{{ currentTest.startTime }}</el-descriptions-item>
        <el-descriptions-item label="结束时间" :span="2">{{ currentTest.endTime || '-' }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ currentTest.durationSeconds ? currentTest.durationSeconds + '秒' : '-' }}</el-descriptions-item>
        <el-descriptions-item label="检查表数">{{ currentTest.tablesChecked || '-' }}</el-descriptions-item>
        <el-descriptions-item label="通过表数">{{ currentTest.tablesPassed || '-' }}</el-descriptions-item>
        <el-descriptions-item label="检查记录数">{{ currentTest.recordsChecked || '-' }}</el-descriptions-item>
        <el-descriptions-item label="完整性检查">
          <el-tag v-if="currentTest.dataIntegrityCheck" type="success">通过</el-tag>
          <el-tag v-else-if="currentTest.dataIntegrityCheck === false" type="danger">未通过</el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="校验和匹配">
          <el-tag v-if="currentTest.checksumMatch" type="success">匹配</el-tag>
          <el-tag v-else-if="currentTest.checksumMatch === false" type="danger">不匹配</el-tag>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="错误信息" :span="2" v-if="currentTest.errorMessage">
          <el-text type="danger">{{ currentTest.errorMessage }}</el-text>
        </el-descriptions-item>
      </el-descriptions>
      
      <!-- 测试报告 -->
      <div v-if="currentTest && currentTest.testReport" class="test-report">
        <h4>测试报告</h4>
        <pre>{{ formatJson(currentTest.testReport) }}</pre>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh, VideoPlay } from '@element-plus/icons-vue'
import {
  getBackupList,
  createBackup,
  restoreBackup,
  deleteBackup,
  getBackupStatistics,
  getBackupTestList,
  getBackupTestDetail,
  triggerManualTest,
  cancelBackupTest,
  getBackupTestStatistics
} from '@/api/opsAlert'

// Tab切换
const activeTab = ref('backups')

// 统计数据
const stats = reactive({
  totalBackups: 0,
  hotBackups: 0,
  coldBackups: 0,
  totalSize: 0
})

// 测试统计数据
const testStats = reactive({
  totalCount: 0,
  successCount: 0,
  failedCount: 0,
  successRate: '0%'
})

// 查询参数
const queryParams = reactive({
  backupType: '',
  storageType: '',
  status: ''
})

// 分页
const pagination = reactive({
  pageNum: 1,
  pageSize: 10,
  total: 0
})

// 备份列表
const loading = ref(false)
const backups = ref([])

// 对话框
const createDialogVisible = ref(false)
const restoreDialogVisible = ref(false)
const detailDialogVisible = ref(false)

const creating = ref(false)
const restoring = ref(false)

const currentBackup = ref(null)

const createFormRef = ref(null)
const createForm = reactive({
  backupName: '',
  backupType: 'full',
  storageType: 'hot',
  backupScopeList: ['database'],
  retentionDays: 30
})

const createRules = {
  backupName: [{ required: true, message: '请输入备份名称', trigger: 'blur' }],
  backupType: [{ required: true, message: '请选择备份类型', trigger: 'change' }],
  storageType: [{ required: true, message: '请选择存储类型', trigger: 'change' }],
  backupScopeList: [{ required: true, message: '请选择备份范围', trigger: 'change' }]
}

const restoreForm = reactive({
  confirmOverwrite: false
})

// 加载备份列表
const loadBackups = async () => {
  loading.value = true
  try {
    const res = await getBackupList({
      ...queryParams,
      pageNum: pagination.pageNum,
      pageSize: pagination.pageSize
    })
    
    console.log('📥 备份列表响应:', res)
    
    // request.js已经剥离了外层，res直接就是data
    if (res && res.records) {
      backups.value = Array.isArray(res.records) ? res.records : []
      pagination.total = res.total || 0
      
      console.log(`✅ 加载成功 - 第${pagination.pageNum}页, 共${pagination.total}条记录`)
    } else {
      console.warn('⚠️ 响应格式异常:', res)
      backups.value = []
      pagination.total = 0
    }
  } catch (error) {
    console.error('❌ 加载备份列表失败:', error)
    ElMessage.error('加载备份列表失败')
    backups.value = []
  } finally {
    loading.value = false
  }
}

// 加载统计数据
const loadStatistics = async () => {
  try {
    const res = await getBackupStatistics()
    
    console.log('📊 备份统计响应:', res)
    
    // request.js已经剥离了外层，res直接就是data
    if (res) {
      Object.assign(stats, res)
      console.log('✅ 统计数据已更新:', stats)
    }
  } catch (error) {
    console.error('❌ 加载统计数据失败:', error)
  }
}

// 查询
const handleQuery = () => {
  pagination.pageNum = 1
  loadBackups()
}

// 重置
const handleReset = () => {
  Object.assign(queryParams, {
    backupType: '',
    storageType: '',
    status: ''
  })
  handleQuery()
}

// 显示创建对话框
const showCreateDialog = () => {
  createFormRef.value?.resetFields()
  Object.assign(createForm, {
    backupName: '',
    backupType: 'full',
    storageType: 'hot',
    backupScopeList: ['database'],
    retentionDays: 30
  })
  createDialogVisible.value = true
}

// 确认创建
const confirmCreate = async () => {
  await createFormRef.value.validate()

  creating.value = true
  try {
    await createBackup({
      ...createForm,
      backupScope: createForm.backupScopeList.join(',')
    })
    ElMessage.success('备份任务已创建')
    createDialogVisible.value = false
    loadBackups()
    loadStatistics()
  } catch (error) {
    console.error('创建备份失败:', error)
  } finally {
    creating.value = false
  }
}

// 恢复备份
const handleRestore = (row) => {
  currentBackup.value = row
  restoreForm.confirmOverwrite = false
  restoreDialogVisible.value = true
}

// 确认恢复
const confirmRestore = async () => {
  if (!restoreForm.confirmOverwrite) {
    ElMessage.warning('请确认覆盖风险')
    return
  }
  restoring.value = true
  try {
    await restoreBackup({
      backupId: currentBackup.value.backupId,
      confirmOverwrite: true
    })
    ElMessage.success('备份恢复任务已提交')
    restoreDialogVisible.value = false
    loadBackups()
  } catch (error) {
    console.error('恢复备份失败:', error)
  } finally {
    restoring.value = false
  }
}

// 查看详情
const handleViewDetail = (row) => {
  currentBackup.value = row
  detailDialogVisible.value = true
}

// 删除备份
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除此备份? 此操作不可恢复!', '警告', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteBackup(row.backupId)
    ElMessage.success('备份已删除')
    loadBackups()
    loadStatistics()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除备份失败:', error)
    }
  }
}

// 辅助函数
const getScopeText = (scope) => {
  if (!scope) return '-'
  const map = {
    'database': '数据库',
    'file': '文件',
    'config': '配置'
  }
  return scope.split(',').map(s => map[s] || s).join('+')
}

const formatFileSize = (sizeMB) => {
  if (!sizeMB) return '0 MB'
  if (sizeMB >= 1024) {
    return `${(sizeMB / 1024).toFixed(2)} GB`
  }
  return `${sizeMB.toFixed(2)} MB`
}

const getStatusType = (status) => {
  const map = {
    'pending': 'info',
    'running': 'warning',
    'success': 'success',
    'failed': 'danger'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待执行',
    'running': '执行中',
    'success': '成功',
    'failed': '失败'
  }
  return map[status] || status
}

// ==================== 测试相关变量和方法 ====================

// 测试查询参数
const testQueryParams = reactive({
  testType: '',
  testStatus: '',
  dataIntegrityCheck: undefined,
  checksumMatch: undefined
})

// 测试分页
const testPagination = reactive({
  pageNum: 1,
  pageSize: 10,
  total: 0
})

// 测试列表
const testLoading = ref(false)
const testList = ref([])

// 测试对话框
const testTriggerDialogVisible = ref(false)
const testDetailDialogVisible = ref(false)
const triggering = ref(false)
const currentTest = ref(null)

const triggerForm = reactive({
  backupId: null
})

// 加载测试列表
const loadTestList = async () => {
  testLoading.value = true
  try {
    const res = await getBackupTestList({
      ...testQueryParams,
      pageNum: testPagination.pageNum,
      pageSize: testPagination.pageSize
    })
    if (res.code === 200) {
      testList.value = res.data.records || []
      testPagination.total = res.data.total || 0
    }
  } catch (error) {
    console.error('加载测试列表失败:', error)
  } finally {
    testLoading.value = false
  }
}

// 加载测试统计
const loadTestStatistics = async () => {
  try {
    const res = await getBackupTestStatistics()
    if (res.code === 200) {
      Object.assign(testStats, res.data)
    }
  } catch (error) {
    console.error('加载测试统计失败:', error)
  }
}

// 测试查询
const handleTestQuery = () => {
  testPagination.pageNum = 1
  loadTestList()
}

// 测试重置
const handleTestReset = () => {
  Object.assign(testQueryParams, {
    testType: '',
    testStatus: '',
    dataIntegrityCheck: undefined,
    checksumMatch: undefined
  })
  handleTestQuery()
}

// 显示触发测试对话框
const showTestTriggerDialog = () => {
  triggerForm.backupId = null
  testTriggerDialogVisible.value = true
}

// 确认触发测试
const confirmTriggerTest = async () => {
  if (!triggerForm.backupId) {
    ElMessage.warning('请选择要测试的备份')
    return
  }
  
  triggering.value = true
  try {
    const res = await triggerManualTest(triggerForm.backupId)
    if (res.code === 200) {
      ElMessage.success('测试任务已提交')
      testTriggerDialogVisible.value = false
      loadTestList()
      loadTestStatistics()
    }
  } catch (error) {
    console.error('触发测试失败:', error)
  } finally {
    triggering.value = false
  }
}

// 查看测试详情
const handleViewTestDetail = async (row) => {
  try {
    const res = await getBackupTestDetail(row.testId)
    if (res.code === 200) {
      currentTest.value = res.data
      testDetailDialogVisible.value = true
    }
  } catch (error) {
    console.error('获取测试详情失败:', error)
  }
}

// 取消测试
const handleCancelTest = async (row) => {
  try {
    await ElMessageBox.confirm('确认取消此测试?', '提示', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await cancelBackupTest(row.testId)
    ElMessage.success('测试已取消')
    loadTestList()
    loadTestStatistics()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('取消测试失败:', error)
    }
  }
}

// 获取测试类型标签
const getTestTypeTag = (type) => {
  const map = {
    'auto': '',
    'manual': 'primary',
    'scheduled': 'success'
  }
  return map[type] || ''
}

// 获取测试类型文本
const getTestTypeText = (type) => {
  const map = {
    'auto': '自动测试',
    'manual': '手动测试',
    'scheduled': '定时测试'
  }
  return map[type] || type
}

// 获取测试状态类型
const getTestStatusType = (status) => {
  const map = {
    'pending': 'info',
    'running': 'warning',
    'success': 'success',
    'failed': 'danger',
    'cancelled': 'info'
  }
  return map[status] || 'info'
}

// 获取测试状态文本
const getTestStatusText = (status) => {
  const map = {
    'pending': '待执行',
    'running': '执行中',
    'success': '成功',
    'failed': '失败',
    'cancelled': '已取消'
  }
  return map[status] || status
}

// 格式化JSON
const formatJson = (jsonStr) => {
  try {
    return JSON.stringify(JSON.parse(jsonStr), null, 2)
  } catch {
    return jsonStr
  }
}

onMounted(() => {
  loadBackups()
  loadStatistics()
  loadTestList()
  loadTestStatistics()
})
</script>

<style scoped lang="scss">
.backup-management {
  .stats-row {
    margin-bottom: 20px;

    .stat-item {
      text-align: center;

      .stat-value {
        font-size: 28px;
        font-weight: bold;
        color: #303133;

        &.hot {
          color: #e6a23c;
        }

        &.cold {
          color: #409eff;
        }

        &.success {
          color: #67c23a;
        }

        &.failed {
          color: #f56c6c;
        }
      }

      .stat-label {
        font-size: 14px;
        color: #909399;
        margin-top: 8px;
      }
    }
  }

  .toolbar {
    margin-bottom: 16px;
  }

  .filter-form {
    margin-bottom: 16px;
  }

  .pagination-wrapper {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }

  .test-report {
    margin-top: 20px;
    
    h4 {
      margin-bottom: 10px;
      color: #303133;
    }
    
    pre {
      background-color: #f5f7fa;
      padding: 16px;
      border-radius: 4px;
      overflow-x: auto;
      font-size: 13px;
      line-height: 1.6;
    }
  }
}
</style>
