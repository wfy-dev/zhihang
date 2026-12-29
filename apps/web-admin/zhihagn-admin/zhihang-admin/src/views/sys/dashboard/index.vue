<template>
  <div class="dashboard-container">
    <!-- 欢迎区域 -->
    <el-card class="welcome-card" shadow="hover">
      <div class="welcome-content">
        <div class="welcome-text">
          <h2>欢迎使用智行招聘管理系统</h2>
          <p>{{ welcomeMessage }}</p>
        </div>
        <div class="welcome-stats">
          <el-statistic title="今日活跃用户" :value="stats.activeUsers">
            <template #prefix>
              <el-icon><User /></el-icon>
            </template>
          </el-statistic>
          <el-statistic title="今日面试场次" :value="stats.interviewSessions">
            <template #prefix>
              <el-icon><VideoCamera /></el-icon>
            </template>
          </el-statistic>
          <el-statistic title="待处理投诉" :value="stats.pendingComplaints">
            <template #suffix>
              <el-badge :value="stats.pendingComplaints" type="danger" />
            </template>
          </el-statistic>
        </div>
      </div>
    </el-card>

    <!-- 快捷操作 -->
    <el-row :gutter="20" class="quick-actions">
      <el-col :span="6">
        <el-card shadow="hover" class="action-card">
          <el-icon class="action-icon" color="#409EFF"><UserFilled /></el-icon>
          <h3>求职者管理</h3>
          <p class="action-desc">查看和管理求职者信息</p>
          <el-button type="primary" round class="action-btn" @click="navigateTo('/sys/user/seeker')">进入管理</el-button>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="action-card">
          <el-icon class="action-icon" color="#67C23A"><OfficeBuilding /></el-icon>
          <h3>企业管理</h3>
          <p class="action-desc">审核和管理企业信息</p>
          <el-button type="success" round class="action-btn" @click="navigateTo('/sys/user/company/audit')">进入管理</el-button>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="action-card">
          <el-icon class="action-icon" color="#E6A23C"><Briefcase /></el-icon>
          <h3>岗位监控</h3>
          <p class="action-desc">监控岗位发布和状态</p>
          <el-button type="warning" round class="action-btn" @click="navigateTo('/sys/market/monitor')">进入监控</el-button>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="action-card">
          <el-icon class="action-icon" color="#F56C6C"><Warning /></el-icon>
          <h3>投诉仲裁</h3>
          <p class="action-desc">处理投诉和仲裁请求</p>
          <el-button type="danger" round class="action-btn" @click="navigateTo('/sys/complaint/list')">进入处理</el-button>
        </el-card>
      </el-col>
    </el-row>

    <!-- 数据概览 -->
    <el-row :gutter="20" class="data-overview">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最近7天用户增长趋势</span>
            </div>
          </template>
          <div class="chart-placeholder">
            <el-empty description="图表数据加载中..." v-if="!userGrowthData.length" />
            <div v-else class="chart-content">
              <div v-for="(item, index) in userGrowthData" :key="index" class="growth-item">
                <div class="growth-date">{{ item.date }}</div>
                <div class="growth-bar">
                  <el-progress 
                    :percentage="item.percentage" 
                    :color="getProgressColor(item.percentage)"
                  />
                </div>
                <div class="growth-count">{{ item.count }} 人</div>
              </div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>系统运行状态</span>
              <el-tag type="success" effect="dark">正常运行</el-tag>
            </div>
          </template>
          <div class="system-status">
            <div class="status-item">
              <span class="status-label">API Gateway</span>
              <el-tag type="success" size="small">正常</el-tag>
              <span class="status-value">45ms</span>
            </div>
            <div class="status-item">
              <span class="status-label">Auth Service</span>
              <el-tag type="success" size="small">正常</el-tag>
              <span class="status-value">32ms</span>
            </div>
            <div class="status-item">
              <span class="status-label">Database</span>
              <el-tag type="success" size="small">正常</el-tag>
              <span class="status-value">12ms</span>
            </div>
            <div class="status-item">
              <span class="status-label">Redis Cache</span>
              <el-tag type="success" size="small">正常</el-tag>
              <span class="status-value">8ms</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 最新动态 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>最近操作日志</span>
              <el-button type="primary" link @click="navigateTo('/sys/ops/audit')">查看更多</el-button>
            </div>
          </template>
          <el-timeline v-loading="logsLoading">
            <el-timeline-item 
              v-for="(log, index) in recentLogs" 
              :key="index"
              :timestamp="log.time"
              placement="top"
            >
              <el-card>
                <p><strong>{{ log.operator }}</strong> {{ log.action }}</p>
                <p class="log-detail">{{ log.detail }}</p>
              </el-card>
            </el-timeline-item>
            <el-empty v-if="!logsLoading && recentLogs.length === 0" description="暂无操作日志" />
          </el-timeline>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>待办事项</span>
              <el-badge :value="todos.length" type="primary" />
            </div>
          </template>
          <div class="todo-list">
            <div 
              v-for="(todo, index) in todos" 
              :key="index" 
              class="todo-item"
              @click="handleTodoClick(todo)"
            >
              <el-checkbox v-model="todo.completed" @click.stop />
              <span :class="{ 'todo-completed': todo.completed }">{{ todo.title }}</span>
              <el-tag :type="getTodoType(todo.priority)" size="small">{{ getPriorityText(todo.priority) }}</el-tag>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  User, VideoCamera, UserFilled, OfficeBuilding, Briefcase, Warning
} from '@element-plus/icons-vue'
import request from '@/utils/request'

const router = useRouter()

// 欢迎消息
const welcomeMessage = computed(() => {
  const hour = new Date().getHours()
  if (hour < 12) return '早上好，开始今天的工作吧！'
  if (hour < 18) return '下午好，祝您工作顺利！'
  return '晚上好，注意休息！'
})

// 统计数据
const stats = reactive({
  activeUsers: 0,
  interviewSessions: 0,
  pendingComplaints: 0
})

// 用户增长数据
const userGrowthData = ref([])

// 最近操作日志
const recentLogs = ref([])
const logsLoading = ref(false)

// 加载真实操作日志
const loadRecentLogs = async () => {
  logsLoading.value = true
  try {
    const res = await request({
      url: '/admin/ops/logs',
      method: 'get',
      params: {
        pageNum: 1,
        pageSize: 5
      }
    })
    
    if (res && res.records) {
      recentLogs.value = res.records.map(log => ({
        operator: log.operatorName || `用户${log.operatorId}`,
        action: getActionText(log.action),
        detail: getLogDetail(log),
        time: formatTimeAgo(log.createdAt)
      }))
    } else {
      // 如果API返回空，使用默认数据
      recentLogs.value = [
        {
          operator: '系统',
          action: '暂无操作记录',
          detail: '系统将自动记录所有管理员的操作行为',
          time: '刚刚'
        }
      ]
    }
  } catch (error) {
    console.error('加载操作日志失败:', error)
    // 出错时使用默认数据
    recentLogs.value = [
      {
        operator: '系统',
        action: '日志加载失败',
        detail: '请检查网络连接或联系管理员',
        time: '刚刚'
      }
    ]
  } finally {
    logsLoading.value = false
  }
}

// 获取操作类型文本
const getActionText = (action) => {
  const actionMap = {
    'company_audit': '审核了企业认证',
    'company_blacklist': '拉黑了企业',
    'account_freeze': '冻结了账号',
    'account_unfreeze': '解封了账号',
    'complaint_resolve': '处理了投诉',
    'job_ban': '封禁了岗位',
    'model_deploy': '部署了AI模型',
    'content_audit': '审核了内容',
    'user_create': '创建了用户',
    'role_assign': '分配了角色权限'
  }
  return actionMap[action] || `执行了操作(${action})`
}

// 获取日志详情
const getLogDetail = (log) => {
  if (log.targetType === 'company') {
    return `目标：企业ID=${log.targetId}`
  } else if (log.targetType === 'user') {
    return `目标：用户ID=${log.targetId}`
  } else if (log.targetType === 'job') {
    return `目标：岗位ID=${log.targetId}`
  } else if (log.targetType === 'complaint') {
    return `目标：投诉ID=${log.targetId}`
  }
  return log.details ? JSON.parse(log.details).reason || '' : ''
}

// 格式化相对时间
const formatTimeAgo = (timeStr) => {
  if (!timeStr) return '未知时间'
  
  const now = new Date()
  const target = new Date(timeStr.replace('T', ' ').replace('Z', ''))
  const diffMs = now - target
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)
  
  if (diffMins < 1) return '刚刚'
  if (diffMins < 60) return `${diffMins}分钟前`
  if (diffHours < 24) return `${diffHours}小时前`
  if (diffDays < 7) return `${diffDays}天前`
  return timeStr.substring(0, 16)
}

// 待办事项
const todos = ref([
  { id: 1, title: '审核5家新注册的企业认证', priority: 'high', completed: false, path: '/sys/company/audit' },
  { id: 2, title: '处理3起新的投诉举报', priority: 'high', completed: false, path: '/sys/complaint/list' },
  { id: 3, title: '查看本周面试安排', priority: 'medium', completed: false, path: '/sys/interview/schedule' },
  { id: 4, title: '更新岗位推荐算法模型', priority: 'low', completed: false, path: '/sys/ai/model/version' },
  { id: 5, title: '备份数据库', priority: 'medium', completed: true, path: '/sys/ops/backup' }
])

// 导航到指定路径
const navigateTo = (path) => {
  router.push(path)
}

// 获取进度条颜色
const getProgressColor = (percentage) => {
  if (percentage < 30) return '#67C23A'
  if (percentage < 70) return '#E6A23A'
  return '#F56C6C'
}

// 获取待办类型
const getTodoType = (priority) => {
  const types = { high: 'danger', medium: 'warning', low: 'info' }
  return types[priority] || 'info'
}

// 获取优先级文本
const getPriorityText = (priority) => {
  const texts = { high: '高', medium: '中', low: '低' }
  return texts[priority] || '低'
}

// 处理待办点击
const handleTodoClick = (todo) => {
  if (!todo.completed && todo.path) {
    navigateTo(todo.path)
  }
}

// 加载统计数据
const loadStats = async () => {
  try {
    // TODO: 调用真实API
    stats.activeUsers = 1256
    stats.interviewSessions = 48
    stats.pendingComplaints = 12
    
    // 模拟用户增长数据
    userGrowthData.value = [
      { date: '05-22', count: 156, percentage: 65 },
      { date: '05-23', count: 189, percentage: 78 },
      { date: '05-24', count: 134, percentage: 56 },
      { date: '05-25', count: 201, percentage: 84 },
      { date: '05-26', count: 178, percentage: 74 },
      { date: '05-27', count: 223, percentage: 93 },
      { date: '05-28', count: 198, percentage: 82 }
    ]
  } catch (error) {
    ElMessage.error('加载统计数据失败')
  }
}

onMounted(() => {
  loadStats()
  loadRecentLogs() // 加载真实操作日志
})
</script>

<style scoped lang="scss">
/* ============================================================
   📐 蓝图网格全局背景 (Blueprint Grid)
============================================================ */
.dashboard-container {
  min-height: calc(100vh - 84px);
  padding: 24px 32px;
  background-color: #f2f7fd;
  background-image: 
    linear-gradient(rgba(141, 185, 244, 0.15) 1px, transparent 1px),
    linear-gradient(90deg, rgba(141, 185, 244, 0.15) 1px, transparent 1px);
  background-size: 40px 40px;
  animation: fade-in-up 0.5s ease forwards;
}

/* ============================================================
   👋 顶部欢迎卡片 (Welcome Header)
============================================================ */
.welcome-card {
  margin-bottom: 24px;
  border: none;
  border-radius: 16px;
  box-shadow: 0 4px 24px rgba(32, 60, 107, 0.04);
  background: #ffffff;
  
  :deep(.el-card__body) {
    padding: 28px 36px;
  }
  
  .welcome-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .welcome-text {
      h2 {
        margin: 0 0 10px 0;
        font-size: 26px;
        font-weight: 850;
        color: #2c3e50;
        letter-spacing: 0.5px;
      }
      
      p {
        margin: 0;
        color: #7f8c8d;
        font-size: 15px;
        font-weight: 500;
      }
    }
    
    .welcome-stats {
      display: flex;
      gap: 50px;

      :deep(.el-statistic) {
        text-align: center;
        
        .el-statistic__head {
          font-size: 13px;
          color: #5c6b77;
          margin-bottom: 8px;
          font-weight: 600;
        }
        
        .el-statistic__content {
          font-size: 26px;
          font-weight: 800;
          color: #2c3e50;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 6px;
          
          .el-icon {
            font-size: 20px;
            color: #bdc3c7;
            font-weight: normal;
          }
        }
      }
    }
  }
}

/* ============================================================
   🎯 四宫格快捷操作 (Action Cards)
============================================================ */
.quick-actions {
  margin-bottom: 24px;
  
  .el-col {
    display: flex;
  }
  
  .action-card {
    flex: 1;
    text-align: center;
    border: none;
    border-radius: 16px;
    background: #ffffff;
    box-shadow: 0 4px 20px rgba(32, 60, 107, 0.03);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    
    :deep(.el-card__body) {
      padding: 36px 20px;
      display: flex;
      flex-direction: column;
      align-items: center;
      height: 100%;
    }
    
    &:hover {
      transform: translateY(-6px);
      box-shadow: 0 12px 30px rgba(32, 60, 107, 0.08);
    }
    
    .action-icon {
      font-size: 54px;
      margin-bottom: 20px;
    }
    
    h3 {
      margin: 0 0 8px 0;
      font-size: 18px;
      font-weight: 800;
      color: #2c3e50;
    }
    
    .action-desc {
      margin: 0 0 24px 0;
      font-size: 13px;
      color: #95a5a6;
      height: 39px; /* keep consistent height */
    }
    
    .action-btn {
      margin-top: auto;
      padding: 10px 28px;
      font-weight: 700;
      font-size: 14px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.1);
      transition: transform 0.2s;
      
      &:hover {
        transform: scale(1.05);
      }
    }
    
    /* Specific Button Gradients */
    :deep(.el-button--primary) {
      background: linear-gradient(135deg, #00c6ff 0%, #0072ff 100%);
      border: none;
      box-shadow: 0 4px 12px rgba(0, 114, 255, 0.3);
    }
    :deep(.el-button--success) {
      background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
      border: none;
      box-shadow: 0 4px 12px rgba(56, 239, 125, 0.3);
    }
    :deep(.el-button--warning) {
      background: linear-gradient(135deg, #fceabb 0%, #f8b500 100%);
      border: none;
      color: #fff;
      box-shadow: 0 4px 12px rgba(248, 181, 0, 0.3);
    }
    :deep(.el-button--danger) {
      background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
      border: none;
      box-shadow: 0 4px 12px rgba(255, 75, 43, 0.3);
    }
  }
}

/* ============================================================
   📈 底部数据与面板 (Bottom Panels)
============================================================ */
.data-overview, .el-row:last-child {
  margin-bottom: 24px;
  
  .el-card {
    border: none;
    border-radius: 16px;
    box-shadow: 0 4px 20px rgba(32, 60, 107, 0.03);
    height: 100%;
  }

  :deep(.el-card__header) {
    border-bottom: 1px solid #f1f4f8;
    padding: 18px 24px;
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 16px;
    font-weight: 800;
    color: #2c3e50;
    
    :deep(.el-tag) {
      border: none;
      font-weight: bold;
      border-radius: 20px;
      padding: 0 12px;
    }
  }
  
  /* 用户增长趋势条形图定制 */
  .chart-placeholder {
    padding: 10px 4px;
    
    .chart-content {
      .growth-item {
        display: flex;
        align-items: center;
        margin-bottom: 18px;
        
        .growth-date {
          width: 55px;
          font-size: 13px;
          font-weight: 600;
          color: #7f8c8d;
        }
        
        .growth-bar {
          flex: 1;
          font-size: 14px;
          color: #606266;
        }
        
        .status-value {
          width: 80px;
          text-align: right;
          font-size: 13px;
          color: #909399;
        }
      }
    }
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-weight: bold;
  }
  
  .log-detail {
    margin: 5px 0 0 0;
    font-size: 12px;
    color: #909399;
  }
  
  .todo-list {
    .todo-item {
      display: flex;
      align-items: center;
      padding: 12px;
      margin-bottom: 8px;
      background: #F5F7FA;
      border-radius: 4px;
      cursor: pointer;
      transition: all 0.3s;
      
      &:hover {
        background: #ECF5FF;
      }
      
      span {
        flex: 1;
        margin-left: 10px;
        font-size: 14px;
      }
      
      .todo-completed {
        text-decoration: line-through;
        color: #C0C4CC;
      }
    }
  }
}
</style>
