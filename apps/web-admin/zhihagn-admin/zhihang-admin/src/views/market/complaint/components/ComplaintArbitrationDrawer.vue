<template>
  <el-drawer
    v-model="visible"
    title="客诉仲裁审阅面板"
    size="70%"
    destroy-on-close
    @close="handleClose"
  >
    <div v-loading="loading" class="drawer-content">
      <template v-if="complaintDetail">
        <!-- 原告与被告画像面板 -->
        <el-card class="info-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>投诉详情</span>
              <el-tag :type="getStatusType(complaintDetail.status)">
                {{ getStatusText(complaintDetail.status) }}
              </el-tag>
            </div>
          </template>
          
          <el-descriptions :column="2" border>
            <el-descriptions-item label="客诉单号">
              {{ complaintDetail.complaintId }}
            </el-descriptions-item>
            <el-descriptions-item label="提交时间">
              {{ formatTime(complaintDetail.createdAt) }}
            </el-descriptions-item>
            <el-descriptions-item label="举报人">
              {{ desensitizeName(complaintDetail.complainantName) }}
            </el-descriptions-item>
            <el-descriptions-item label="被举报对象">
              <el-tag size="small" :type="getTargetTypeTag(complaintDetail.targetType)">
                {{ getTargetTypeName(complaintDetail.targetType) }}
              </el-tag>
              <span style="margin-left: 8px;">{{ complaintDetail.targetName || getTargetDefaultName() }}</span>
            </el-descriptions-item>
          </el-descriptions>
          
          <!-- 投诉文本 -->
          <div class="complaint-text-section">
            <h4>投诉原因</h4>
            <div class="complaint-text">{{ complaintDetail.reason || '暂无详细描述' }}</div>
          </div>
          
          <!-- 被投诉对象状态信息 -->
          <div class="target-status-section" v-if="complaintDetail.companyName || complaintDetail.jobTitle">
            <h4>被投诉对象当前状态</h4>
            <div class="status-info">
              <div v-if="complaintDetail.companyName">
                <span>企业名称：</span>
                <strong>{{ complaintDetail.companyName }}</strong>
              </div>
              <div v-if="complaintDetail.companyCreditScore !== undefined" class="credit-score">
                <span>企业信用分：</span>
                <el-tag :type="getCreditScoreType(complaintDetail.companyCreditScore)" size="large">
                  {{ complaintDetail.companyCreditScore }} 分
                </el-tag>
              </div>
              <div v-if="complaintDetail.jobTitle">
                <span>岗位名称：</span>
                <strong>{{ complaintDetail.jobTitle }}</strong>
              </div>
              <div v-if="complaintDetail.jobStatus">
                <span>岗位状态：</span>
                <el-tag :type="complaintDetail.jobStatus === 'rejected' ? 'danger' : 'success'">
                  {{ complaintDetail.jobStatus === 'rejected' ? '已被迫下架' : '正常上架' }}
                </el-tag>
              </div>
            </div>
          </div>
        </el-card>

        <!-- 证据链可视化画廊 -->
        <el-card class="evidence-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>证据材料</span>
              <el-badge :value="evidenceList.length" type="primary" />
            </div>
          </template>
          
          <div v-if="evidenceList.length > 0" class="evidence-gallery">
            <el-image
              v-for="(img, index) in evidenceList"
              :key="index"
              :src="img"
              :preview-src-list="evidenceList"
              :initial-index="index"
              fit="cover"
              class="evidence-image"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                  <span>加载失败</span>
                </div>
              </template>
            </el-image>
          </div>
          <el-empty v-else description="暂无证据材料" />
        </el-card>

        <!-- 下发仲裁书操作区 -->
        <el-card class="action-card" shadow="never">
          <template #header>
            <div class="card-header">
              <span>仲裁裁决</span>
              <el-tag type="danger" effect="dark">高危操作</el-tag>
            </div>
          </template>
          
          <el-form :model="arbitrationForm" :rules="arbitrationRules" ref="formRef" label-width="120px">
            <el-form-item label="裁决结论" prop="verdict">
              <el-input
                v-model="arbitrationForm.verdict"
                type="textarea"
                :rows="6"
                placeholder="请填写详细的裁决结论文本，例如：经调查，该岗位存在虚假宣传行为，判定投诉成立。"
              />
              <div class="form-tip">此文案将作为官方仲裁结果记录并通知双方</div>
            </el-form-item>
            
            <el-divider content-position="left">惩戒配置</el-divider>
            
            <el-form-item label="强制下架岗位">
              <el-switch
                v-model="arbitrationForm.shouldBanJob"
                active-text="是"
                inactive-text="否"
              />
              <div class="form-tip">开启后将立即下架关联岗位，并通知HR</div>
            </el-form-item>
            
            <el-form-item label="扣减信用分" prop="deductScore">
              <el-input-number
                v-model="arbitrationForm.deductScore"
                :min="0"
                :max="100"
                :step="5"
                controls-position="right"
                style="width: 200px"
              />
              <span style="margin-left: 10px;">分</span>
              <div class="form-tip">建议扣分范围：5-30分，严重违规可扣更多</div>
            </el-form-item>
            
            <el-form-item>
              <el-button 
                type="primary" 
                @click="handleSubmitArbitration"
                :loading="submitting"
                v-auth="'sys:complaint:verdict'"
              >
                <el-icon><DocumentChecked /></el-icon>
                下发仲裁书
              </el-button>
              <el-button @click="handleClose">取消</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </template>
    </div>
  </el-drawer>
</template>

<script setup>
import { ref, reactive, watch, computed } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { Picture, CircleCheckFilled, CircleClose, DocumentChecked } from '@element-plus/icons-vue';
import { getComplaintDetail, submitArbitration } from '@/api/complaint';

const props = defineProps({
  modelValue: Boolean,
  complaintId: Number
});

const emit = defineEmits(['update:modelValue', 'refresh']);

const visible = ref(false);
const loading = ref(false);
const submitting = ref(false);
const complaintDetail = ref(null);
const formRef = ref(null);

// 仲裁表单
const arbitrationForm = reactive({
  verdict: '',
  shouldBanJob: false,
  deductScore: 15
});

// 表单验证规则
const arbitrationRules = {
  verdict: [
    { required: true, message: '请填写裁决结论', trigger: 'blur' },
    { min: 5, message: '裁决结论至少5个字符', trigger: 'blur' }
  ],
  deductScore: [
    { required: true, message: '请输入扣减分数', trigger: 'blur' }
  ]
};

// 监听visible变化
watch(() => props.modelValue, (val) => {
  visible.value = val;
  if (val && props.complaintId) {
    fetchComplaintDetail();
  }
});

watch(visible, (val) => {
  emit('update:modelValue', val);
});

// 获取客诉详情
const fetchComplaintDetail = async () => {
  loading.value = true;
  try {
    const res = await getComplaintDetail(props.complaintId);
    
    if (res) {
      complaintDetail.value = res;
      
      // 重置表单
      resetForm();
    } else {
      ElMessage.error('获取详情失败');
    }
  } catch (error) {
    console.error('获取客诉详情失败:', error);
    ElMessage.error('获取详情失败');
  } finally {
    loading.value = false;
  }
};

// 解析证据列表
const evidenceList = computed(() => {
  if (!complaintDetail.value || !complaintDetail.value.evidence) {
    return [];
  }
  
  try {
    const evidence = typeof complaintDetail.value.evidence === 'string'
      ? JSON.parse(complaintDetail.value.evidence)
      : complaintDetail.value.evidence;
    
    return Array.isArray(evidence) ? evidence : [];
  } catch (e) {
    console.error('解析证据失败:', e);
    return [];
  }
});

// 提交仲裁
const handleSubmitArbitration = async () => {
  try {
    await formRef.value.validate();
    
    // 二次确认
    await ElMessageBox.confirm(
      '确认要下发仲裁书吗？此操作不可撤销！',
      '高危操作确认',
      {
        confirmButtonText: '确定下发',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    );
    
    submitting.value = true;
    
    const data = {
      complaintId: props.complaintId,
      verdict: arbitrationForm.verdict,
      shouldBanJob: arbitrationForm.shouldBanJob,
      deductScore: arbitrationForm.deductScore
    };
    
    await submitArbitration(data);
    
    ElMessage.success('仲裁书下发成功');
    handleClose();
    emit('refresh');
  } catch (error) {
    if (error !== 'cancel') {
      console.error('提交仲裁失败:', error);
      ElMessage.error('提交失败');
    }
  } finally {
    submitting.value = false;
  }
};

// 关闭抽屉
const handleClose = () => {
  visible.value = false;
  resetForm();
};

// 重置表单
const resetForm = () => {
  arbitrationForm.verdict = '';
  arbitrationForm.shouldBanJob = false;
  arbitrationForm.deductScore = 15;
  
  if (formRef.value) {
    formRef.value.clearValidate();
  }
};

// 工具函数
const desensitizeName = (name) => {
  if (!name || name.length < 2) return '*';
  return name.charAt(0) + '*'.repeat(name.length - 1);
};

const getTargetTypeName = (type) => {
  const map = {
    company: '企业',
    job: '岗位',
    seeker: '求职者'
  };
  return map[type] || type;
};

const getTargetTypeTag = (type) => {
  const map = {
    company: '',
    job: 'success',
    seeker: 'warning'
  };
  return map[type] || 'info';
};

const getStatusType = (status) => {
  const map = {
    pending: 'danger',
    processing: 'warning',
    resolved: 'success',
    rejected: 'info'
  };
  return map[status] || 'info';
};

const getStatusText = (status) => {
  const map = {
    pending: '待处理',
    processing: '处理中',
    resolved: '已裁决',
    rejected: '已驳回'
  };
  return map[status] || status;
};

const getTargetStatusInfo = () => {
  if (!complaintDetail.value) return '';
  
  const parts = [];
  if (complaintDetail.value.jobTitle) {
    parts.push(`岗位：${complaintDetail.value.jobTitle}`);
    parts.push(`状态：${complaintDetail.value.jobStatus === 'rejected' ? '已被迫下架' : '正常上架'}`);
  }
  if (complaintDetail.value.companyName) {
    parts.push(`企业：${complaintDetail.value.companyName}`);
    if (complaintDetail.value.companyCreditScore !== undefined) {
      parts.push(`信用分：${complaintDetail.value.companyCreditScore}`);
    }
  }
  
  return parts.join(' | ') || '状态正常';
};

const getTargetDefaultName = () => {
  if (!complaintDetail.value) return '-';
  if (complaintDetail.value.targetType === 'job' && complaintDetail.value.jobTitle) {
    return complaintDetail.value.jobTitle;
  }
  if (complaintDetail.value.targetType === 'company' && complaintDetail.value.companyName) {
    return complaintDetail.value.companyName;
  }
  return '-';
};

const getCreditScoreType = (score) => {
  if (score >= 90) return 'success';
  if (score >= 80) return '';
  if (score >= 60) return 'warning';
  return 'danger';
};

const formatTime = (time) => {
  if (!time) return '-';
  const date = new Date(time);
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hour = String(date.getHours()).padStart(2, '0');
  const minute = String(date.getMinutes()).padStart(2, '0');
  return `${year}-${month}-${day} ${hour}:${minute}`;
};
</script>

<style scoped>
.drawer-content {
  padding: 0 20px 20px;
}

.info-card,
.evidence-card,
.action-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
}

.complaint-text-section,
.target-status-section {
  margin-top: 20px;
}

.complaint-text-section h4,
.target-status-section h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: var(--zh-text-primary);
  border-left: 3px solid var(--zh-color-primary);
  padding-left: 10px;
}

.complaint-text {
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 4px;
  line-height: 1.8;
  color: var(--zh-text-regular);
  white-space: pre-wrap;
}

.credit-score {
  margin-top: 15px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}

.evidence-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 15px;
  padding: 10px 0;
}

.evidence-image {
  width: 100%;
  height: 150px;
  border-radius: 4px;
  cursor: pointer;
  border: 1px solid var(--zh-border-color);
  transition: all 0.3s;
}

.evidence-image:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  background-color: #f5f7fa;
}

.image-error .el-icon {
  font-size: 24px;
  margin-bottom: 5px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
  line-height: 1.5;
}
</style>
