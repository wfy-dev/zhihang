<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import type { UploadFile } from 'element-plus'
import { UploadFilled } from '@element-plus/icons-vue'
import {
  createEmptyProfile,
  getLatestProfile,
  getResumeDetail,
  listResumes,
  parseResumeFile,
  saveResumeProfile,
  setDefaultResume,
  type EducationItem,
  type ProjectItem,
  type ResumeDetailResponse,
  type ResumeItem,
  type ResumeProfile,
} from '../../services/resume'

const selectedFile = ref<File | null>(null)
const parsing = ref(false)
const saving = ref(false)
const loadingLatest = ref(false)
const loadingResumeList = ref(false)
const settingDefaultResumeId = ref<number | null>(null)
const loadingResumeDetail = ref(false)
const resumeDetailVisible = ref(false)
const selectedResumeDetail = ref<ResumeDetailResponse | null>(null)
const resumeList = ref<ResumeItem[]>([])
const profile = ref<ResumeProfile>(createEmptyProfile())
const skillInput = ref('')
const showCourseInput = ref<Record<number, boolean>>({})
const courseInputValues = ref<Record<string, string>>({})

const hasData = computed(
  () =>
    Boolean(profile.value.name) ||
    Boolean(profile.value.phone) ||
    Boolean(profile.value.email) ||
    profile.value.skills.length > 0 ||
    profile.value.educations.length > 0 ||
    profile.value.projects.length > 0 ||
    Boolean(profile.value.raw_text),
)

const handleUploadChange = (uploadFile: UploadFile) => {
  selectedFile.value = uploadFile.raw ?? null
}

const handleUploadRemove = () => {
  selectedFile.value = null
}

const handleParseResume = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择简历文件')
    return
  }
  parsing.value = true
  try {
    profile.value = await parseResumeFile(selectedFile.value)
    ElMessage.success('简历解析完成，可继续编辑后保存')
  } catch (error) {
    const message = error instanceof Error ? error.message : '解析失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    parsing.value = false
  }
}

const handleSaveProfile = async () => {
  saving.value = true
  try {
    await saveResumeProfile(profile.value)
    ElMessage.success('画像保存成功')
    await Promise.all([loadLatestProfile(false), loadResumeList()])
  } catch (error) {
    const message = error instanceof Error ? error.message : '保存失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    saving.value = false
  }
}
const loadLatestProfile = async (showEmptyHint = true) => {
  loadingLatest.value = true
  try {
    const latestProfile = await getLatestProfile()
    if (!latestProfile) {
      if (showEmptyHint) {
        ElMessage.info('暂无历史画像数据')
      }
      return
    }
    profile.value = latestProfile
    if (showEmptyHint) {
      ElMessage.success('已加载最近一次保存的画像')
    }
  } catch (error) {
    if (showEmptyHint) {
      const message = error instanceof Error ? error.message : '读取失败，请稍后重试'
      ElMessage.error(message)
    }
  } finally {
    loadingLatest.value = false
  }
}

const handleLoadLatest = async () => {
  await loadLatestProfile(true)
}

const loadResumeList = async () => {
  loadingResumeList.value = true
  try {
    const response = await listResumes({ page: 1, page_size: 100 })
    resumeList.value = response.items
  } catch (error) {
    const message = error instanceof Error ? error.message : '读取简历列表失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    loadingResumeList.value = false
  }
}

const handleSetDefaultResume = async (resumeId: number) => {
  settingDefaultResumeId.value = resumeId
  try {
    await setDefaultResume(resumeId)
    ElMessage.success('默认简历已更新')
    await Promise.all([loadResumeList(), loadLatestProfile(false)])
  } catch (error) {
    const message = error instanceof Error ? error.message : '设置默认简历失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    settingDefaultResumeId.value = null
  }
}

const handleOpenResumeDetail = async (resumeId: number) => {
  resumeDetailVisible.value = true
  loadingResumeDetail.value = true
  selectedResumeDetail.value = null
  try {
    selectedResumeDetail.value = await getResumeDetail(resumeId)
  } catch (error) {
    const message = error instanceof Error ? error.message : '读取简历详情失败，请稍后重试'
    ElMessage.error(message)
  } finally {
    loadingResumeDetail.value = false
  }
}

const formatTime = (time: string | null | undefined): string => (time ? time.replace('T', ' ') : '--')

const addSkill = () => {
  const skill = skillInput.value.trim()
  if (!skill) {
    return
  }
  if (!profile.value.skills.includes(skill)) {
    profile.value.skills.push(skill)
  }
  skillInput.value = ''
}

const removeSkill = (skill: string) => {
  profile.value.skills = profile.value.skills.filter((item) => item !== skill)
}

const addEducation = () => {
  const education: EducationItem = {
    school: '',
    degree: '',
    major: '',
    start_date: '',
    end_date: '',
  }
  profile.value.educations.push(education)
}

const removeEducation = (index: number) => {
  profile.value.educations.splice(index, 1)
}

// 课程相关函数
const addCourse = (eduIndex: number, courseName: string) => {
  const course = courseName.trim()
  if (!course) return
  
  const education = profile.value.educations[eduIndex]
  if (!education.courses) {
    education.courses = []
  }
  
  if (!education.courses.includes(course)) {
    education.courses.push(course)
  }
  
  // 清空输入框
  const inputKey = `${eduIndex}-${education.courses.length}`
  courseInputValues.value[inputKey] = ''
}

const removeCourse = (eduIndex: number, courseIndex: number) => {
  const education = profile.value.educations[eduIndex]
  if (education.courses) {
    education.courses.splice(courseIndex, 1)
  }
}

const addProject = () => {
  const project: ProjectItem = {
    name: '',
    role: '',
    highlights: '',
  }
  profile.value.projects.push(project)
}

const removeProject = (index: number) => {
  profile.value.projects.splice(index, 1)
}

onMounted(() => {
  void loadLatestProfile(false)
  void loadResumeList()
})
</script>

<template>
  <section class="profile-page">
    <el-card class="upload-card">
      <template #header>
        <div class="card-head">
          <h3>简历解析与画像编辑</h3>
          <p>上传简历后自动抽取关键字段，你可以继续人工修正并保存。</p>
        </div>
      </template>

      <el-upload
        drag
        action="#"
        :auto-upload="false"
        :limit="1"
        :on-change="handleUploadChange"
        :on-remove="handleUploadRemove"
        accept=".txt,.md,.pdf,.docx,.jpg,.jpeg,.png,.bmp"
      >
        <el-icon class="el-icon--upload">
          <UploadFilled />
        </el-icon>
        <div class="el-upload__text">将简历拖拽到这里，或 <em>点击上传</em></div>
        <template #tip>
          <div class="el-upload__tip">支持格式：TXT、PDF、DOCX、图片（JPG/PNG/BMP）</div>
        </template>
      </el-upload>

      <div class="upload-actions">
        <el-button type="primary" :loading="parsing" @click="handleParseResume">开始解析</el-button>
        <el-button :loading="loadingLatest" @click="handleLoadLatest">加载最近保存</el-button>
      </div>
    </el-card>

    <el-card class="editor-card">
      <template #header>
        <div class="editor-head">
          <h3>画像编辑区</h3>
          <el-tag type="success" effect="plain" v-if="hasData">已加载数据</el-tag>
          <el-tag type="info" effect="plain" v-else>当前为空</el-tag>
        </div>
      </template>

      <el-form label-position="top">
        <el-row :gutter="12">
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="姓名">
              <el-input v-model="profile.name" placeholder="请输入姓名" />
            </el-form-item>
          </el-col>
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="手机号">
              <el-input v-model="profile.phone" placeholder="请输入手机号" />
            </el-form-item>
          </el-col>
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="邮箱">
              <el-input v-model="profile.email" placeholder="请输入邮箱" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="12">
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="所在城市">
              <el-input v-model="profile.city" placeholder="如：上海" />
            </el-form-item>
          </el-col>
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="目标岗位">
              <el-input v-model="profile.target_role" placeholder="如：后端开发工程师" />
            </el-form-item>
          </el-col>
          <el-col :md="8" :sm="12" :xs="24">
            <el-form-item label="期望薪资">
              <el-input v-model="profile.target_salary" placeholder="如：20k-30k" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-divider>技能标签</el-divider>
        <div class="skill-panel">
          <div class="skill-tags">
            <el-tag
              v-for="skill in profile.skills"
              :key="skill"
              closable
              class="skill-tag"
              @close="removeSkill(skill)"
            >
              {{ skill }}
            </el-tag>
          </div>
          <div class="skill-input">
            <el-input v-model="skillInput" placeholder="输入技能后回车添加" @keyup.enter="addSkill" />
            <el-button @click="addSkill">添加技能</el-button>
          </div>
        </div>

        <el-divider>教育经历</el-divider>
        <div class="block-head">
          <span>教育条目</span>
          <el-button text type="primary" @click="addEducation">+ 新增</el-button>
        </div>
        <el-empty v-if="profile.educations.length === 0" description="暂无教育经历" :image-size="80" />
        <el-card
          v-for="(education, index) in profile.educations"
          :key="`edu-${index}`"
          class="sub-card"
          shadow="never"
        >
          <template #header>
            <div class="sub-card-header">
              <span>教育经历 {{ index + 1 }}</span>
              <el-button text type="danger" @click="removeEducation(index)">删除</el-button>
            </div>
          </template>
          <el-row :gutter="12">
            <el-col :md="8" :sm="12" :xs="24">
              <el-form-item label="学校">
                <el-input v-model="education.school" />
              </el-form-item>
            </el-col>
            <el-col :md="5" :sm="12" :xs="24">
              <el-form-item label="学历">
                <el-input v-model="education.degree" />
              </el-form-item>
            </el-col>
            <el-col :md="5" :sm="12" :xs="24">
              <el-form-item label="专业">
                <el-input v-model="education.major" />
              </el-form-item>
            </el-col>
            <el-col :md="3" :sm="12" :xs="24">
              <el-form-item label="开始">
                <el-input v-model="education.start_date" placeholder="2021-09" />
              </el-form-item>
            </el-col>
            <el-col :md="3" :sm="12" :xs="24">
              <el-form-item label="结束">
                <el-input v-model="education.end_date" placeholder="2025-06" />
              </el-form-item>
            </el-col>
          </el-row>
          
          <!-- 相关课程 -->
          <div class="course-panel">
            <label class="course-label">相关课程：</label>
            <div class="course-tags">
              <el-tag
                v-for="(course, cIdx) in education.courses || []"
                :key="cIdx"
                closable
                size="small"
                @close="removeCourse(index, cIdx)"
              >
                {{ course }}
              </el-tag>
              <el-input
                v-if="!showCourseInput[index]"
                size="small"
                placeholder="+ 添加课程"
                style="width: 120px"
                @focus="showCourseInput[index] = true"
              />
              <el-input
                v-else
                v-model="courseInputValues[`${index}-${(education.courses || []).length}`]"
                size="small"
                placeholder="输入课程名"
                style="width: 150px"
                @keyup.enter="addCourse(index, $event.target.value)"
                @blur="addCourse(index, $event.target.value); showCourseInput[index] = false"
              />
            </div>
          </div>
        </el-card>

        <el-divider>项目经历</el-divider>
        <div class="block-head">
          <span>项目条目</span>
          <el-button text type="primary" @click="addProject">+ 新增</el-button>
        </div>
        <el-empty v-if="profile.projects.length === 0" description="暂无项目经历" :image-size="80" />
        <el-card
          v-for="(project, index) in profile.projects"
          :key="`project-${index}`"
          class="sub-card"
          shadow="never"
        >
          <template #header>
            <div class="sub-card-header">
              <span>项目经历 {{ index + 1 }}</span>
              <el-button text type="danger" @click="removeProject(index)">删除</el-button>
            </div>
          </template>
          <el-row :gutter="12">
            <el-col :md="8" :sm="12" :xs="24">
              <el-form-item label="项目名称">
                <el-input v-model="project.name" />
              </el-form-item>
            </el-col>
            <el-col :md="6" :sm="12" :xs="24">
              <el-form-item label="角色">
                <el-input v-model="project.role" />
              </el-form-item>
            </el-col>
            <el-col :md="10" :sm="24" :xs="24">
              <el-form-item label="亮点描述">
                <el-input v-model="project.highlights" />
              </el-form-item>
            </el-col>
          </el-row>
        </el-card>

        <el-divider>原始文本（可选修正）</el-divider>
        <el-form-item>
          <el-input
            v-model="profile.raw_text"
            type="textarea"
            :rows="8"
            placeholder="解析后的原始文本，可按需保留或补充"
          />
        </el-form-item>
      </el-form>

      <div class="save-actions">
        <el-button type="primary" :loading="saving" @click="handleSaveProfile">保存画像</el-button>
      </div>
    </el-card>

    <el-card class="resume-list-card">
      <template #header>
        <div class="editor-head">
          <h3>已保存简历</h3>
          <el-button :loading="loadingResumeList" @click="loadResumeList">刷新列表</el-button>
        </div>
      </template>
      <el-empty v-if="resumeList.length === 0" description="暂无已保存简历" :image-size="80" />
      <el-table v-else :data="resumeList" border>
        <el-table-column prop="version" label="版本" width="80" />
        <el-table-column prop="file_name" label="简历名称" min-width="220" />
        <el-table-column label="默认" width="100">
          <template #default="{ row }">
            <el-tag :type="row.is_default ? 'success' : 'info'" effect="light">
              {{ row.is_default ? '默认' : '普通' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="更新时间" width="190">
          <template #default="{ row }">
            {{ formatTime(row.updated_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230" fixed="right">
          <template #default="{ row }">
            <el-space>
              <el-button size="small" @click="handleOpenResumeDetail(row.resume_id)">查看详情</el-button>
              <el-button
                size="small"
                type="primary"
                :disabled="row.is_default"
                :loading="settingDefaultResumeId === row.resume_id"
                @click="handleSetDefaultResume(row.resume_id)"
              >
                设为默认
              </el-button>
            </el-space>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-drawer v-model="resumeDetailVisible" title="简历详情" size="46%">
      <div v-loading="loadingResumeDetail">
        <template v-if="selectedResumeDetail">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="简历ID">{{ selectedResumeDetail.resume.resume_id }}</el-descriptions-item>
            <el-descriptions-item label="版本">v{{ selectedResumeDetail.resume.version }}</el-descriptions-item>
            <el-descriptions-item label="名称">{{ selectedResumeDetail.resume.file_name || '--' }}</el-descriptions-item>
            <el-descriptions-item label="默认简历">
              {{ selectedResumeDetail.resume.is_default ? '是' : '否' }}
            </el-descriptions-item>
            <el-descriptions-item label="更新时间">
              {{ formatTime(selectedResumeDetail.resume.updated_at) }}
            </el-descriptions-item>
          </el-descriptions>

          <template v-if="selectedResumeDetail.profile">
            <el-divider>结构化画像</el-divider>
            <el-descriptions :column="2" border>
              <el-descriptions-item label="姓名">{{ selectedResumeDetail.profile.name || '--' }}</el-descriptions-item>
              <el-descriptions-item label="手机号">{{ selectedResumeDetail.profile.phone || '--' }}</el-descriptions-item>
              <el-descriptions-item label="邮箱">{{ selectedResumeDetail.profile.email || '--' }}</el-descriptions-item>
              <el-descriptions-item label="城市">{{ selectedResumeDetail.profile.city || '--' }}</el-descriptions-item>
              <el-descriptions-item label="目标岗位">{{ selectedResumeDetail.profile.target_role || '--' }}</el-descriptions-item>
              <el-descriptions-item label="期望薪资">{{ selectedResumeDetail.profile.target_salary || '--' }}</el-descriptions-item>
            </el-descriptions>

            <el-divider>技能标签</el-divider>
            <div class="skill-tags">
              <el-tag
                v-for="skill in selectedResumeDetail.profile.skills"
                :key="skill"
                class="skill-tag"
                effect="plain"
              >
                {{ skill }}
              </el-tag>
              <span v-if="selectedResumeDetail.profile.skills.length === 0" class="drawer-empty-tip">暂无技能标签</span>
            </div>

            <el-divider>教育经历</el-divider>
            <el-empty
              v-if="selectedResumeDetail.profile.educations.length === 0"
              description="暂无教育经历"
              :image-size="70"
            />
            <el-timeline v-else>
              <el-timeline-item
                v-for="(education, index) in selectedResumeDetail.profile.educations"
                :key="`drawer-edu-${index}`"
                :timestamp="`${education.start_date || '--'} ~ ${education.end_date || '--'}`"
              >
                <div class="drawer-line-title">{{ education.school || '--' }}</div>
                <div class="drawer-line-meta">{{ education.degree || '--' }} · {{ education.major || '--' }}</div>
                <!-- 显示相关课程 -->
                <div v-if="education.courses && education.courses.length > 0" class="drawer-courses">
                  <span class="course-label-small">相关课程：</span>
                  <el-tag
                    v-for="(course, cIdx) in education.courses"
                    :key="cIdx"
                    size="small"
                    effect="plain"
                    style="margin: 2px"
                  >
                    {{ course }}
                  </el-tag>
                </div>
              </el-timeline-item>
            </el-timeline>

            <el-divider>项目经历</el-divider>
            <el-empty
              v-if="selectedResumeDetail.profile.projects.length === 0"
              description="暂无项目经历"
              :image-size="70"
            />
            <el-timeline v-else>
              <el-timeline-item
                v-for="(project, index) in selectedResumeDetail.profile.projects"
                :key="`drawer-project-${index}`"
              >
                <div class="drawer-line-title">{{ project.name || '--' }}</div>
                <div class="drawer-line-meta">角色：{{ project.role || '--' }}</div>
                <div class="drawer-line-desc">{{ project.highlights || '--' }}</div>
              </el-timeline-item>
            </el-timeline>
          </template>
        </template>
      </div>
    </el-drawer>
  </section>
</template>

<style scoped>
.profile-page {
  display: grid;
  gap: 14px;
}

.card-head h3,
.editor-head h3 {
  margin: 0;
  font-size: 20px;
}

.card-head p {
  margin: 6px 0 0;
  color: var(--zh-color-text-secondary);
}

.upload-actions {
  margin-top: 14px;
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.editor-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.skill-panel {
  display: grid;
  gap: 10px;
  margin-bottom: 8px;
}

.skill-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  min-height: 28px;
}

.skill-tag {
  margin-right: 0;
}

.skill-input {
  display: flex;
  gap: 8px;
}

.course-panel {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed var(--zh-color-border-soft);
}

.course-label {
  display: block;
  font-size: 13px;
  color: var(--zh-color-text-secondary);
  margin-bottom: 6px;
}

.course-tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  align-items: center;
}

.block-head {
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: var(--zh-color-text-secondary);
}

.sub-card {
  margin-bottom: 10px;
  border-color: var(--zh-color-border-soft);
}

.sub-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.save-actions {
  margin-top: 8px;
  display: flex;
  justify-content: flex-end;
}

.drawer-empty-tip {
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.drawer-line-title {
  font-weight: 600;
}

.drawer-line-meta {
  margin-top: 4px;
  color: var(--zh-color-text-secondary);
  font-size: 13px;
}

.drawer-line-desc {
  margin-top: 4px;
  color: var(--zh-color-text-primary);
}

.drawer-courses {
  margin-top: 6px;
}

.course-label-small {
  font-size: 12px;
  color: var(--zh-color-text-secondary);
  margin-right: 4px;
}

@media (max-width: 768px) {
  .skill-input {
    flex-direction: column;
  }
}
</style>
