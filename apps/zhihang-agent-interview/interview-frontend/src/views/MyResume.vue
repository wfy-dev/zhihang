<template>
  <div class="resume-manager-container">
    <div class="page-header">
      <div class="eyebrow">WORKSPACE // RESUME CONTROL</div>
      <h2 class="display-title">📂 我的简历资产库</h2>
    </div>

    <el-card class="main-list-card">
      <el-table :data="resumeList" v-loading="loading" style="width: 100%">
        <el-table-column prop="candidate_name" label="候选人姓名" min-width="120">
          <template #default="scope">
            <span class="candidate-name-text">{{ scope.row.candidate_name || '未命名' }}</span>
          </template>
        </el-table-column>
        
        <el-table-column prop="target_role" label="意向岗位" min-width="150">
          <template #default="scope">
            <el-tag type="info" effect="plain" class="role-tag">
              {{ scope.row.target_role || '未填写意向' }}
            </el-tag>
          </template>
        </el-table-column>

        <el-table-column prop="created_at" label="上传/解析时间" min-width="180">
          <template #default="scope">
            <span class="time-text">{{ formatDate(scope.row.created_at) }}</span>
          </template>
        </el-table-column>

        <el-table-column label="读取状态" width="130">
          <template #default="scope">
            <el-tag v-if="scope.row.is_default" type="success" effect="dark" class="status-badge">
              ● 默认读取
            </el-tag>
            <span v-else class="un-default-text">备用简历</span>
          </template>
        </el-table-column>

        <el-table-column label="标准操作工作台" width="280" fixed="right">
          <template #default="scope">
            <div class="action-buttons">
              <button class="zh-text-btn btn-view" @click="handleView(scope.row.resume_id)">
                🔍 查看
              </button>
              <button class="zh-text-btn btn-edit" @click="handleEdit(scope.row.resume_id)">
                📝 编辑
              </button>
              <button 
                v-if="!scope.row.is_default" 
                class="zh-text-btn btn-default" 
                @click="setDefault(scope.row.resume_id)"
              >
                ⭐ 设为默认
              </button>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 详情查看弹窗 -->
    <el-dialog v-model="viewDialogVisible" title="📋 简历解析报告详情" width="70%" destroy-on-close>
      <div v-if="detailData" class="resume-preview-wrapper">
        <div class="preview-base-info">
          <h3>{{ detailData.name }}</h3>
          <p>📞 {{ detailData.phone }} | 📧 {{ detailData.email }} | 🌍 {{ detailData.city }}</p>
          <div class="preview-target">意向岗位：<strong>{{ detailData.target_role }}</strong></div>
        </div>

        <el-divider>🎓 教育背景</el-divider>
        <div v-for="(edu, i) in detailData.education" :key="i" class="preview-item">
          <div class="item-title-row">
            <span class="bold-title">{{ edu.school }}</span>
            <span class="sub-text">{{ edu.major }} | {{ edu.period }}</span>
          </div>
        </div>

        <el-divider>🛠️ 专业技能</el-divider>
        <div v-for="(skill, i) in detailData.skills" :key="i" class="preview-item-skills">
          <span class="skill-cate">{{ skill.category }}：</span>
          <span class="skill-items">{{ Array.isArray(skill.items) ? skill.items.join('、') : skill.skillsString }}</span>
        </div>

        <el-divider>💼 工作经历</el-divider>
        <div v-for="(work, i) in detailData.work_experience" :key="i" class="preview-item-block">
          <div class="item-title-row">
            <span class="bold-title">{{ work.company }}</span>
            <span class="sub-text">{{ work.position }} | {{ work.period }}</span>
          </div>
          <p class="proj-desc">{{ work.description }}</p>
        </div>

        <el-divider>🚀 核心项目经历</el-divider>
        <div v-for="(proj, i) in detailData.projects" :key="i" class="preview-item-block">
          <div class="item-title-row">
            <span class="bold-title">{{ proj.name }}</span>
            <span class="role-badge">{{ proj.role }}</span>
          </div>
          <p class="proj-desc">{{ proj.description }}</p>
        </div>
      </div>
    </el-dialog>

    <!-- 在线编辑抽屉 -->
    <el-drawer v-model="editDrawerVisible" title="✏️ 在线微调简历资产" size="55%" destroy-on-close>
      <template #default>
        <el-form :model="editForm" label-position="top" class="zh-form">
          <el-row :gutter="20">
            <el-col :span="8"><el-form-item label="姓名"><el-input v-model="editForm.name" /></el-form-item></el-col>
            <el-col :span="8"><el-form-item label="手机号"><el-input v-model="editForm.phone" /></el-form-item></el-col>
            <el-col :span="8"><el-form-item label="电子邮箱"><el-input v-model="editForm.email" /></el-form-item></el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="12"><el-form-item label="城市"><el-input v-model="editForm.city" /></el-form-item></el-col>
            <el-col :span="12"><el-form-item label="意向岗位"><el-input v-model="editForm.target_role" /></el-form-item></el-col>
          </el-row>

          <div class="form-section-header">
            <span>🎓 动态教育背景</span>
            <el-button type="primary" size="small" @click="addEducationItem">➕ 增添项</el-button>
          </div>
          <div v-for="(edu, idx) in editForm.education" :key="idx" class="form-item-box">
            <el-row :gutter="10">
              <el-col :span="8"><el-input v-model="edu.school" placeholder="学校" /></el-col>
              <el-col :span="8"><el-input v-model="edu.major" placeholder="专业" /></el-col>
              <el-col :span="6"><el-input v-model="edu.period" placeholder="学期/时间段" /></el-col>
              <el-col :span="2"><el-button type="danger" circle icon="Delete" @click="editForm.education.splice(idx, 1)" /></el-col>
            </el-row>
          </div>

          <div class="form-section-header">
            <span>💼 工作经历</span>
            <el-button type="primary" size="small" @click="addWorkExperienceItem">➕ 增添经历</el-button>
          </div>
          <div v-for="(work, idx) in editForm.work_experience" :key="idx" class="form-project-box">
            <div class="proj-box-title">工作经历 #{{ idx + 1 }} <el-button type="danger" link @click="editForm.work_experience.splice(idx, 1)">移除</el-button></div>
            <el-row :gutter="10" style="margin-bottom:8px;">
              <el-col :span="12"><el-input v-model="work.company" placeholder="公司名称" /></el-col>
              <el-col :span="12"><el-input v-model="work.position" placeholder="担任职位" /></el-col>
            </el-row>
            <el-row :gutter="10" style="margin-bottom:8px;">
              <el-col :span="12"><el-input v-model="work.period" placeholder="工作时间段" /></el-col>
              <el-col :span="12"><el-input v-model="work.location" placeholder="工作地点" /></el-col>
            </el-row>
            <el-input v-model="work.description" type="textarea" :rows="3" placeholder="核心职责与技术栈" />
          </div>

          <div class="form-section-header">
            <span>🛠️ 技能清单标签化</span>
            <el-button type="primary" size="small" @click="addSkillItem">➕ 增添大类</el-button>
          </div>
          <div v-for="(sk, idx) in editForm.skills" :key="idx" class="form-item-box">
            <el-row :gutter="10">
              <el-col :span="6"><el-input v-model="sk.category" placeholder="分类" /></el-col>
              <el-col :span="16"><el-input v-model="sk.skillsString" placeholder="逗号隔开具体技术" /></el-col>
              <el-col :span="2"><el-button type="danger" circle icon="Delete" @click="editForm.skills.splice(idx, 1)" /></el-col>
            </el-row>
          </div>

          <div class="form-section-header">
            <span>🚀 项目深挖段落</span>
            <el-button type="primary" size="small" @click="addProjectItem">➕ 增添项目经历</el-button>
          </div>
          <div v-for="(proj, idx) in editForm.projects" :key="idx" class="form-project-box">
            <div class="proj-box-title">项目经历 #{{ idx + 1 }} <el-button type="danger" link @click="editForm.projects.splice(idx, 1)">移除</el-button></div>
            <el-row :gutter="10" style="margin-bottom:8px;">
              <el-col :span="12"><el-input v-model="proj.name" placeholder="项目名称" /></el-col>
              <el-col :span="12"><el-input v-model="proj.role" placeholder="担任角色" /></el-col>
            </el-row>
            <el-input v-model="proj.description" type="textarea" :rows="3" placeholder="核心工作与技术实现" />
          </div>
        </el-form>
      </template>
      <template #footer>
        <div class="drawer-footer">
          <el-button @click="editDrawerVisible = false">取消</el-button>
          <el-button type="success" class="zh-save-btn" @click="saveResumeDetail">✅ 提交修改并同步</el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import { Delete } from '@element-plus/icons-vue';
import axios from 'axios';

const currentUserId = 10314; 
const resumeList = ref([]);
const loading = ref(false);

// 弹窗状态机
const viewDialogVisible = ref(false);
const editDrawerVisible = ref(false);

const detailData = ref(null);
const editForm = ref({ name: '', phone: '', email: '', city: '', target_role: '', education: [], work_experience: [], skills: [], projects: [] });
const activeResumeId = ref(null);

const fetchList = async () => {
  loading.value = true;
  try {
    const res = await axios.get(`/api/resume/list?user_id=${currentUserId}`);
    resumeList.value = res.data;
  } catch (err) {
    ElMessage.error('加载简历列表失败');
  } finally {
    loading.value = false;
  }
};

// 触发查看详情（纯只读优雅预览）
const handleView = async (resumeId) => {
  try {
    const res = await axios.get(`/api/resume/detail/${resumeId}`);
    const raw = res.data;
    
    // Normalize Job Seeker format to Interviewer format
    if (raw.skills && Array.isArray(raw.skills) && typeof raw.skills[0] === 'string') {
      raw.skills = [{ category: '综合技能', items: raw.skills }];
    }
    if (raw.education && Array.isArray(raw.education)) {
      raw.education = raw.education.map(e => ({
        ...e,
        period: e.period || (e.start_date ? `${e.start_date} - ${e.end_date}` : '')
      }));
    }
    if (raw.projects && Array.isArray(raw.projects)) {
      raw.projects = raw.projects.map(p => ({
        ...p,
        description: p.description || p.highlights || ''
      }));
    }

    detailData.value = raw;
    viewDialogVisible.value = true;
  } catch (err) {
    ElMessage.error('加载详情失败');
  }
};

// 触发在线编辑（滑出抽屉表单）
const handleEdit = async (resumeId) => {
  activeResumeId.value = resumeId;
  try {
    const res = await axios.get(`/api/resume/detail/${resumeId}`);
    const raw = res.data;
    
    // Normalize Job Seeker format to Interviewer format
    if (raw.skills && Array.isArray(raw.skills) && typeof raw.skills[0] === 'string') {
      raw.skills = [{ category: '综合技能', items: raw.skills }];
    }
    if (raw.education && Array.isArray(raw.education)) {
      raw.education = raw.education.map(e => ({
        ...e,
        period: e.period || (e.start_date ? `${e.start_date} - ${e.end_date}` : '')
      }));
    }
    if (raw.projects && Array.isArray(raw.projects)) {
      raw.projects = raw.projects.map(p => ({
        ...p,
        description: p.description || p.highlights || ''
      }));
    }

    // 抹平 skills 转换为逗号字符串方便编辑
    if (raw.skills && Array.isArray(raw.skills)) {
      raw.skills = raw.skills.map(s => ({
        category: s.category || '',
        skillsString: s.items ? s.items.join('，') : (s.skillsString || '')
      }));
    }
    // 容错处理
    if (!raw.education) raw.education = [];
    if (!raw.work_experience) raw.work_experience = [];
    if (!raw.skills) raw.skills = [];
    if (!raw.projects) raw.projects = [];
    
    editForm.value = raw;
    editDrawerVisible.value = true;
  } catch (err) {
    ElMessage.error('读取简历数据失败');
  }
};

// 提交编辑更新
const saveResumeDetail = async () => {
  try {
    const payload = JSON.parse(JSON.stringify(editForm.value));
    payload.skills = payload.skills.map(s => ({
      category: s.category,
      items: s.skillsString ? s.skillsString.split(/[，,]/).map(item => item.trim()) : []
    }));

    await axios.put(`/api/resume/detail/${activeResumeId.value}`, payload);
    ElMessage.success('✅ 简历资产在线同步更新成功！');
    editDrawerVisible.value = false;
    fetchList();
  } catch (err) {
    ElMessage.error('❌ 同步失败，请检查格式');
  }
};

// 一键设为默认
const setDefault = async (resumeId) => {
  try {
    await axios.post(`/api/resume/set-default/${resumeId}?user_id=${currentUserId}`);
    ElMessage.success('🔒 默认面试锁定简历成功！');
    fetchList();
  } catch (err) {
    ElMessage.error('设为默认失败');
  }
};

const addEducationItem = () => editForm.value.education.push({ school: '', major: '', period: '' });
const addWorkExperienceItem = () => editForm.value.work_experience.push({ company: '', position: '', period: '', location: '', description: '' });
const addSkillItem = () => editForm.value.skills.push({ category: '', skillsString: '' });
const addProjectItem = () => editForm.value.projects.push({ name: '', role: '', description: '' });

const formatDate = (d) => d ? new Date(d).toLocaleString() : '';

onMounted(fetchList);
</script>

<style scoped>
.resume-manager-container { 
  padding: 25px; 
  background: var(--gradient-bg-light); 
  min-height: 88vh; 
}

.list-card, .detail-card {
  border-radius: var(--radius-lg) !important;
  box-shadow: var(--shadow-soft) !important;
  border: 1px solid var(--line) !important;
  background: var(--gradient-card-soft) !important;
  backdrop-filter: blur(10px);
}

.resume-item { 
  display: flex; 
  justify-content: space-between; 
  align-items: center; 
  padding: 15px; 
  border: 1px solid var(--line); 
  margin-bottom: 12px; 
  border-radius: var(--radius-md); 
  cursor: pointer; 
  transition: all var(--motion-base); 
  background: rgba(255, 255, 255, 0.6);
}

.resume-item:hover, .resume-item.active { 
  border-color: var(--brand-primary); 
  background: rgba(37, 99, 255, 0.05); 
  transform: translateX(4px);
  box-shadow: var(--shadow-soft);
}

.item-meta h4 { 
  margin: 0 0 6px 0; 
  color: var(--ink); 
  font-weight: 700;
}

.item-meta p { 
  margin: 0 0 6px 0; 
  font-size: 13px; 
  color: var(--muted); 
}

.time-label { 
  font-size: 11px; 
  color: var(--muted); 
}

.card-header { 
  display: flex; 
  justify-content: space-between; 
  align-items: center; 
  font-weight: bold; 
  color: var(--ink);
}

.select-placeholder { 
  text-align: center; 
  color: var(--muted); 
  padding: 100px 0; 
}

.empty-tip { 
  text-align: center; 
  color: var(--muted); 
  padding: 40px 0; 
}

/* ============================================================
   职航 VIS 柔和卡片样式 - 动态表单列表
   ============================================================ */
.form-section-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 20px 0 12px 0;
  font-size: 15px;
  font-weight: 700;
  color: var(--ink);
}

/* 动态子条目小卡片 */
.dynamic-sub-card {
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid var(--line);
  padding: 10px 14px;
  border-radius: var(--radius-md);
  margin-bottom: 10px;
  transition: all var(--motion-base);
}

.dynamic-sub-card:hover {
  background: #ffffff;
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-soft);
}

/* 独立项目大卡片框架 */
.dynamic-project-card {
  background: #ffffff;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  padding: 16px;
  margin-bottom: 14px;
  box-shadow: var(--shadow-soft);
  transition: all var(--motion-base);
}

.dynamic-project-card:hover {
  box-shadow: var(--shadow-medium);
  transform: translateY(-2px);
}

.project-card-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12px;
  font-size: 13px;
  font-weight: 600;
  color: var(--brand-primary);
}

/* 表单项美化 */
.el-form-item__label {
  font-weight: 600;
  color: var(--ink);
}

.el-input__wrapper {
  background: rgba(255, 255, 255, 0.88) !important;
}

/* ============================================================
   职航 VIS 高颜值表格与抽屉样式
   ============================================================ */
.page-header {
  margin-bottom: 24px;
}

.eyebrow {
  font-size: 11px;
  font-weight: 950;
  letter-spacing: 0.12em;
  color: var(--brand-primary);
  margin-bottom: 4px;
  text-transform: uppercase;
}

.display-title {
  font-size: 26px;
  font-weight: 800;
  background: var(--display-gradient);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0 0 24px 0;
}

.main-list-card {
  border: 1px solid var(--line) !important;
  border-radius: var(--radius-lg) !important;
  background: #ffffff !important;
  box-shadow: var(--shadow-soft) !important;
}

.candidate-name-text {
  font-weight: 700;
  color: var(--ink);
  font-size: 15px;
}

.role-tag {
  font-weight: 600;
  border-radius: var(--radius-sm) !important;
}

.time-text,
.un-default-text {
  font-size: 13px;
  color: var(--muted);
}

.status-badge {
  font-weight: 600;
  border-radius: var(--radius-round) !important;
  padding: 4px 12px !important;
}

/* 🌟 彻底干掉丑陋的原生 button，升级为无边框悬浮微光按钮 */
.action-buttons {
  display: flex;
  align-items: center;
  gap: 16px;
}
.zh-text-btn {
  background: none;
  border: none;
  padding: 0;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}
.zh-text-btn::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 0;
  height: 2px;
  transition: width 0.2s ease;
}
.zh-text-btn:hover::after {
  width: 100%;
}

/* 查看按钮：优雅深海蓝 */
.btn-view { color: #2563ff; }
.btn-view::after { background-color: #2563ff; }
.btn-view:hover { color: #1746c7; }

/* 编辑按钮：极光青绿 */
.btn-edit { color: #00b8a9; }
.btn-edit::after { background-color: #00b8a9; }
.btn-edit:hover { filter: brightness(0.85); }

/* 设为默认：阳光金黄 */
.btn-default { color: #f59e0b; }
.btn-default::after { background-color: #f59e0b; }
.btn-default:hover { color: #d97706; }

/* 只读预览视图样式 */
.resume-preview-wrapper {
  padding: 10px 20px;
  color: var(--ink);
}

.preview-base-info h3 {
  font-size: 22px;
  font-weight: 700;
  margin: 0 0 8px 0;
  color: var(--ink);
}

.preview-base-info p {
  font-size: 14px;
  color: var(--muted);
  margin: 0 0 12px 0;
}

.preview-target {
  font-size: 14px;
  color: var(--ink);
  margin-bottom: 16px;
}

.preview-target strong {
  color: var(--brand-primary);
  font-weight: 700;
}

.item-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.bold-title {
  font-weight: 700;
  color: var(--ink);
  font-size: 15px;
}

.sub-text {
  font-size: 13px;
  color: var(--muted);
}

.skill-cate {
  font-weight: 700;
  color: var(--brand-primary);
  margin-right: 6px;
}

.skill-items {
  color: var(--ink);
  font-size: 14px;
}

.proj-desc {
  font-size: 14px;
  color: var(--muted);
  line-height: 1.6;
  margin: 8px 0 0 0;
}

.role-badge {
  font-size: 12px;
  color: var(--cyan);
  font-weight: 600;
  background: rgba(0, 184, 169, 0.08);
  padding: 2px 10px;
  border-radius: var(--radius-sm);
}

/* 抽屉表单样式 */
.form-section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 24px 0 14px 0;
  font-size: 15px;
  font-weight: 700;
  color: var(--ink);
  padding-bottom: 8px;
  border-bottom: 2px solid var(--line);
}

.form-item-box {
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid var(--line);
  padding: 12px 14px;
  border-radius: var(--radius-md);
  margin-bottom: 12px;
  transition: all var(--motion-base);
}

.form-item-box:hover {
  background: #ffffff;
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-soft);
}

.form-project-box {
  background: #ffffff;
  border: 1px solid var(--line);
  border-radius: var(--radius-lg);
  padding: 18px;
  margin-bottom: 16px;
  box-shadow: var(--shadow-soft);
  transition: all var(--motion-base);
}

.form-project-box:hover {
  box-shadow: var(--shadow-medium);
  transform: translateY(-2px);
}

.proj-box-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  font-size: 14px;
  font-weight: 700;
  color: var(--brand-primary);
}

.drawer-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
}

.zh-save-btn {
  min-width: 160px;
  font-weight: 700 !important;
  background: linear-gradient(135deg, #2563ff 0%, #00b8a9 100%) !important;
  border: none !important;
  box-shadow: 0 8px 20px rgba(37, 99, 255, 0.24) !important;
}

.zh-save-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 28px rgba(37, 99, 255, 0.32) !important;
}
</style>
