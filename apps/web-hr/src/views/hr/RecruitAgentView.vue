<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Cpu,
  DocumentAdd,
  MagicStick,
  OfficeBuilding,
  Promotion,
  Refresh,
  Search,
  UserFilled,
} from '@element-plus/icons-vue'
import {
  draftHrJob,
  getCompanyProfile,
  recommendCandidates,
  type CompanyProfileSummary,
  type HrCandidateRecommendResponse,
  type HrJobDraftResponse,
  type StandardizedJobDraft,
} from '../../api/employmentAgent'
import { createHrJob } from '../../services/recruitment'

const defaultMessage = '我们想招聘一名Java后端开发工程师，在深圳，3年以上经验，本科，熟悉Spring Boot、MySQL、Redis，薪资15k-25k'

const message = ref(defaultMessage)
const draftLoading = ref(false)
const candidateLoading = ref(false)
const publishing = ref(false)
const profileLoading = ref(false)
const draftResult = ref<HrJobDraftResponse | null>(null)
const candidateResult = ref<HrCandidateRecommendResponse | null>(null)
const companyProfile = ref<CompanyProfileSummary | null>(null)

const runDraft = async () => {
  const text = message.value.trim()
  if (!text) {
    ElMessage.warning('请先输入岗位需求。')
    return
  }
  draftLoading.value = true
  try {
    draftResult.value = await draftHrJob(text)
    candidateResult.value = null
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '岗位解析失败。')
  } finally {
    draftLoading.value = false
  }
}

const runRecommend = async () => {
  const draft = draftResult.value?.draft
  if (!draft) {
    ElMessage.warning('请先生成岗位草稿。')
    return
  }
  candidateLoading.value = true
  try {
    candidateResult.value = await recommendCandidates({
      job_draft: draft,
      top_n: 8,
    })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '候选人推荐失败。')
  } finally {
    candidateLoading.value = false
  }
}

const publishDraft = async () => {
  const draft = draftResult.value?.draft
  if (!draft) {
    ElMessage.warning('请先生成岗位草稿。')
    return
  }
  publishing.value = true
  try {
    const job = await createHrJob({
      title: draft.title,
      category: draft.category || undefined,
      description: draft.description || undefined,
      requirements: draft.requirements || undefined,
      salary_type: draft.salary_type,
      salary_min: draft.salary_min || undefined,
      salary_max: draft.salary_max || undefined,
      city: draft.city || undefined,
      experience_required: draft.experience_required || undefined,
      education_required: draft.education_required || undefined,
      status: draft.status || 'published',
    })
    ElMessage.success('岗位已发布。')
    candidateResult.value = await recommendCandidates({ job_id: job.job_id, top_n: 8 })
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '岗位发布失败。')
  } finally {
    publishing.value = false
  }
}

const loadCompanyProfile = async () => {
  profileLoading.value = true
  try {
    companyProfile.value = await getCompanyProfile()
  } catch (error) {
    ElMessage.error(error instanceof Error ? error.message : '企业画像加载失败。')
  } finally {
    profileLoading.value = false
  }
}

const scoreType = (score: number): 'success' | 'warning' | 'info' => {
  if (score >= 75) return 'success'
  if (score >= 55) return 'warning'
  return 'info'
}

const formatSalary = (draft: StandardizedJobDraft) => {
  if (!draft.salary_min && !draft.salary_max) return '面议'
  if (draft.salary_min && draft.salary_max && draft.salary_min !== draft.salary_max) {
    return `${draft.salary_min} - ${draft.salary_max}`
  }
  return String(draft.salary_min || draft.salary_max)
}

const syncDraftFromStorage = () => {
  const savedDraftStr = sessionStorage.getItem('hr_job_draft')
  const savedPromptStr = sessionStorage.getItem('hr_job_draft_prompt')
  
  if (savedDraftStr) {
    try {
      const draft = JSON.parse(savedDraftStr)
      draftResult.value = {
        reply: '这是从侧边栏助手同步过来的岗位草稿',
        draft: draft,
        extracted_keywords: [draft.title, draft.category].filter(Boolean) as string[],
        missing_fields: [],
        confidence: 100
      }
      message.value = savedPromptStr || `帮我起草一个${draft.title}岗位`
      ElMessage.success('已自动加载智能体起草的岗位信息')
    } catch (e) {
      console.error('Failed to parse hr_job_draft', e)
      void runDraft()
    } finally {
      sessionStorage.removeItem('hr_job_draft')
      sessionStorage.removeItem('hr_job_draft_prompt')
    }
    return true
  }
  return false
}

onMounted(() => {
  window.addEventListener('sync-draft-from-storage', syncDraftFromStorage)
  
  void loadCompanyProfile()
  
  if (!syncDraftFromStorage()) {
    void runDraft()
  }
})

onUnmounted(() => {
  window.removeEventListener('sync-draft-from-storage', syncDraftFromStorage)
})
</script>

<template>
  <section class="recruit-agent-page">
    <div class="agent-hero">
      <div class="hero-copy">
        <span class="hero-kicker">
          <el-icon><Cpu /></el-icon>
          Recruitment Agent
        </span>
        <h3>招聘智能体</h3>
        <p>{{ draftResult?.reply || '把岗位需求、企业画像和公共人才库连接成招聘闭环。' }}</p>
      </div>
      <div class="agent-console">
        <el-input v-model="message" type="textarea" resize="none" :rows="4" />
        <div class="console-actions">
          <el-button @click="message = defaultMessage">后端岗位</el-button>
          <el-button @click="message = '招聘会计一名，贵阳，本科，熟悉Excel、纳税申报和财务软件，薪资6k-9k'">
            会计岗位
          </el-button>
          <el-button type="primary" :loading="draftLoading" @click="runDraft">
            <el-icon><MagicStick /></el-icon>
            生成草稿
          </el-button>
        </div>
      </div>
    </div>

    <div class="workspace-grid">
      <section class="workspace-panel">
        <div class="panel-head">
          <div>
            <span>Job Draft</span>
            <h4>标准化岗位信息</h4>
          </div>
          <div class="draft-actions-top" v-if="draftResult">
            <el-button type="primary" :loading="publishing" @click="publishDraft">
              <el-icon><Promotion /></el-icon>
              发布并推荐
            </el-button>
          </div>
          <el-icon v-else><DocumentAdd /></el-icon>
        </div>

        <el-empty v-if="!draftResult" description="暂无岗位草稿" :image-size="80" />
        <el-form v-else label-position="top" class="draft-form">
          <el-row :gutter="12">
            <el-col :md="12" :xs="24">
              <el-form-item label="岗位名称">
                <el-input v-model="draftResult.draft.title" />
              </el-form-item>
            </el-col>
            <el-col :md="12" :xs="24">
              <el-form-item label="岗位类别">
                <el-input v-model="draftResult.draft.category" />
              </el-form-item>
            </el-col>
            <el-col :md="8" :xs="24">
              <el-form-item label="城市">
                <el-input v-model="draftResult.draft.city" />
              </el-form-item>
            </el-col>
            <el-col :md="8" :xs="24">
              <el-form-item label="经验">
                <el-input v-model="draftResult.draft.experience_required" />
              </el-form-item>
            </el-col>
            <el-col :md="8" :xs="24">
              <el-form-item label="学历">
                <el-input v-model="draftResult.draft.education_required" />
              </el-form-item>
            </el-col>
            <el-col :md="12" :xs="24">
              <el-form-item label="最低薪资">
                <el-input-number v-model="draftResult.draft.salary_min" :min="0" :step="1000" controls-position="right" />
              </el-form-item>
            </el-col>
            <el-col :md="12" :xs="24">
              <el-form-item label="最高薪资">
                <el-input-number v-model="draftResult.draft.salary_max" :min="0" :step="1000" controls-position="right" />
              </el-form-item>
            </el-col>
          </el-row>
          <el-form-item label="岗位要求">
            <el-input v-model="draftResult.draft.requirements" type="textarea" :rows="4" />
          </el-form-item>
          <el-form-item label="岗位描述">
            <el-input v-model="draftResult.draft.description" type="textarea" :rows="4" />
          </el-form-item>

          <div class="draft-meta">
            <div class="keyword-list">
              <el-tag v-for="keyword in draftResult.extracted_keywords" :key="keyword" effect="plain">{{ keyword }}</el-tag>
              <el-tag v-for="field in draftResult.missing_fields" :key="field" type="warning" effect="plain">补充 {{ field }}</el-tag>
            </div>
            <div class="draft-actions">
              <el-button :loading="candidateLoading" @click="runRecommend">
                <el-icon><Search /></el-icon>
                从人才库捞取推荐候选人
              </el-button>
            </div>
          </div>
        </el-form>
      </section>

      <aside class="side-stack">
        <section class="workspace-panel compact" v-loading="profileLoading">
          <div class="panel-head">
            <div>
              <span>Company Profile</span>
              <h4>企业用工画像</h4>
            </div>
            <el-button text circle @click="loadCompanyProfile">
              <el-icon><Refresh /></el-icon>
            </el-button>
          </div>
          <p class="profile-summary">{{ companyProfile?.profile_summary || '暂无企业岗位画像。' }}</p>
          <div class="profile-metrics">
            <div>
              <strong>{{ companyProfile?.active_jobs ?? 0 }}</strong>
              <span>在库岗位</span>
            </div>
            <div>
              <strong>{{ companyProfile?.recent_application_count ?? 0 }}</strong>
              <span>近30日投递</span>
            </div>
          </div>
          <div class="keyword-list">
            <el-tag v-for="skill in companyProfile?.skill_demand" :key="skill" type="success" effect="plain">{{ skill }}</el-tag>
            <el-tag v-for="city in companyProfile?.hiring_cities" :key="city" effect="plain">{{ city }}</el-tag>
          </div>
        </section>

        <section class="workspace-panel compact">
          <div class="panel-head">
            <div>
              <span>Preview</span>
              <h4>发布摘要</h4>
            </div>
            <el-icon><OfficeBuilding /></el-icon>
          </div>
          <template v-if="draftResult">
            <div class="summary-line">
              <span>{{ draftResult.draft.title }}</span>
              <strong>{{ formatSalary(draftResult.draft) }}</strong>
            </div>
            <p class="profile-summary">
              {{ draftResult.draft.city || '城市待定' }} · {{ draftResult.draft.education_required || '学历不限' }} ·
              {{ draftResult.draft.experience_required || '经验不限' }}
            </p>
            <el-progress :percentage="Math.round(draftResult.confidence * 100)" :stroke-width="10" />
          </template>
        </section>
      </aside>
    </div>

    <section class="workspace-panel">
      <div class="panel-head">
        <div>
          <span>Talent Push</span>
          <h4>主动候选人推荐</h4>
        </div>
        <el-icon><UserFilled /></el-icon>
      </div>
      <p class="monitoring-text">{{ candidateResult?.monitoring_summary || '生成岗位后可从公共就业人才库持续筛选新登记候选人。' }}</p>
      <el-empty v-if="!candidateResult?.candidates.length" description="暂无候选人推荐" :image-size="90" />
      <div v-else class="candidate-grid" v-loading="candidateLoading">
        <article v-for="candidate in candidateResult.candidates" :key="`${candidate.data_source}-${candidate.record_id}`" class="candidate-card">
          <div class="candidate-head">
            <div>
              <h5>{{ candidate.name }}</h5>
              <p>{{ candidate.education || '学历待补充' }} · {{ candidate.employment_status || '状态待确认' }}</p>
            </div>
            <el-tag :type="scoreType(candidate.match_score)" size="large">{{ candidate.match_score }}%</el-tag>
          </div>
          <div class="candidate-tags">
            <el-tag effect="plain">{{ candidate.data_source }}</el-tag>
            <el-tag v-for="tag in candidate.policy_tags" :key="tag" type="success" effect="plain">{{ tag }}</el-tag>
          </div>
          <p class="candidate-skill">{{ candidate.skills || candidate.company || '技能字段待补充' }}</p>
          <div class="reason-list">
            <span v-for="reason in candidate.match_reasons" :key="reason">{{ reason }}</span>
          </div>
          <div v-if="candidate.risk_notes.length" class="risk-list">
            <span v-for="risk in candidate.risk_notes" :key="risk">{{ risk }}</span>
          </div>
        </article>
      </div>
    </section>
  </section>
</template>

<style scoped>
.recruit-agent-page {
  display: grid;
  gap: 16px;
}

.agent-hero {
  display: grid;
  grid-template-columns: minmax(0, 0.86fr) minmax(340px, 0.74fr);
  gap: 16px;
  align-items: stretch;
  border: 1px solid rgba(37, 99, 255, 0.2);
  border-radius: 18px;
  padding: 18px;
  background:
    linear-gradient(135deg, rgba(37, 99, 255, 0.1), rgba(0, 194, 168, 0.08)),
    linear-gradient(180deg, rgba(255, 255, 255, 0.94), rgba(248, 251, 255, 0.88));
  box-shadow: var(--zh-shadow-strong);
}

.hero-copy {
  min-height: 210px;
  display: flex;
  flex-direction: column;
  justify-content: center;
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

.hero-copy h3 {
  margin: 10px 0 0;
  font-size: 34px;
  line-height: 1.15;
}

.hero-copy p,
.profile-summary,
.monitoring-text {
  margin: 10px 0 0;
  color: var(--zh-color-text-secondary);
  line-height: 1.75;
}

.agent-console {
  display: flex;
  flex-direction: column;
  gap: 12px;
  justify-content: space-between;
  border: 1px solid rgba(37, 99, 255, 0.15);
  border-radius: 16px;
  padding: 14px;
  background: rgba(255, 255, 255, 0.72);
}

.console-actions,
.draft-actions,
.keyword-list,
.candidate-tags,
.reason-list,
.risk-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.console-actions,
.draft-actions {
  justify-content: flex-end;
}

.workspace-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(320px, 0.76fr);
  gap: 16px;
  align-items: start;
}

.workspace-panel {
  border: var(--zh-border-base);
  border-radius: var(--zh-radius-lg);
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.94), rgba(248, 251, 255, 0.9)),
    var(--zh-gradient-card-soft);
  box-shadow: var(--zh-shadow-soft);
  padding: 16px;
  animation: zh-surface-in var(--zh-motion-page) var(--zh-easing-enter) both;
}

.compact {
  padding: 14px;
}

.panel-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  color: var(--zh-color-primary-strong);
}

.panel-head h4 {
  margin: 4px 0 0;
  color: var(--zh-color-text-primary);
  font-size: 18px;
}

.draft-form {
  margin-top: 14px;
}

.draft-form :deep(.el-input-number) {
  width: 100%;
}

.draft-meta {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  align-items: center;
}

.side-stack {
  display: grid;
  gap: 16px;
}

.profile-metrics {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
  margin: 14px 0;
}

.profile-metrics div {
  border-radius: 12px;
  background: rgba(37, 99, 255, 0.08);
  padding: 12px;
}

.profile-metrics strong {
  display: block;
  font-size: 24px;
  color: var(--zh-color-primary-strong);
}

.profile-metrics span {
  color: var(--zh-color-text-secondary);
  font-size: 12px;
}

.summary-line,
.candidate-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
}

.summary-line span,
.candidate-head h5 {
  margin: 0;
  color: var(--zh-color-text-primary);
  font-size: 16px;
  font-weight: 800;
}

.summary-line strong {
  color: var(--zh-color-primary-strong);
}

.candidate-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-top: 14px;
}

.candidate-card {
  border: 1px solid rgba(37, 99, 255, 0.13);
  border-radius: 14px;
  padding: 14px;
  background: rgba(255, 255, 255, 0.72);
  transition:
    transform var(--zh-motion-base) var(--zh-easing-standard),
    border-color var(--zh-motion-base) var(--zh-easing-standard),
    box-shadow var(--zh-motion-base) var(--zh-easing-standard);
}

.candidate-card:hover {
  transform: translateY(-2px);
  border-color: rgba(37, 99, 255, 0.3);
  box-shadow: var(--zh-shadow-soft);
}

.candidate-head p,
.candidate-skill {
  margin: 6px 0 0;
  color: var(--zh-color-text-secondary);
  line-height: 1.6;
}

.candidate-tags,
.reason-list,
.risk-list {
  margin-top: 10px;
}

.reason-list span,
.risk-list span {
  border-radius: 999px;
  padding: 5px 10px;
  background: rgba(37, 99, 255, 0.08);
  color: var(--zh-color-text-secondary);
  font-size: 12px;
  font-weight: 700;
}

.risk-list span {
  background: rgba(255, 176, 32, 0.16);
  color: #9a5b00;
}

@media (max-width: 980px) {
  .agent-hero,
  .workspace-grid,
  .candidate-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .agent-hero,
  .workspace-panel {
    padding: 14px;
  }

  .hero-copy h3 {
    font-size: 28px;
  }

  .console-actions .el-button,
  .draft-actions .el-button {
    flex: 1;
  }
}
</style>
