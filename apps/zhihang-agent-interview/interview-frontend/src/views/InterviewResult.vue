<template>
  <div class="congrats-page-container">
    <!-- 背景流光球 -->
    <div class="bg-glow bg-glow-1"></div>
    <div class="bg-glow bg-glow-2"></div>

    <div class="congrats-card">
      <div class="congrats-header">
        <span class="congrats-icon">🎉</span>
        <h2 class="congrats-title">模拟面试已圆满结束！</h2>
        <p class="congrats-subtitle">
          恭喜您完成了本次 AI 模拟面试，数字人考官已将您的答题表现提交给智能分析舱。
        </p>
      </div>

      <!-- 综合打分环状展示 -->
      <div class="score-showcase">
        <div class="score-circle-wrapper" :class="{ 'is-loading': loading }">
          <div class="score-circle">
            <template v-if="loading">
              <div class="score-spinner"></div>
              <span class="score-label">报告生成中</span>
            </template>
            <template v-else>
              <span class="score-num">{{ totalScore !== null ? totalScore : 85 }}</span>
              <span class="score-unit">分</span>
              <span class="score-label">综合得分</span>
            </template>
          </div>
        </div>
      </div>

      <div class="congrats-actions">
        <el-button 
          type="primary" 
          size="large" 
          class="action-btn btn-view-detail" 
          :loading="loading" 
          @click="showDetails = true"
        >
          📊 查看本次面试详情报告
        </el-button>
        <el-button 
          size="large" 
          class="action-btn btn-back-lobby" 
          @click="goBackLobby"
        >
          返回考官挑选大厅
        </el-button>
      </div>
    </div>

    <!-- 弹出的详情页面（对话框） -->
    <el-dialog
      v-model="showDetails"
      title="📋 本次面试评估报告详情"
      width="80%"
      class="report-dialog"
      destroy-on-close
      append-to-body
    >
      <div class="report-dialog-content">
        <!-- 📹 面试录像回放 -->
        <el-card class="report-block-card" shadow="never">
          <div class="section-sub-title">📹 面试录像回放</div>
          <div class="video-container-box">
            <video
              v-if="videoUrl && showDetails"
              :key="videoUrl"
              controls
              preload="auto"
              width="100%"
              height="auto"
              class="zh-native-video"
              :src="videoUrl"
            >
              您的浏览器不支持视频播放，请检查 MinIO 存储桶公开策略。
            </video>
            <el-empty v-else description="视频正在上传或处理中..." />
          </div>
        </el-card>

        <!-- 📝 面试总结评估 -->
        <el-card class="report-block-card" shadow="never" v-loading="loading">
          <div class="section-sub-title">📝 面试总结评估</div>

          <div class="eval-sub-section">
            <div class="inner-title">💡 综合诊断评价</div>
            <p class="evaluation-text-p" v-text="formatPlaceholder(strengthsText) || '暂无系统诊断评价...'"></p>
          </div>

          <el-divider class="zh-divider" />

          <div class="eval-sub-section">
            <div class="inner-title">🛠️ 针对性优化路径与后续学习计划</div>
            <div class="suggestion-highlight-box">
              <div 
                v-for="(step, index) in parsedImprovementPlan" 
                :key="index" 
                class="suggestion-step-item"
              >
                <span class="step-num">{{ index + 1 }}</span>
                <p v-text="formatPlaceholder(step.replace(/^([\d+\.\s、\-\*•]+)/g, ''))"></p>
              </div>

              <div v-if="parsedImprovementPlan.length === 0" class="empty-plan-tip">
                暂无针对性的个性化改进计划。
              </div>
            </div>
          </div>
        </el-card>

        <!-- 📊 各小题精细化打分列表 -->
        <el-card class="report-block-card" shadow="never">
          <div class="section-sub-title">📊 各小题精细化打分列表</div>

          <el-collapse v-if="hasQAData" v-model="activeQuestions">
            <el-collapse-item
              v-for="(qa, index) in qaList"
              :key="qa.qa_id"
              :title="`问题 ${index + 1}: ${qa.question_text ? qa.question_text.substring(0, 30) : '未知问题'}...`"
              :name="index"
            >
              <div class="qa-detail">
                <p><strong>完整问题：</strong>{{ qa.question_text }}</p>
                <p><strong>你的回答：</strong>{{ qa.answer_text || '未回答' }}</p>
                <el-divider dense />
                <div class="scores-row">
                  <span class="score-item">技术栈分：<el-text type="primary" size="large"><b>{{ qa.tech_score || 0 }}</b></el-text></span>
                  <span class="score-item">逻辑严密：<el-text type="success" size="large"><b>{{ qa.logic_score || 0 }}</b></el-text></span>
                  <span class="score-item">沟通表达：<el-text type="warning" size="large"><b>{{ qa.communication_score || 0 }}</b></el-text></span>
                </div>
              </div>
            </el-collapse-item>
          </el-collapse>

          <div v-else class="qa-list-placeholder">
            <p class="empty-tip">暂无题目打分详情数据，后台异步计算完成后将在此展示详情列表。</p>
          </div>
        </el-card>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button type="primary" @click="showDetails = false">关闭窗口</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import axios from 'axios';

const router = useRouter();
const route = useRoute();
const sessionId = route.query.sessionId || 101;

const showDetails = ref(false); // 是否显示详情弹窗
const totalScore = ref(null);   // 综合得分
const videoUrl = ref('');
const strengthsText = ref('AI 评估报告正在智能生成中，请稍候...');
const improvementPlan = ref('');
const isAnalyzed = ref(false);
const loading = ref(true);
const qaList = ref([]);
const hasQAData = ref(false);
const activeQuestions = ref([0]);

const parsedImprovementPlan = computed(() => {
  if (!improvementPlan.value) return [];
  return improvementPlan.value
    .split('\n')
    .map(item => item.trim())
    .filter(item => item.length > 0);
});

const formatPlaceholder = (text) => {
  if (!text) return '';
  const dict = {
    product_id: '产品ID',
    device_id: '设备ID',
    device_secret: '设备密钥',
    tenant_id: '租户ID',
    user_id: '用户ID',
    username: '用户名',
    password: '密码',
    token: 'Token',
    session_id: '会话ID'
  };
  return text.replace(/\$\{(\w+)\}/g, (match, p1) => {
    return dict[p1] ? `[${dict[p1]}]` : `[${p1}]`;
  });
};

const goBackLobby = () => {
  router.push('/interview/room'); // 返回考官大厅正确路由路径为 /interview/room
};

let pollTimer = null;
let pollCount = 0;
const maxPolls = 15; // 最多轮询15次 (30秒)

const fetchDetail = async () => {
  try {
    const res = await axios.get(`/api/interview/history/detail/${sessionId}`);
    if (res.data) {
      videoUrl.value = res.data.video_url;
      strengthsText.value = res.data.summary_text || '';
      improvementPlan.value = res.data.improvement_plan || '';
      isAnalyzed.value = res.data.is_analyzed || false;
      totalScore.value = res.data.total_score !== undefined ? res.data.total_score : null; // 获取综合打分
      
      if (res.data.qa_records && res.data.qa_records.length > 0) {
        qaList.value = res.data.qa_records;
        hasQAData.value = true;
      }
      
      // 如果已生成好报告，停止轮询，结束 loading 状态
      if (isAnalyzed.value) {
        stopPolling();
        loading.value = false;
      }
    }
  } catch (error) {
    console.error("加载面试详情异常:", error);
    if (pollCount >= maxPolls) {
      stopPolling();
      loading.value = false;
      strengthsText.value = strengthsText.value || '评估加载异常，请稍后刷新重试。';
    }
  }
};

const startPolling = () => {
  if (pollTimer) return;
  pollCount = 0;
  pollTimer = setInterval(async () => {
    pollCount++;
    console.log(`⏳ 正在轮询面试报告生成状态 (${pollCount}/${maxPolls})...`);
    await fetchDetail();
    if (pollCount >= maxPolls) {
      console.warn("⚠️ 轮询达到上限次数，自动结束。");
      stopPolling();
      loading.value = false;
    }
  }, 2000);
};

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
};

onMounted(async () => {
  await fetchDetail();
  if (!isAnalyzed.value) {
    startPolling();
  }
});

onBeforeUnmount(() => {
  stopPolling();
});
</script>

<style scoped>
.congrats-page-container {
  display: flex !important;
  justify-content: center !important;
  align-items: center !important;
  padding: 40px;
  background: linear-gradient(135deg, #f0f4fa 0%, #e2eaf7 100%);
  min-height: 90vh;
  position: relative;
  overflow: hidden;
  box-sizing: border-box;
}

/* Background floating blurs */
.bg-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(100px);
  opacity: 0.5;
  z-index: 1;
}
.bg-glow-1 {
  width: 350px;
  height: 350px;
  background: radial-gradient(circle, rgba(37, 99, 255, 0.2) 0%, rgba(37, 99, 255, 0) 70%);
  top: -50px;
  right: -50px;
}
.bg-glow-2 {
  width: 450px;
  height: 450px;
  background: radial-gradient(circle, rgba(0, 184, 169, 0.15) 0%, rgba(0, 184, 169, 0) 70%);
  bottom: -100px;
  left: -100px;
}

/* Glassmorphic congrats card */
.congrats-card {
  position: relative;
  z-index: 10;
  background: rgba(255, 255, 255, 0.8) !important;
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.7) !important;
  border-radius: 28px !important;
  padding: 50px 40px;
  width: 100%;
  max-width: 600px;
  text-align: center;
  box-shadow: 
    0 30px 60px -15px rgba(28, 42, 75, 0.08),
    0 0 1px 1px rgba(28, 42, 75, 0.02) !important;
  animation: zh-scale-in 0.4s cubic-bezier(0.34, 1.56, 0.64, 1) both;
}

.congrats-icon {
  font-size: 54px;
  display: block;
  margin-bottom: 16px;
  animation: zh-bounce 2s infinite ease-in-out;
}

.congrats-title {
  font-size: 28px;
  font-weight: 850;
  color: #13213a;
  margin: 0 0 12px 0;
  background: linear-gradient(135deg, #13213a 0%, #2563ff 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.congrats-subtitle {
  font-size: 14.5px;
  color: #63718c;
  line-height: 1.6;
  margin: 0 0 40px 0;
  padding: 0 10px;
}

/* Score display with animated ring */
.score-showcase {
  display: flex;
  justify-content: center;
  margin-bottom: 44px;
}

.score-circle-wrapper {
  position: relative;
  width: 180px;
  height: 180px;
  border-radius: 50%;
  padding: 8px;
  background: linear-gradient(135deg, #2563ff 0%, #00b8a9 100%);
  box-shadow: 0 12px 28px rgba(37, 99, 255, 0.25);
  animation: zh-pulse-ring 2s infinite alternate;
}

.score-circle-wrapper.is-loading {
  background: linear-gradient(135deg, #cbd5e1 0%, #94a3b8 100%);
  box-shadow: 0 8px 16px rgba(148, 163, 184, 0.15);
}

.score-circle {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  position: relative;
}

.score-num {
  font-size: 56px;
  font-weight: 900;
  color: #2563ff;
  line-height: 1;
  background: linear-gradient(135deg, #2563ff 0%, #1746c7 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.score-unit {
  font-size: 14px;
  font-weight: 800;
  color: #63718c;
  position: absolute;
  top: 48px;
  right: 42px;
}

.score-label {
  font-size: 12px;
  font-weight: 700;
  color: #94a3b8;
  margin-top: 4px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

/* Spinner for loading state */
.score-spinner {
  width: 44px;
  height: 44px;
  border: 4px solid rgba(148, 163, 184, 0.15);
  border-top-color: #94a3b8;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 8px;
}

/* Button groups */
.congrats-actions {
  display: flex;
  flex-direction: column;
  gap: 16px;
  align-items: center;
}

.action-btn {
  width: 280px !important;
  height: 48px !important;
  border-radius: 12px !important;
  font-weight: 700 !important;
  font-size: 14.5px !important;
  transition: all 0.2s ease !important;
  margin: 0 !important;
}

.btn-view-detail {
  background: linear-gradient(135deg, #2563ff 0%, #00b8a9 100%) !important;
  border: none !important;
  color: #ffffff !important;
  box-shadow: 0 8px 20px rgba(37, 99, 255, 0.24) !important;
}

.btn-view-detail:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 12px 28px rgba(37, 99, 255, 0.35) !important;
}

.btn-back-lobby {
  background: #ffffff !important;
  border: 1px solid rgba(19, 33, 58, 0.1) !important;
  color: #63718c !important;
  box-shadow: 0 4px 10px rgba(28, 42, 75, 0.02) !important;
}

.btn-back-lobby:hover {
  background: #f8fbff !important;
  color: #2563ff !important;
  border-color: rgba(37, 99, 255, 0.2) !important;
}

/* Dialog and detailed report items */
:deep(.report-dialog) {
  border-radius: 20px !important;
  overflow: hidden;
}

:deep(.report-dialog .el-dialog__header) {
  padding: 24px 30px !important;
  margin-right: 0 !important;
  border-bottom: 1px solid #e2e8f0;
}

:deep(.report-dialog .el-dialog__title) {
  font-weight: 800;
  color: #13213a;
  font-size: 18px;
}

:deep(.report-dialog .el-dialog__body) {
  padding: 30px !important;
  max-height: 70vh;
  overflow-y: auto;
  background: #f8fafc;
}

.report-dialog-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.report-block-card {
  border: 1px solid #e2e8f0 !important;
  border-radius: 12px !important;
  background: #ffffff !important;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05) !important;
  padding: 24px !important;
  width: 100% !important;
}

.section-sub-title {
  font-size: 15px;
  font-weight: 800;
  color: #13213a;
  margin-bottom: 18px;
  border-left: 4px solid #2563ff;
  padding-left: 10px;
}

.video-container-box {
  background: #0d1b36;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: inset 0 0 24px rgba(0,0,0,0.4);
  max-width: 800px;
  margin: 0 auto;
  width: 100%;
}

.zh-native-video {
  display: block;
  outline: none;
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: contain;
}

.inner-title {
  font-size: 14px;
  font-weight: 700;
  color: #2563ff;
  margin-bottom: 8px;
}

.evaluation-text-p {
  position: relative;
  font-size: 14px;
  color: #334155;
  line-height: 1.8;
  margin: 0;
  background: linear-gradient(90deg, #f3f7fd 0%, #fafdff 100%) !important;
  padding: 20px 24px 20px 38px;
  border-radius: 10px;
  border: 1px solid rgba(37, 99, 255, 0.05) !important;
}

.evaluation-text-p::before {
  content: '';
  position: absolute;
  left: 14px;
  top: 18px;
  bottom: 18px;
  width: 4px;
  background: linear-gradient(180deg, #3b82f6 0%, #10b981 100%) !important;
  border-radius: 99px;
}

.suggestion-highlight-box {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.suggestion-step-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  background: #ffffff !important;
  border: 1px solid rgba(37, 99, 255, 0.06) !important;
  padding: 16px 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(31, 59, 104, 0.01);
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.2s ease, box-shadow 0.2s ease !important;
}

.suggestion-step-item:hover {
  transform: translateY(-2px) !important;
  border-color: rgba(37, 99, 255, 0.2) !important;
  box-shadow: 0 8px 16px -4px rgba(37, 99, 255, 0.06) !important;
}

.step-num {
  background: linear-gradient(135deg, #2563ff 0%, #1d4ed8 100%) !important;
  color: #ffffff;
  font-size: 11px;
  font-weight: 800;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 8px rgba(37, 99, 255, 0.2) !important;
}

.suggestion-step-item p {
  margin: 0;
  font-size: 13.5px;
  color: #334155;
  line-height: 1.55;
}

.zh-divider {
  margin: 16px 0 !important;
  border-top-color: rgba(37, 99, 255, 0.05) !important;
}

.qa-list-placeholder {
  padding: 24px 0;
  text-align: center;
  border: 1px dashed rgba(37, 99, 255, 0.12);
  border-radius: 10px;
  background: #fafcff;
}

.empty-tip {
  font-size: 13px;
  color: #94a3b8;
  margin: 0;
}

.qa-detail {
  padding: 12px;
  background-color: #f8fbff;
  border-radius: 10px;
  border: 1px solid rgba(37, 99, 255, 0.04);
}

.scores-row {
  display: flex;
  justify-content: space-around;
  background-color: #f1f5f9;
  padding: 10px;
  border-radius: 8px;
}

.score-item {
  font-size: 13px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  padding-top: 10px;
}

/* Animations */
@keyframes zh-scale-in {
  from { opacity: 0; transform: scale(0.95); }
  to { opacity: 1; transform: scale(1); }
}

@keyframes zh-bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

@keyframes zh-pulse-ring {
  from { box-shadow: 0 12px 28px rgba(37, 99, 255, 0.2); }
  to { box-shadow: 0 12px 32px rgba(37, 99, 255, 0.35); }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>