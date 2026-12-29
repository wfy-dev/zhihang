<script setup lang="ts">
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Aim, Connection, DocumentChecked, Location, MagicStick, Medal, Promotion, TrendCharts } from '@element-plus/icons-vue'
import {
  chatWithJobseekerAgent,
  type EmploymentJobRecommendation,
  type JobseekerAgentResponse,
} from '../../services/employmentAgent'

const loading = ref(false)
const message = ref('我想找一份离家近的会计工作，最好在贵阳，薪资6k到9k，可以参加培训')
const result = ref<JobseekerAgentResponse | null>(null)

const intentSummary = computed(() => {
  const intent = result.value?.intent
  if (!intent) return []
  return [
    { label: '岗位意向', value: intent.role_keywords.join('、') || '未识别' },
    { label: '城市偏好', value: intent.city || '不限' },
    { label: '薪资期望', value: formatSalaryRange(intent.salary_min, intent.salary_max) },
    { label: '通勤偏好', value: intent.commute_preference ? '优先就近' : '常规匹配' },
  ]
})

const profileTags = computed(() => result.value?.skill_profile.public_tags ?? [])
const dataSources = computed(() => result.value?.data_sources ?? [])

const runAgent = async () => {
  const text = message.value.trim()
  if (!text) {
    ElMessage.warning('请先输入求职意向。')
    return
  }
  loading.value = true
  try {
    result.value = await chatWithJobseekerAgent({
      message: text,
      top_n: 6,
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '就业智能体调用失败。')
  } finally {
    loading.value = false
  }
}

const formatSalaryRange = (min: number | null, max: number | null) => {
  if (!min && !max) return '不限'
  if (min && max && min !== max) return `${min} - ${max}`
  return String(min || max)
}

const formatJobSalary = (job: EmploymentJobRecommendation) => {
  if (!job.salary_min && !job.salary_max) return '面议'
  return formatSalaryRange(job.salary_min, job.salary_max)
}

const scoreType = (score: number): 'success' | 'warning' | 'info' => {
  if (score >= 75) return 'success'
  if (score >= 50) return 'warning'
  return 'info'
}

void runAgent()
</script>

<template>
  <section class="agent-page" v-loading="loading">
    <div class="agent-hero">
      <div class="agent-copy">
        <span class="hero-kicker">
          <el-icon><MagicStick /></el-icon>
          Employment Agent
        </span>
        <h3>求职者助手</h3>
        <p>{{ result?.reply || '正在读取你的求职意向、平台画像与公共就业数据。' }}</p>
      </div>
      <div class="agent-console">
        <el-input
          v-model="message"
          type="textarea"
          :rows="4"
          resize="none"
          placeholder="我想找一份离家近的会计工作..."
        />
        <div class="console-actions">
          <el-button @click="message = '我想找一份离家近的会计工作，最好在贵阳，薪资6k到9k，可以参加培训'">
            会计
          </el-button>
          <el-button @click="message = '我想在深圳找Java后端开发，最好15k以上，能提升Spring和Redis能力'">
            后端
          </el-button>
          <el-button type="primary" :loading="loading" @click="runAgent">
            <el-icon><Promotion /></el-icon>
            开始匹配
          </el-button>
        </div>
      </div>
    </div>

    <div class="insight-grid">
      <div class="insight-panel">
        <div class="panel-title">
          <el-icon><Aim /></el-icon>
          <span>意图解析</span>
        </div>
        <div class="intent-list">
          <div v-for="item in intentSummary" :key="item.label" class="intent-item">
            <span>{{ item.label }}</span>
            <strong>{{ item.value }}</strong>
          </div>
        </div>
      </div>

      <div class="insight-panel">
        <div class="panel-title">
          <el-icon><Connection /></el-icon>
          <span>技能画像</span>
        </div>
        <div class="tag-cloud">
          <el-tag v-for="skill in result?.skill_profile.skills" :key="skill" effect="plain">{{ skill }}</el-tag>
          <el-tag v-for="tag in profileTags" :key="tag" type="success" effect="plain">{{ tag }}</el-tag>
          <span v-if="!result?.skill_profile.skills.length && !profileTags.length" class="muted">暂无显式技能标签</span>
        </div>
      </div>

      <div class="insight-panel">
        <div class="panel-title">
          <el-icon><DocumentChecked /></el-icon>
          <span>数据来源</span>
        </div>
        <div class="source-list">
          <span v-for="source in dataSources" :key="source">{{ source }}</span>
        </div>
      </div>
    </div>

    <div class="content-grid">
      <section class="recommend-section">
        <div class="section-head">
          <div>
            <span class="section-kicker">Job Matching</span>
            <h4>智能岗位推荐</h4>
          </div>
          <el-icon><Location /></el-icon>
        </div>
        <el-empty v-if="!result?.recommended_jobs.length" description="暂无岗位推荐" :image-size="80" />
        <div v-else class="job-list">
          <article v-for="job in result.recommended_jobs" :key="job.job_id" class="job-item">
            <div class="job-main">
              <div>
                <h5>{{ job.title }}</h5>
                <p>{{ job.company_name || '未填写公司' }} · {{ job.city || '城市待定' }} · {{ formatJobSalary(job) }}</p>
              </div>
              <el-tag :type="scoreType(job.match_score)" size="large">{{ job.match_score }}%</el-tag>
            </div>
            <div class="reason-list">
              <span v-for="reason in job.match_reasons" :key="reason">{{ reason }}</span>
            </div>
            <div v-if="job.gap_notes.length" class="gap-list">
              <span v-for="gap in job.gap_notes" :key="gap">{{ gap }}</span>
            </div>
          </article>
        </div>
      </section>

      <aside class="side-stack">
        <section class="recommend-section compact">
          <div class="section-head">
            <div>
              <span class="section-kicker">Policy Push</span>
              <h4>政策精准推送</h4>
            </div>
            <el-icon><Medal /></el-icon>
          </div>
          <el-empty v-if="!result?.policies.length" description="暂无匹配政策" :image-size="70" />
          <article v-for="policy in result?.policies" :key="policy.policy_id || policy.title" class="policy-item">
            <div class="policy-head">
              <strong>{{ policy.title }}</strong>
              <el-tag type="success" effect="plain">{{ policy.target_group || '通用' }}</el-tag>
            </div>
            <p>{{ policy.benefits }}</p>
            <small>{{ policy.apply_channel }}</small>
          </article>
        </section>

        <section class="recommend-section compact">
          <div class="section-head">
            <div>
              <span class="section-kicker">Career Path</span>
              <h4>职业发展辅助</h4>
            </div>
            <el-icon><TrendCharts /></el-icon>
          </div>
          <el-empty v-if="!result?.career_actions.length" description="暂无行动建议" :image-size="70" />
          <article v-for="action in result?.career_actions" :key="action.title" class="action-item">
            <el-tag :type="action.priority === 'high' ? 'danger' : action.priority === 'medium' ? 'warning' : 'info'" effect="light">
              {{ action.priority }}
            </el-tag>
            <div>
              <strong>{{ action.title }}</strong>
              <p>{{ action.description }}</p>
            </div>
          </article>
        </section>
      </aside>
    </div>
  </section>
</template>

<style scoped>
.agent-page {
  display: grid;
  gap: 16px;
}

.agent-hero {
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(320px, 0.72fr);
  gap: 16px;
  align-items: stretch;
  border: 1px solid rgba(37, 99, 255, 0.2);
  border-radius: 18px;
  padding: 18px;
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.1), rgba(0, 194, 168, 0.08)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.94), rgba(248, 251, 255, 0.88));
  box-shadow: var(--zh-shadow-strong);
  overflow: hidden;
}

.agent-copy {
  min-height: 210px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.hero-kicker,
.section-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: var(--zh-color-primary-strong);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0;
}

.agent-copy h3 {
  margin: 10px 0 0;
  font-size: 34px;
  line-height: 1.15;
}

.agent-copy p {
  margin: 10px 0 0;
  max-width: 620px;
  color: var(--zh-color-text-secondary);
  font-size: 15px;
  line-height: 1.8;
}

.agent-console {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 12px;
  border: 1px solid rgba(37, 99, 255, 0.15);
  border-radius: 16px;
  padding: 14px;
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(16px);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.78);
}

.console-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  flex-wrap: wrap;
}

.insight-grid {
  display: grid;
  grid-template-columns: 1.1fr 1fr 1fr;
  gap: 12px;
}

.insight-panel,
.recommend-section {
  border: var(--zh-border-base);
  border-radius: var(--zh-radius-lg);
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.94), rgba(248, 251, 255, 0.9)),
    var(--zh-gradient-card-soft);
  box-shadow: var(--zh-shadow-soft);
  padding: 16px;
  animation: zh-surface-in var(--zh-motion-page) var(--zh-easing-enter) both;
}

.panel-title,
.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: var(--zh-color-primary-strong);
  font-weight: 800;
}

.intent-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin-top: 12px;
}

.intent-item {
  border-radius: 12px;
  background: rgba(37, 99, 255, 0.07);
  padding: 10px;
}

.intent-item span,
.muted {
  display: block;
  color: var(--zh-color-text-tertiary);
  font-size: 12px;
}

.intent-item strong {
  display: block;
  margin-top: 4px;
  color: var(--zh-color-text-primary);
  font-size: 15px;
}

.tag-cloud,
.source-list,
.reason-list,
.gap-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 12px;
}

.source-list span,
.reason-list span,
.gap-list span {
  border-radius: 999px;
  padding: 5px 10px;
  background: rgba(37, 99, 255, 0.08);
  color: var(--zh-color-text-secondary);
  font-size: 12px;
  font-weight: 700;
}

.gap-list span {
  background: rgba(255, 176, 32, 0.16);
  color: #9a5b00;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(320px, 0.75fr);
  gap: 16px;
  align-items: start;
}

.section-head h4 {
  margin: 4px 0 0;
  color: var(--zh-color-text-primary);
  font-size: 18px;
}

.job-list,
.side-stack {
  display: grid;
  gap: 12px;
}

.job-item,
.policy-item,
.action-item {
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 14px;
  padding: 14px;
  background: rgba(255, 255, 255, 0.72);
  transition:
    transform var(--zh-motion-base) var(--zh-easing-standard),
    border-color var(--zh-motion-base) var(--zh-easing-standard),
    box-shadow var(--zh-motion-base) var(--zh-easing-standard);
}

.job-item:hover,
.policy-item:hover,
.action-item:hover {
  transform: translateY(-2px);
  border-color: rgba(37, 99, 255, 0.3);
  box-shadow: var(--zh-shadow-soft);
}

.job-main {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

.job-main h5,
.policy-head strong,
.action-item strong {
  margin: 0;
  color: var(--zh-color-text-primary);
  font-size: 16px;
}

.job-main p,
.policy-item p,
.action-item p,
.policy-item small {
  margin: 6px 0 0;
  color: var(--zh-color-text-secondary);
  line-height: 1.6;
}

.policy-head,
.action-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.policy-head {
  justify-content: space-between;
}

.compact {
  padding: 14px;
}

@media (max-width: 980px) {
  .agent-hero,
  .content-grid,
  .insight-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .agent-hero {
    padding: 14px;
  }

  .agent-copy h3 {
    font-size: 28px;
  }

  .intent-list {
    grid-template-columns: 1fr;
  }

  .console-actions {
    justify-content: stretch;
  }

  .console-actions .el-button {
    flex: 1;
  }
}
</style>
