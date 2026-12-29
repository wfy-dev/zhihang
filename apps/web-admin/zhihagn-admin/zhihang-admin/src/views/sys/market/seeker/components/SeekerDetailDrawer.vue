<template>
  <el-drawer
    v-model="visible"
    title="求职者数字化扩展画像"
    size="60%"
    destroy-on-close
  >
    <div v-loading="loading" class="drawer-body" v-if="detailData">
      <!-- 基本信息 -->
      <div class="profile-header">
        <el-avatar :size="64">{{ detailData.realName?.[0] || detailData.username?.[0] }}</el-avatar>
        <div class="header-info">
          <h3>{{ detailData.realName || detailData.username }}</h3>
          <p>{{ detailData.email }} | {{ detailData.phone }}</p>
          <div class="status-tags">
            <el-tag :type="getStatusType(detailData.status)">{{ getStatusText(detailData.status) }}</el-tag>
            <el-tag :type="getActivityType(detailData.activityLevel)">{{ getActivityText(detailData.activityLevel) }}</el-tag>
          </div>
        </div>
      </div>

      <el-divider />

      <!-- 数据概览 -->
      <el-row :gutter="20" class="stats-row">
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-label">注册时间</div>
            <div class="stat-value">{{ formatTime(detailData.createdAt) }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-label">学历</div>
            <div class="stat-value">{{ detailData.education || '-' }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-label">学校</div>
            <div class="stat-value">{{ detailData.school || '-' }}</div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-item">
            <div class="stat-label">专业</div>
            <div class="stat-value">{{ detailData.major || '-' }}</div>
          </div>
        </el-col>
      </el-row>

      <el-divider />

      <!-- AI面试能力雷达 -->
      <div class="section-title">AI面试·五维能力雷达快照</div>
      <div ref="radarChartRef" class="radar-chart-box"></div>

      <el-divider />

      <!-- 简历解析结果 -->
      <div class="section-title">结构化简历解析结果</div>
      <div class="resume-json-box">
        <el-scrollbar height="300px">
          <div class="parsed-content">
            <div class="json-item"><strong>求职意向:</strong> {{ getJobIntention() }}</div>
            
            <div class="json-item" style="margin-top: 16px;"><strong>核心技术栈:</strong></div>
            <div class="skills-tags">
              <el-tag v-for="skill in getSkillsList()" :key="skill" size="small" type="info">
                {{ skill }}
              </el-tag>
              <span v-if="getSkillsList().length === 0" style="color: #909399;">暂无数据</span>
            </div>
            
            <div class="json-item" style="margin-top: 16px;"><strong>项目经验:</strong></div>
            <div class="projects-list">
              <div v-for="(project, index) in getProjectsList()" :key="index" class="project-item">
                <div class="project-name">{{ index + 1 }}. {{ project.name || project.projectName || '-' }}</div>
                <div class="project-desc">{{ project.description || project.projectDesc || '-' }}</div>
              </div>
              <div v-if="getProjectsList().length === 0" style="color: #909399; padding: 8px;">暂无数据</div>
            </div>
          </div>
        </el-scrollbar>
      </div>
    </div>
  </el-drawer>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import { getSeekerDetail } from '@/api/seeker'

const props = defineProps({
  modelValue: Boolean,
  userData: Object
})

const emit = defineEmits(['update:modelValue'])

const visible = ref(false)
const loading = ref(false)
const radarChartRef = ref(null)
const detailData = ref(null)
let myChart = null

// 监听visible变化
watch(() => props.modelValue, async (val) => {
  visible.value = val
  if (val && props.userData) {
    await fetchDetailData()
  }
})

watch(visible, (val) => {
  emit('update:modelValue', val)
})

// 获取详情数据
const fetchDetailData = async () => {
  loading.value = true
  try {
    const userId = props.userData.userId || props.userData.user_id
    
    // 获取详情（活跃度信息已包含在详情接口中）
    const detailRes = await getSeekerDetail(userId)
    
    // 注意：request.js 拦截器已经剥离了外层，detailRes 就是 data
    if (detailRes) {
      detailData.value = detailRes
      
      // 初始化雷达图
      nextTick(() => {
        initRadarChart()
      })
    } else {
      ElMessage.error('获取详情失败')
    }
  } catch (error) {
    console.error('获取求职者详情失败:', error)
    ElMessage.error('获取详情失败')
  } finally {
    loading.value = false
  }
}

// 初始化雷达图
const initRadarChart = () => {
  if (!radarChartRef.value) return
  
  // 如果已经存在图表实例，先销毁
  if (myChart) {
    myChart.dispose()
  }
  
  myChart = echarts.init(radarChartRef.value)

  // 从后端数据获取雷达图数据，如果没有则使用默认值
  const abilityJson = detailData.value?.abilityRadarJson || {}
  const scores = [
    abilityJson.professionalSkill || 85,
    abilityJson.projectExperience || 78,
    abilityJson.communication || 92,
    abilityJson.learningAbility || 88,
    abilityJson.stressResistance || 75
  ]

  const option = {
    tooltip: {
      trigger: 'item'
    },
    radar: {
      indicator: [
        { name: '专业技能', max: 100 },
        { name: '项目经验', max: 100 },
        { name: '沟通表达', max: 100 },
        { name: '学习能力', max: 100 },
        { name: '抗压能力', max: 100 }
      ],
      axisName: { 
        color: '#1D2129',
        fontSize: 12,
        fontWeight: 'bold'
      },
      splitArea: {
        areaStyle: { 
          color: ['#F4F8FF', '#FFFFFF']
        }
      },
      splitLine: { 
        lineStyle: { 
          color: '#E5E6EB' 
        } 
      },
      center: ['50%', '50%'],
      radius: '65%'
    },
    series: [
      {
        name: '能力快照评估',
        type: 'radar',
        data: [
          {
            value: scores,
            name: '综合能力分'
          }
        ],
        itemStyle: { 
          color: '#2C68FF'
        },
        lineStyle: {
          width: 2,
          color: '#2C68FF'
        },
        areaStyle: { 
          color: 'rgba(44, 104, 255, 0.2)' 
        },
        symbol: 'circle',
        symbolSize: 6
      }
    ]
  }

  myChart.setOption(option)
  
  // 响应式调整
  window.addEventListener('resize', () => {
    if (myChart) {
      myChart.resize()
    }
  })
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
    frozen: '冻结',
    banned: '封禁',
    deleted: '已注销'
  }
  return map[status] || status
}

// 活跃度类型
const getActivityType = (level) => {
  const map = {
    high: 'success',
    medium: '',
    low: 'warning'
  }
  return map[level] || 'info'
}

// 活跃度文本
const getActivityText = (level) => {
  const map = {
    high: '高活跃',
    medium: '中活跃',
    low: '低活跃'
  }
  return map[level] || level
}

// 时间格式化
const formatTime = (time) => {
  if (!time) return '-'
  return new Date(time).toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
}

// 解析简历JSON
const parseResume = () => {
  if (!detailData.value?.resumeParsedJson) return null
  try {
    return typeof detailData.value.resumeParsedJson === 'string' 
      ? JSON.parse(detailData.value.resumeParsedJson)
      : detailData.value.resumeParsedJson
  } catch (e) {
    console.error('解析简历JSON失败:', e)
    return null
  }
}

// 获取技能标签列表
const getSkillsList = () => {
  const resume = parseResume()
  if (!resume) return []
  return resume.skills || resume.technicalSkills || []
}

// 获取项目经验列表
const getProjectsList = () => {
  const resume = parseResume()
  if (!resume) return []
  return resume.projects || resume.projectExperience || []
}

// 获取求职意向
const getJobIntention = () => {
  const resume = parseResume()
  if (!resume) return '-'
  return resume.jobIntention || resume.desiredPosition || detailData.value?.desiredCity || '-'
}
</script>

<style scoped>
.drawer-body { 
  padding: 20px;
}

.profile-header { 
  display: flex; 
  align-items: center; 
  gap: 20px;
}

.header-info { 
  flex: 1;
}

.header-info h3 { 
  margin: 0 0 8px 0; 
  color: var(--zh-text-primary); 
  font-size: 20px;
}

.header-info p { 
  margin: 0 0 12px 0; 
  color: var(--zh-text-regular); 
  font-size: 14px; 
}

.status-tags {
  display: flex;
  gap: 8px;
}

.stats-row {
  margin: 20px 0;
}

.stat-item {
  text-align: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 4px;
}

.stat-label {
  font-size: 12px;
  color: #86909c;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 14px;
  font-weight: 500;
  color: #1d2129;
}

.section-title {
  font-size: 16px;
  font-weight: bold;
  color: var(--zh-text-primary);
  margin: 20px 0 16px 0;
  padding-left: 12px;
  border-left: 4px solid var(--zh-color-primary);
}

.radar-chart-box { 
  width: 100%; 
  height: 400px;
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.resume-json-box {
  border: 1px solid var(--zh-border-color);
  border-radius: 8px;
  padding: 20px;
  background-color: #fff;
}

.parsed-content {
  font-size: 14px;
}

.json-item { 
  margin-bottom: 16px; 
  line-height: 1.8;
}

.skills-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.projects-list {
  margin-top: 12px;
}

.project-item {
  padding: 16px;
  margin-bottom: 12px;
  background: #f5f7fa;
  border-radius: 6px;
  border-left: 4px solid var(--zh-color-primary);
}

.project-name {
  font-weight: bold;
  color: var(--zh-text-primary);
  margin-bottom: 8px;
  font-size: 15px;
}

.project-desc {
  color: var(--zh-text-regular);
  font-size: 14px;
  line-height: 1.6;
}
</style>
