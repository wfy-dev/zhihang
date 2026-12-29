<template>
  <el-drawer v-model="drawerVisible" title="岗位详情与合规图谱" direction="rtl" size="50%">
    <div v-if="loading" class="drawer-loading">
      <el-skeleton :rows="10" animated />
    </div>
    <div v-else class="drawer-content">
      <el-alert
        v-if="companyCreditScore < 60"
        title="高危违规企业旗下岗位"
        type="warning"
        show-icon
        :closable="false"
        class="warning-banner"
      ></el-alert>

      <el-card class="box-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>岗位描述</span>
          </div>
        </template>
        <p>{{ jobDetails.description }}</p>
      </el-card>

      <el-card class="box-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>大模型岗位话术合规分析简报</span>
          </div>
        </template>
        <div class="compliance-report">
          <p><strong>敏感词命中：</strong>{{ jobDetails.compliance?.sensitive_hits ?? 'N/A' }}</p>
          <p><strong>薪资匹配合理度：</strong>{{ jobDetails.compliance?.salary_match_rating ?? 'N/A' }}</p>
        </div>
      </el-card>

      <el-card class="box-card" shadow="never">
        <template #header>
          <div class="card-header">
            <span>发布企业信用背书看板</span>
          </div>
        </template>
        <div class="credit-board">
          <p><strong>企业信用分：</strong><span :class="creditScoreClass">{{ companyCreditScore }}</span></p>
        </div>
      </el-card>
    </div>
  </el-drawer>
</template>

<script setup>
import { ref, computed, watch } from 'vue';

const props = defineProps({
  visible: Boolean,
  jobId: Number,
});

const emit = defineEmits(['update:visible']);

const drawerVisible = computed({
  get: () => props.visible,
  set: (val) => emit('update:visible', val),
});

const loading = ref(false);
const jobDetails = ref({});
const companyCreditScore = ref(0);

const creditScoreClass = computed(() => {
  if (companyCreditScore.value < 60) return 'score-low';
  if (companyCreditScore.value < 80) return 'score-medium';
  return 'score-high';
});

const fetchJobDetails = async () => {
  if (!props.jobId) return;
  loading.value = true;
  // Mock API call
  setTimeout(() => {
    jobDetails.value = {
      id: props.jobId,
      description: '这是一个详细的岗位描述，要求候选人具备...我们承诺提供行业内有竞争力的薪资和福利。欢迎投递简历！',
      compliance: {
        sensitive_hits: 0,
        salary_match_rating: 'A级',
      },
    };
    companyCreditScore.value = Math.random() > 0.5 ? 55 : 95; // Random score for demo
    loading.value = false;
  }, 500);
};

watch(() => props.jobId, (newId) => {
  if (newId && drawerVisible.value) {
    fetchJobDetails();
  }
});

watch(drawerVisible, (isVisible) => {
  if (isVisible && props.jobId) {
    fetchJobDetails();
  }
});
</script>

<style scoped>
.drawer-content {
  padding: 20px;
}
.drawer-loading {
  padding: 20px;
}
.warning-banner {
  margin-bottom: 20px;
}
.box-card {
  margin-bottom: 20px;
}
.card-header {
  font-weight: bold;
}
.score-low {
  color: red;
  font-weight: bold;
}
.score-medium {
  color: orange;
}
.score-high {
  color: green;
}
</style>
