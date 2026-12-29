<template>
  <div class="agent-support-page" v-loading="loading">
    <section class="agent-hero">
      <div>
        <span class="hero-kicker">
          <el-icon><Cpu /></el-icon>
          Employment Agent Backbone
        </span>
        <h2>就业智能体支撑中心</h2>
        <p>公共就业数据、政策规则与三端智能服务能力的统一监测视图。</p>
      </div>
      <el-button type="primary" :loading="loading" @click="fetchOverview">
        <el-icon><DataAnalysis /></el-icon>
        刷新概览
      </el-button>
    </section>

    <section class="metric-grid">
      <article v-for="metric in metrics" :key="metric.label" class="metric-card">
        <el-icon><component :is="metric.icon" /></el-icon>
        <div>
          <span>{{ metric.label }}</span>
          <strong>{{ metric.value }}</strong>
        </div>
      </article>
    </section>

    <section class="content-grid">
      <div class="support-panel">
        <div class="panel-head">
          <div>
            <span>Key Groups</span>
            <h3>重点群体标签</h3>
          </div>
          <el-icon><TrendCharts /></el-icon>
        </div>
        <div class="group-list">
          <div v-for="group in keyGroups" :key="group.label" class="group-item">
            <span>{{ group.label }}</span>
            <strong>{{ group.value }}</strong>
          </div>
        </div>
      </div>

      <div class="support-panel">
        <div class="panel-head">
          <div>
            <span>Data Quality</span>
            <h3>数据质量提示</h3>
          </div>
          <el-icon><Warning /></el-icon>
        </div>
        <div class="note-list">
          <p v-for="note in overview.dataQualityNotes" :key="note">{{ note }}</p>
        </div>
      </div>
    </section>

    <section class="support-panel">
      <div class="panel-head">
        <div>
          <span>Policy Rules</span>
          <h3>政策精准推送规则</h3>
        </div>
        <el-icon><Medal /></el-icon>
      </div>
      <el-empty v-if="overview.policyRules.length === 0" description="暂无政策规则" :image-size="80" />
      <div v-else class="policy-grid">
        <article v-for="policy in overview.policyRules" :key="policy.policyId" class="policy-card">
          <div class="policy-head">
            <strong>{{ policy.title }}</strong>
            <el-tag type="success" effect="plain">{{ policy.targetGroup || '通用' }}</el-tag>
          </div>
          <p>{{ policy.benefits }}</p>
          <small>{{ policy.applyChannel || policy.sourceName }}</small>
        </article>
      </div>
    </section>

    <section class="support-panel">
      <div class="panel-head">
        <div>
          <span>Capabilities</span>
          <h3>智能服务闭环</h3>
        </div>
        <el-icon><MagicStick /></el-icon>
      </div>
      <div class="capability-flow">
        <div v-for="(capability, index) in overview.intelligentServiceCapabilities" :key="capability" class="flow-node">
          <span>{{ index + 1 }}</span>
          <strong>{{ capability }}</strong>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Cpu,
  DataAnalysis,
  DocumentChecked,
  FolderOpened,
  MagicStick,
  Medal,
  TrendCharts,
  Warning
} from '@element-plus/icons-vue'
import { getEmploymentAgentOverview } from '@/api/employmentAgent'

const loading = ref(false)
const overview = reactive({
  publicDataSummary: {},
  keyGroups: {},
  policyRules: [],
  dataQualityNotes: [],
  intelligentServiceCapabilities: []
})

const metrics = computed(() => [
  { label: '基础台账', value: overview.publicDataSummary.record1Total || 0, icon: FolderOpened },
  { label: '详细服务台账', value: overview.publicDataSummary.record2Total || 0, icon: DocumentChecked },
  { label: '政策规则', value: overview.publicDataSummary.enabledPolicyRules || 0, icon: Medal },
  { label: '已认领数据', value: overview.publicDataSummary.approvedClaims || 0, icon: MagicStick }
])

const keyGroups = computed(() => [
  { label: '高校毕业生', value: overview.keyGroups.collegeGraduates || 0 },
  { label: '登记失业', value: overview.keyGroups.registeredUnemployed || 0 },
  { label: '就业困难人员', value: overview.keyGroups.employmentDifficulty || 0 },
  { label: '有培训意愿', value: overview.keyGroups.trainingWilling || 0 }
])

const fetchOverview = async () => {
  loading.value = true
  try {
    const data = await getEmploymentAgentOverview()
    Object.assign(overview, {
      publicDataSummary: data?.publicDataSummary || {},
      keyGroups: data?.keyGroups || {},
      policyRules: data?.policyRules || [],
      dataQualityNotes: data?.dataQualityNotes || [],
      intelligentServiceCapabilities: data?.intelligentServiceCapabilities || []
    })
  } catch (error) {
    console.error('获取就业智能体支撑概览失败:', error)
    ElMessage.error(error.message || '获取就业智能体支撑概览失败')
  } finally {
    loading.value = false
  }
}

onMounted(fetchOverview)
</script>

<style scoped>
.agent-support-page {
  display: grid;
  gap: 18px;
  padding: 18px;
}

.agent-hero {
  display: flex;
  justify-content: space-between;
  gap: 18px;
  align-items: center;
  border: 1px solid rgba(37, 99, 255, 0.18);
  border-radius: 18px;
  padding: 20px;
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.1), rgba(0, 194, 168, 0.08)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.95), rgba(248, 251, 255, 0.88));
  box-shadow: var(--zh-shadow-strong);
}

.hero-kicker,
.panel-head span {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--zh-color-primary-strong);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0;
}

.agent-hero h2 {
  margin: 10px 0 0;
  color: var(--zh-text-primary);
  font-size: 30px;
  line-height: 1.2;
}

.agent-hero p,
.policy-card p,
.note-list p,
.policy-card small {
  margin: 8px 0 0;
  color: var(--zh-text-regular);
  line-height: 1.7;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.metric-card,
.support-panel {
  border: 1px solid rgba(37, 99, 255, 0.15);
  border-radius: 16px;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.94), rgba(248, 251, 255, 0.9)),
    var(--zh-gradient-card-soft);
  box-shadow: var(--zh-shadow-soft);
}

.metric-card {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 16px;
  transition: transform var(--zh-motion-base) var(--zh-easing-standard), box-shadow var(--zh-motion-base) var(--zh-easing-standard);
}

.metric-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--zh-shadow-medium);
}

.metric-card .el-icon {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  display: inline-grid;
  place-items: center;
  color: #fff;
  background: var(--zh-gradient-brand-main);
  box-shadow: 0 12px 24px rgba(37, 99, 255, 0.22);
}

.metric-card span,
.group-item span {
  display: block;
  color: var(--zh-text-secondary);
  font-size: 13px;
}

.metric-card strong {
  display: block;
  margin-top: 4px;
  color: var(--zh-text-primary);
  font-size: 26px;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 18px;
}

.support-panel {
  padding: 18px;
}

.panel-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
  color: var(--zh-color-primary-strong);
}

.panel-head h3 {
  margin: 4px 0 0;
  color: var(--zh-text-primary);
  font-size: 18px;
}

.group-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-top: 14px;
}

.group-item {
  border-radius: 12px;
  padding: 14px;
  background: rgba(37, 99, 255, 0.08);
}

.group-item strong {
  display: block;
  margin-top: 4px;
  color: var(--zh-color-primary-strong);
  font-size: 24px;
}

.note-list {
  display: grid;
  gap: 10px;
  margin-top: 12px;
}

.note-list p {
  border-radius: 12px;
  padding: 12px;
  background: rgba(255, 176, 32, 0.14);
}

.policy-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 14px;
}

.policy-card {
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 14px;
  padding: 14px;
  background: rgba(255, 255, 255, 0.72);
}

.policy-head {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: flex-start;
}

.policy-head strong {
  color: var(--zh-text-primary);
}

.capability-flow {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
  margin-top: 14px;
}

.flow-node {
  display: flex;
  align-items: center;
  gap: 10px;
  border-radius: 14px;
  padding: 14px;
  background: linear-gradient(135deg, rgba(37, 99, 255, 0.09), rgba(0, 194, 168, 0.08));
}

.flow-node span {
  width: 28px;
  height: 28px;
  display: inline-grid;
  place-items: center;
  border-radius: 50%;
  color: #fff;
  background: var(--zh-gradient-button-primary);
  font-weight: 800;
}

.flow-node strong {
  color: var(--zh-text-primary);
  line-height: 1.4;
}

@media (max-width: 1080px) {
  .metric-grid,
  .capability-flow {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .content-grid,
  .policy-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .agent-support-page {
    padding: 12px;
  }

  .agent-hero {
    align-items: stretch;
    flex-direction: column;
  }

  .metric-grid,
  .group-list,
  .capability-flow {
    grid-template-columns: 1fr;
  }
}
</style>
