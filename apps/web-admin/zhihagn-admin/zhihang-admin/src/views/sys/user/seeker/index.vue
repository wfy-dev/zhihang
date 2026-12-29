<template>
  <div class="seeker-monitor-container">
    <!-- 搜索筛选区 -->
    <el-card class="search-card">
      <el-form :model="searchForm" inline>
        <el-form-item label="姓名/用户名">
          <el-input 
            v-model="searchForm.keyword" 
            placeholder="请输入姓名或用户名" 
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="院校">
          <el-input 
            v-model="searchForm.school" 
            placeholder="请输入毕业院校（模糊搜索）" 
            clearable
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="学历">
          <el-select v-model="searchForm.education" placeholder="全部学历" clearable style="width: 140px">
            <el-option label="学士" value="bachelor" />
            <el-option label="硕士" value="master" />
            <el-option label="博士" value="doctor" />
            <el-option label="大专" value="college" />
          </el-select>
        </el-form-item>
        <el-form-item label="注册时间">
          <el-date-picker
            v-model="searchForm.registerDate"
            type="datetimerange"
            range-separator="至"
            start-placeholder="开始时间"
            end-placeholder="结束时间"
            value-format="YYYY-MM-DDTHH:mm:ss.SSSZ"
            style="width: 360px"
          />
        </el-form-item>
        <el-form-item label="活跃度等级">
          <el-select v-model="searchForm.activityLevel" placeholder="全部等级" clearable style="width: 140px">
            <el-option label="高活跃" value="high" />
            <el-option label="中活跃" value="medium" />
            <el-option label="低活跃" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item label="行为次数阈值">
          <el-input-number 
            v-model="searchForm.minBehaviorCount" 
            :min="0" 
            :max="9999"
            placeholder="输入阈值"
            controls-position="right"
            style="width: 140px"
          />
        </el-form-item>
        <el-form-item label="账号状态">
          <el-select v-model="searchForm.status" placeholder="全部状态" clearable style="width: 140px">
            <el-option label="正常" value="active" />
            <el-option label="已冻结" value="frozen" />
            <el-option label="永久封禁" value="banned" />
            <el-option label="已注销" value="deleted" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">搜索</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 数据表格区 -->
    <el-card class="table-card">
      <template #header>
        <div class="card-header">
          <span>求职者列表</span>
          <div class="header-actions">
            <el-button 
              v-auth="'sys:seeker:status'"
              type="warning" 
              size="small" 
              @click="handleAutoUnfreeze"
            >
              <el-icon><Refresh /></el-icon>
              手动触发自动解封
            </el-button>
            <el-button type="primary" size="small" @click="handleExport">导出数据</el-button>
          </div>
        </div>
      </template>
      <el-table :data="tableData" style="width: 100%" v-loading="loading" border>
        <el-table-column prop="user_id" label="UID" width="80" align="center" />
        <el-table-column prop="username" label="用户名" width="120" show-overflow-tooltip />
        <el-table-column prop="real_name" label="真实姓名" width="100" />
        <el-table-column prop="school" label="毕业院校" min-width="150" show-overflow-tooltip />
        <el-table-column prop="education" label="最高学历" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ getEducationText(row.education) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="账号状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="注册时间" width="170" align="center">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="14天活跃度" width="110" align="center">
          <template #default="{ row }">
            <el-rate 
              v-model="row.activity_score" 
              disabled 
              show-score 
              text-color="#ff9900"
              score-template="{value}分"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="380" fixed="right">
          <template #default="{ row }">
            <!-- 查看画像链接 -->
            <el-button size="small" type="primary" link @click="handleView(row)">查看画像</el-button>
            
            <!-- 行为记录 -->
            <el-button size="small" link @click="handleBehavior(row)">行为记录</el-button>
            
            <!-- 操作日志 -->
            <el-button size="small" link @click="handleOperationLogs(row)">操作日志</el-button>
            
            <!-- 风控按钮组（带权限控制） -->
            <template v-if="row.status === 'active' || row.status === 'frozen'">
              <el-button 
                v-auth="'sys:seeker:status'"
                size="small" 
                :type="row.status === 'active' ? 'warning' : 'success'"
                link
                @click="handleAccountToggle(row)"
              >
                {{ row.status === 'active' ? '冻结' : '解封' }}
              </el-button>
            </template>
            
            <!-- 更多操作下拉菜单 -->
            <el-dropdown 
              v-auth="'sys:seeker:status'"
              @command="(cmd) => handleMoreActions(cmd, row)"
              style="margin-left: 8px"
            >
              <el-button size="small" link>
                更多<el-icon class="el-icon--right"><arrow-down /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="detect">
                    <span style="color: #E6A23C">⚡ 异常检测</span>
                  </el-dropdown-item>
                  <el-dropdown-item command="freeze" v-if="row.status !== 'frozen'" divided>
                    <span style="color: #F56C6C">永久封禁</span>
                  </el-dropdown-item>
                  <el-dropdown-item command="delete" v-if="row.status !== 'deleted'" divided>
                    <span style="color: #909399">注销账号</span>
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.page"
          v-model:page-size="pagination.size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSearch"
          @current-change="handleSearch"
        />
      </div>
    </el-card>

    <!-- 用户画像抽屉 -->
    <SeekerDetailDrawer v-model="detailDrawerVisible" :user-data="currentUser" />

    <!-- 行为记录抽屉 -->
    <el-drawer v-model="behaviorDrawerVisible" title="用户行为时光轴" size="700px">
      <el-timeline>
        <el-timeline-item
          v-for="(behavior, index) in behaviorRecords"
          :key="index"
          :timestamp="formatTime(behavior.time)"
          placement="top"
          :type="getBehaviorType(behavior.type)"
        >
          <el-card>
            <div class="behavior-content">
              <div class="behavior-title">{{ behavior.title }}</div>
              <div class="behavior-detail">{{ behavior.detail }}</div>
              <div class="behavior-meta">
                <span v-if="behavior.duration !== '-'">⏱️ 停留时长：{{ behavior.duration }}</span>
              </div>
            </div>
          </el-card>
        </el-timeline-item>
      </el-timeline>
      
      <!-- 空状态 -->
      <el-empty v-if="behaviorRecords.length === 0" description="暂无行为记录" />
    </el-drawer>

    <!-- 操作日志抽屉 -->
    <el-drawer v-model="operationLogDrawerVisible" title="账号操作日志" size="800px">
      <el-table :data="operationLogs" style="width: 100%" border>
        <el-table-column label="操作时间" width="170" align="center">
          <template #default="{ row }">
            {{ formatTime(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作员" width="120" align="center">
          <template #default="{ row }">
            <el-tag size="small" type="info">{{ row.operatorType === 'admin' ? '管理员' : '系统' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作类型" width="120" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="getOperationType(row.action)">{{ getOperationText(row.action) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作详情" min-width="200">
          <template #default="{ row }">
            {{ getOperationDetail(row) }}
          </template>
        </el-table-column>
        <el-table-column label="IP地址" width="140" align="center">
          <template #default="{ row }">
            {{ row.ipAddress || '-' }}
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 空状态 -->
      <el-empty v-if="operationLogs.length === 0" description="暂无操作日志" />
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown, Refresh } from '@element-plus/icons-vue'
import SeekerDetailDrawer from '../../market/seeker/components/SeekerDetailDrawer.vue'
import { getSeekerPage, changeAccountStatus, getSeekerTimeline, detectAbnormalBehavior, triggerAutoUnfreeze, getSeekerOperationLogs } from '@/api/seeker'

// 搜索表单
const searchForm = reactive({
  keyword: '',              // 用户名/真实姓名（模糊搜索）
  school: '',               // 毕业高校名称
  education: '',            // 最高学历（Bachelor/Master/PhD）
  status: '',               // 账户状态（active/frozen/banned）
  registerDate: [],         // 注册时间区间
  activityLevel: '',        // 活跃度等级（low/medium/high）
  minBehaviorCount: null    // 自定义行为次数阈值
})

// 加载状态
const loading = ref(false)

// 分页
const pagination = reactive({
  page: 1,
  size: 20,
  total: 0
})

// 表格数据
const tableData = ref([])

// 用户画像抽屉
const detailDrawerVisible = ref(false)
const currentUser = ref(null)

// 行为记录抽屉
const behaviorDrawerVisible = ref(false)
const behaviorRecords = ref([])

// 操作日志抽屉
const operationLogDrawerVisible = ref(false)
const operationLogs = ref([])

// 获取数据
const fetchData = async () => {
  loading.value = true
  try {
    // 构建请求参数（7种筛选条件）
    const params = {
      pageNum: pagination.page,
      pageSize: pagination.size,
      username: searchForm.keyword || undefined,           // 用户名/真实姓名模糊搜索
      school: searchForm.school || undefined,              // 毕业高校名称筛选
      education: searchForm.education || undefined,        // 最高学历高精筛选
      status: searchForm.status || undefined,              // 账户状态分类检索
      activityLevel: searchForm.activityLevel || undefined,// 活跃度等级筛选
      minBehaviorCount: searchForm.minBehaviorCount || undefined // 自定义行为次数阈值
    }
    
    // 处理注册时间区间筛选
    if (searchForm.registerDate && searchForm.registerDate.length === 2) {
      params.startTime = searchForm.registerDate[0]  // ISO 8601 格式
      params.endTime = searchForm.registerDate[1]
    }
    
    const res = await getSeekerPage(params)
    
    // 注意：request.js 拦截器已经剥离了外层，res 就是 data
    if (res && res.records) {
      // 转换后端数据格式为前端展示格式
      tableData.value = (res.records || []).map(item => ({
        user_id: item.userId,
        username: item.username,
        real_name: item.realName || '-',
        school: item.school || '-',
        education: item.education || '-',
        status: item.status,
        created_at: item.createdAt,
        activity_score: calculateActivityScore(item.currentStatus), // 根据活跃度等级计算评分
        desired_job: item.desiredJobTitle || '-',  // 期望职位
        // 保留原始数据供详情使用
        _raw: item
      }))
      pagination.total = res.total || 0
    } else {
      ElMessage.error('获取数据失败')
    }
  } catch (error) {
    console.error('获取求职者列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

// 重置
const handleReset = () => {
  Object.assign(searchForm, {
    keyword: '',
    school: '',
    education: '',
    status: '',
    registerDate: [],
    activityLevel: '',
    minBehaviorCount: null
  })
  handleSearch()
}

// 导出
const handleExport = () => {
  ElMessage.success('导出功能开发中...')
}

// 手动触发自动解封
const handleAutoUnfreeze = async () => {
  try {
    await ElMessageBox.confirm(
      '确认要立即执行冻结到期账号的自动解封检查吗？\n系统将扫描所有冻结到期时间已过的账号并自动解封。',
      '手动触发自动解封',
      {
        confirmButtonText: '开始执行',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--warning'
      }
    )
    
    // 调用API
    const res = await triggerAutoUnfreeze()
    
    // res 已经是 data，直接判断
    if (res !== undefined && res !== null) {
      const unfrozenCount = res || 0
      ElMessage.success(`自动解封完成，共解封 ${unfrozenCount} 个账号`)
      fetchData() // 刷新列表
    } else {
      ElMessage.error('执行失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('自动解封失败:', error)
      ElMessage.error('执行失败')
    }
  }
}

// 查看用户画像
const handleView = async (row) => {
  // 传递完整的原始数据给抽屉组件
  currentUser.value = row._raw || row
  detailDrawerVisible.value = true
}

// 查看行为记录
const handleBehavior = async (row) => {
  try {
    const userId = row.user_id
    const res = await getSeekerTimeline(userId)
    
    // res 已经是 data（数组）
    if (res && Array.isArray(res)) {
      // 转换行为日志格式（后端已返回 targetName）
      behaviorRecords.value = res.map(item => ({
        type: mapActionType(item.actionType),
        title: getActionTitle(item.actionType, item.targetType),
        detail: getActionDetail(item),
        duration: item.durationSeconds ? `${item.durationSeconds}秒` : '-',
        time: item.actionTime
      }))
      behaviorDrawerVisible.value = true
    } else {
      ElMessage.error('获取行为记录失败')
    }
  } catch (error) {
    console.error('获取行为记录失败:', error)
    ElMessage.error('获取行为记录失败')
  }
}

// 查看操作日志
const handleOperationLogs = async (row) => {
  try {
    const userId = row.user_id
    const res = await getSeekerOperationLogs(userId)
    
    // res 已经是 data（数组）
    if (res && Array.isArray(res)) {
      operationLogs.value = res
      operationLogDrawerVisible.value = true
    } else {
      ElMessage.error('获取操作日志失败')
    }
  } catch (error) {
    console.error('获取操作日志失败:', error)
    ElMessage.error('获取操作日志失败')
  }
}

// 映射行为类型
const mapActionType = (actionType) => {
  const map = {
    login: 'login',
    apply: 'apply',
    view: 'view',
    interview: 'interview',
    profile: 'profile',
    search: 'view',
    favorite: 'view'
  }
  return map[actionType] || 'view'
}

// 获取行为标题
const getActionTitle = (actionType, targetType) => {
  const titles = {
    login: '用户登录',
    apply: '投递简历',
    view: '浏览岗位',
    interview: '参加面试',
    profile: '更新简历',
    search: '搜索岗位',
    favorite: '收藏岗位'
  }
  return titles[actionType] || actionType
}

// 获取行为详情
const getActionDetail = (item) => {
  // 后端已返回 targetName，直接使用
  const targetName = item.targetName || '-'
  
  const details = {
    login: '用户登录系统',
    apply: `投递岗位：${targetName}`,
    view: `浏览岗位：${targetName}`,
    interview: `AI面试：${targetName}`,
    profile: '更新了个人资料',
    search: `搜索关键词：${targetName}`,
    favorite: `收藏岗位：${targetName}`,
    company_view: `查看公司：${targetName}`,
    resource_view: `浏览资源：${targetName}`,
    experience_view: `查看面经：${targetName}`
  }
  return details[item.actionType] || `${item.actionType}：${targetName}`
}

// 状态类型
const getStatusType = (status) => {
  const map = {
    active: 'success',
    frozen: 'warning',
    banned: 'danger',
    deleted: 'info'
  }
  return map[status] || 'info'
}

// 状态文本
const getStatusText = (status) => {
  const map = {
    active: '正常',
    frozen: '已冻结',
    banned: '永久封禁',
    deleted: '已注销'
  }
  return map[status] || status
}

// 行为类型
const getBehaviorType = (type) => {
  const map = {
    login: 'success',
    apply: 'primary',
    view: '',
    interview: 'warning',
    profile: 'info'
  }
  return map[type] || ''
}

// 操作类型颜色
const getOperationType = (action) => {
  const map = {
    freeze: 'warning',      // 冻结 - 橙色
    unfreeze: 'success',    // 解封 - 绿色
    ban: 'danger',          // 封禁 - 红色
    delete: 'info',         // 注销 - 灰色
    auto_unfreeze: 'success' // 自动解封 - 绿色
  }
  return map[action] || ''
}

// 操作类型文本
const getOperationText = (action) => {
  const map = {
    freeze: '冻结',
    unfreeze: '解封',
    ban: '永久封禁',
    delete: '注销',
    auto_unfreeze: '自动解封'
  }
  return map[action] || action
}

// 操作详情
const getOperationDetail = (item) => {
  const details = {
    freeze: `冻结账号，冻结天数：${item.details?.freezeDays || '-'}天`,
    unfreeze: '手动解封账号',
    ban: '永久封禁账号（不可逆）',
    delete: '注销账号（不可逆）',
    auto_unfreeze: `系统自动解封（冻结到期）`
  }
  return details[item.action] || item.details?.description || '-'
}

// 时间格式化
const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 学历文本
const getEducationText = (education) => {
  const map = {
    bachelor: '学士',
    master: '硕士',
    doctor: '博士',
    college: '大专'
  }
  return map[education] || education || '-'
}

// 计算活跃度评分（0-5分）
const calculateActivityScore = (activityLevel) => {
  if (!activityLevel) return 0
  // 根据活跃度等级转换为评分
  const levelMap = {
    high: 5,    // 高活跃 → 5分
    medium: 3,  // 中活跃 → 3分
    low: 1      // 低活跃 → 1分
  }
  return levelMap[activityLevel] || 0
}

// 账号状态切换（冻结/解封）
const handleAccountToggle = async (row) => {
  try {
    const isFreeze = row.status === 'active'
    const action = isFreeze ? '冻结' : '解封'
    
    // 如果是冻结操作，询问冻结天数
    let freezeDays = 0
    if (isFreeze) {
      try {
        const { value } = await ElMessageBox.prompt(
          '请输入冻结天数',
          '冻结设置',
          {
            confirmButtonText: '确定',
            cancelButtonText: '取消',
            inputPattern: /^[1-9]\d*$/,
            inputErrorMessage: '请输入有效的天数',
            inputValue: '7'
          }
        )
        freezeDays = parseInt(value)
      } catch {
        return // 用户取消
      }
    } else {
      await ElMessageBox.confirm(
        `确认要${action}该账号吗？`,
        '操作确认',
        {
          confirmButtonText: '确定',
          cancelButtonText: '取消',
          type: 'warning'
        }
      )
    }
    
    // 调用API
    const actionMap = {
      freeze: 'freeze',
      unfreeze: 'unfreeze'
    }
    
    await changeAccountStatus({
      userId: row.user_id,
      action: actionMap[isFreeze ? 'freeze' : 'unfreeze'],
      reason: isFreeze ? `冻结${freezeDays}天` : '手动解封',
      frozenExpire: isFreeze ? new Date(Date.now() + freezeDays * 24 * 60 * 60 * 1000).toISOString() : undefined
    })
    
    // 只要没有抛出异常，就说明操作成功
    ElMessage.success(`${action}成功`)
    fetchData() // 刷新列表
  } catch (error) {
    if (error !== 'cancel') {
      console.error('账号操作失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 更多操作处理（异常检测/封禁/注销）
const handleMoreActions = async (command, row) => {
  try {
    // 异常检测操作
    if (command === 'detect') {
      await ElMessageBox.confirm(
        `确认要对用户「${row.username}」进行异常行为检测吗？\n系统将分析其行为模式并生成预警报告。`,
        '异常行为检测',
        {
          confirmButtonText: '开始检测',
          cancelButtonText: '取消',
          type: 'warning',
          confirmButtonClass: 'el-button--warning'
        }
      )
      
      // 调用API
      await detectAbnormalBehavior(row.user_id)
      
      ElMessage.success('异常检测完成，请查看预警中心')
      // 可选：跳转到预警中心页面
      // router.push('/sys/ops/alert')
      return
    }
    
    // 封禁/注销操作
    const actions = {
      freeze: '永久封禁',
      delete: '注销'
    }
    
    const action = actions[command]
    
    // 二次确认
    await ElMessageBox.confirm(
      `⚠️ ${action}是不可逆操作！确认要${action}该账号吗？`,
      '高危操作确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'error',
        confirmButtonClass: 'el-button--danger'
      }
    )
    
    // 调用API
    const actionMap = {
      freeze: 'freeze',
      delete: 'delete'
    }
    
    await changeAccountStatus({
      userId: row.user_id,
      action: actionMap[command],
      reason: action === '永久封禁' ? '严重违规永久封禁' : '用户申请注销'
    })
    
    // 只要没有抛出异常，就说明操作成功
    ElMessage.success(`${action}成功`)
    fetchData() // 刷新列表
  } catch (error) {
    if (error !== 'cancel') {
      console.error('账号操作失败:', error)
      ElMessage.error('操作失败')
    }
  }
}

// 初始化
onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.seeker-monitor-container {
  padding: 20px;
  background-color: var(--zh-bg-body);
}

.search-card {
  margin-bottom: 20px;
}

.table-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.header-actions {
  display: flex;
  gap: 12px;
  align-items: center;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.behavior-content {
  .behavior-title {
    font-weight: 500;
    color: var(--zh-text-primary);
    margin-bottom: 8px;
  }

  .behavior-detail {
    color: var(--zh-text-regular);
    margin-bottom: 8px;
  }

  .behavior-meta {
    display: flex;
    gap: 16px;
    font-size: 12px;
    color: var(--zh-text-secondary);
    
    span {
      display: flex;
      align-items: center;
      gap: 4px;
    }
  }
}

/* 响应式调整 */
@media (max-width: 768px) {
  .seeker-monitor-container {
    padding: 10px;
  }
  
  .el-form--inline .el-form-item {
    margin-bottom: 10px;
  }
}
</style>
