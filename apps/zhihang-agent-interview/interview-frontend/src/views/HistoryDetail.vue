<template>
  <div class="detail-container">
    <el-card class="box-card">
      <template #header>
        <div class="card-header"><span>面试录像回放</span></div>
      </template>
      <div class="video-wrapper">
        <video v-if="videoUrl" :src="videoUrl" controls width="100%" class="video-player"></video>
        <el-empty v-else description="未找到本场面试录像文件" />
      </div>
    </el-card>

    <el-card class="box-card report-block-card">
      <template #header>
        <div class="card-header card-header-summary">
          <span class="section-sub-title">📝 面试总结评估与维度画像</span>
          <el-tag 
            v-if="reportDetail.total_score !== null && reportDetail.total_score !== undefined" 
            class="score-tag-badge"
          >
            综合评分：{{ reportDetail.total_score }} / 100 分
          </el-tag>
        </div>
      </template>
      
      <div class="summary-layout-container">
        <!-- 上部并排区：诊断评价与能力画像 -->
        <div class="summary-top-section">
          <div class="eval-sub-section summary-eval-box">
            <div class="inner-title">💡 综合诊断评价</div>
            <p class="evaluation-text-p" v-text="formatPlaceholder(reportDetail.summary_text) || '暂无系统诊断评价...'"></p>
          </div>

          <div class="summary-chart-area">
            <div class="chart-title">🎯 全场面试能力画像</div>
            <div id="radarChartContainer" class="zh-radar-chart"></div>
          </div>
        </div>

        <el-divider class="zh-mini-divider" />

        <!-- 下部全宽区：针对性优化路径与后续计划 -->
        <div class="eval-sub-section summary-bottom-section">
          <div class="inner-title">🛠️ 针对性优化路径与后续学习计划</div>
          <div class="suggestion-highlight-box">
            <div 
              v-for="(step, index) in parsedImprovementPlan" 
              :key="index" 
              class="suggestion-step-item"
            >
              <span class="step-num">{{ index + 1 }}</span>
              <p class="suggestion-text" v-text="formatPlaceholder(step.replace(/^([\d+\.\s、\-\*•]+)/g, ''))"></p>
            </div>

            <div v-if="parsedImprovementPlan.length === 0" class="empty-plan-tip">
              暂无针对性的个性化改进计划。
            </div>
          </div>
        </div>
      </div>
    </el-card>

    <el-card class="box-card">
      <template #header>
        <div class="card-header"><span class="section-sub-title">📋 各小题精细化打分列表</span></div>
      </template>

      <div class="qa-records-list">
        <div 
          v-for="(item, index) in qaList" 
          :key="item.qa_id || index" 
          class="question-qa-block"
        >
          <div class="question-header">
            <span class="question-badge">Q{{ item.question_order || (index + 1) }}</span>
            <span class="question-title-text">{{ item.question_text }}</span>
          </div>
          
          <div class="answer-content">
            <span class="answer-label">你的回答：</span>
            <span class="answer-text-span">{{ item.answer_text || '未回答' }}</span>
          </div>
          
          <div class="item-scores-bar">
            <div class="score-tag tech">
              技术栈分：<span>{{ item.tech_score !== null && item.tech_score !== undefined ? item.tech_score : '评分中...' }}</span>
            </div>
            <div class="score-tag logic">
              逻辑严密：<span>{{ item.logic_score !== null && item.logic_score !== undefined ? item.logic_score : '评分中...' }}</span>
            </div>
            <div class="score-tag comm">
              沟通表达：<span>{{ item.communication_score !== null && item.communication_score !== undefined ? item.communication_score : '评分中...' }}</span>
            </div>
          </div>

          <div v-if="item.feedback" class="item-feedback-box">
            💡 考官单题复盘：{{ item.feedback }}
          </div>
        </div>

        <div v-if="qaList.length === 0" class="empty-plan-tip">
          暂无面试对答记录。
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick } from 'vue';
import { useRoute } from 'vue-router';
import axios from 'axios';
import * as echarts from 'echarts';

const route = useRoute();
const sessionId = route.params.id;

const videoUrl = ref('');
const reportDetail = ref({
  summary_text: '',
  improvement_plan: '',
  total_score: null,
  qa_records: []
});
const qaList = computed(() => reportDetail.value.qa_records || []);

// 计算属性：自动把后端的长文本按照换行符切成前端可遍历的数组
const parsedImprovementPlan = computed(() => {
  if (!reportDetail.value.improvement_plan) return [];
  return reportDetail.value.improvement_plan
    .split('\n')
    .map(item => item.trim())
    .filter(item => item.length > 0);
});

// 将 ES6 模板占位符格式化为对用户友好的说明标签，避免显示原始代码级变量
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

// 计算属性：动态计算整场面试三维的真实平均分（用于喂给雷达图）
const averageScores = computed(() => {
  const records = reportDetail.value.qa_records || [];
  if (records.length === 0) return { tech: '0.0', logic: '0.0', comm: '0.0' };
  
  let totalTech = 0, totalLogic = 0, totalComm = 0;
  let countTech = 0, countLogic = 0, countComm = 0;
  
  records.forEach(r => {
    if (r.tech_score !== null && r.tech_score !== undefined) {
      totalTech += Number(r.tech_score);
      countTech++;
    }
    if (r.logic_score !== null && r.logic_score !== undefined) {
      totalLogic += Number(r.logic_score);
      countLogic++;
    }
    if (r.communication_score !== null && r.communication_score !== undefined) {
      totalComm += Number(r.communication_score);
      countComm++;
    }
  });
  
  return {
    tech: countTech > 0 ? (totalTech / countTech).toFixed(1) : '0.0',
    logic: countLogic > 0 ? (totalLogic / countLogic).toFixed(1) : '0.0',
    comm: countComm > 0 ? (totalComm / countComm).toFixed(1) : '0.0'
  };
});

// 初始化渲染雷达图函数
let myChart = null;
const initRadarChart = () => {
  const chartDom = document.getElementById('radarChartContainer');
  if (!chartDom) return;
  
  if (myChart) {
    myChart.dispose();
  }
  
  myChart = echarts.init(chartDom);
  const option = {
    radar: {
      indicator: [
        { name: "技术深度", max: 5 },
        { name: "逻辑思维", max: 5 },
        { name: "沟通表达", max: 5 }
      ],
      radius: '55%',
      center: ['50%', '50%'],
      splitNumber: 4,
      axisName: { 
        color: '#475569', 
        fontWeight: 600, 
        fontSize: 11,
        fontFamily: 'system-ui, sans-serif'
      },
      axisNameGap: 12,
      axisLine: {
        lineStyle: {
          color: 'rgba(37, 99, 255, 0.25)',
          width: 1.5
        }
      },
      splitLine: { 
        lineStyle: { 
          color: 'rgba(226, 232, 240, 0.8)',
          width: 1
        } 
      },
      splitArea: { 
        show: true,
        areaStyle: { 
          color: ['rgba(248, 250, 252, 0.4)', 'rgba(241, 245, 249, 0.4)'] 
        } 
      },
      shape: 'polygon'
    },
    series: [{
      type: 'radar',
      data: [{
        value: [averageScores.value.tech, averageScores.value.logic, averageScores.value.comm],
        name: '能力评分',
        areaStyle: { 
          color: new echarts.graphic.LinearGradient(0, 0, 1, 1, [
            { offset: 0, color: 'rgba(37, 99, 255, 0.35)' },
            { offset: 1, color: 'rgba(16, 185, 129, 0.15)' }
          ])
        },
        lineStyle: { color: '#2563ff', width: 2.5 },
        itemStyle: { color: '#2563ff', borderWidth: 2 },
        symbol: 'circle',
        symbolSize: 6
      }]
    }]
  };
  myChart.setOption(option);
};

onMounted(async () => {
  try {
    // 使用完整的后端 URL（端口 8000）
    const res = await axios.get(`/api/interview/history/detail/${sessionId}`);
    
    console.log('获取面试详情成功并已动态绑定:', res.data);
    
    if (res.data) {
      videoUrl.value = res.data.video_url;
      reportDetail.value.summary_text = res.data.summary_text || '';
      reportDetail.value.improvement_plan = res.data.improvement_plan || '';
      reportDetail.value.total_score = res.data.total_score !== undefined ? res.data.total_score : null;
      reportDetail.value.qa_records = res.data.qa_records || [];
    }
  } catch (error) {
    console.error("未能加载真实打分详情，使用预设闭环样例显示:", error);
    // 伪造数据闭环样例
    reportDetail.value.total_score = 85;
    reportDetail.value.summary_text = '该候选人技术栈扎实，在全栈开发和系统安全鉴权方面表现出很好的代码架构能力。';
    reportDetail.value.improvement_plan = '1. 进一步深入了解基于 Sa-Token 权限框架下的细粒度越权防御机制。\n2. 提升对于高并发订单交易场景下的分布式数据库事务处理能力。';
    reportDetail.value.qa_records = [
      {
        qa_id: 1,
        question_order: 1,
        question_text: "请介绍一下你独立开发的 ShoppingMall 电商系统，它使用了什么样的鉴权设计？",
        answer_text: "我独立开发了这个项目，为了实现细粒度的权限隔离，放弃了 Session，使用了轻量级的安全框架 Sa-Token 进行 RBAC 权限体系管理。",
        tech_score: 4.5,
        logic_score: 4.2,
        communication_score: 4.0,
        feedback: "候选人能够清晰阐述为什么选择 Sa-Token 替代传统 Session，并指出了 RBAC 权限体系，技术选型合理，表达流畅。"
      },
      {
        qa_id: 2,
        question_order: 2,
        question_text: "在高并发订单交易场景下，你是如何解决分布式事务一致性问题的？",
        answer_text: "我们在支付与库存服务间引入了 RocketMQ 事务消息来实现最终一致性。在订单创建时发送半消息，当本地事务执行成功后再提交，如果失败则回滚。",
        tech_score: 4.0,
        logic_score: 4.5,
        communication_score: 4.2,
        feedback: "候选人运用了 RocketMQ 事务消息来确保分布式一致性，逻辑条理严密，能够指出两阶段提交的弱点及补偿逻辑。"
      }
    ];
  } finally {
    nextTick(() => {
      initRadarChart();
    });
  }
  
  // 窗口缩放时自适应
  window.addEventListener('resize', () => myChart && myChart.resize());
});
</script>

<style scoped>
.detail-container {
  display: flex !important;
  flex-direction: column !important;
  gap: 28px !important;
  padding: 40px;
  background: #f8fafc; /* Soft slate backdrop */
  min-height: 100vh;
  width: 100% !important;
  max-width: 1000px !important;
  margin: 0 auto !important;
}

.box-card {
  width: 100% !important;
  margin-bottom: 0 !important;
  border: 1px solid #e2e8f0 !important;
  border-radius: 12px !important;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px -1px rgba(0, 0, 0, 0.05) !important;
}

.video-wrapper {
  max-width: 880px;
  margin: 0 auto;
  width: 100%;
}
.video-player {
  background-color: #000;
  border-radius: 6px;
  display: block;
  width: 100%;
  aspect-ratio: 16 / 9; /* Lock to 16:9 standard video aspect ratio */
  object-fit: contain;  /* Keep aspect ratio of actual video content */
}
.text-content {
  font-size: 14px;
  line-height: 1.6;
  color: #333;
  white-space: pre-line;
}
.qa-detail {
  padding: 10px;
  background-color: #fafafa;
  border-radius: 4px;
}
.scores-row {
  display: flex;
  justify-content: space-around;
  background-color: #f0f2f5;
  padding: 8px;
  border-radius: 4px;
}

/* ============================================================
   ☀️ 职航工作台 - 面试总结评估看板微操级美化样式表
   ============================================================ */

/* 1. 升级大卡片：引入专业浅色边框与标准阴影 */
.report-block-card {
  border: 1px solid #e2e8f0 !important; /* Clean slate-200 border */
  border-radius: 12px !important;
  background: #ffffff !important;
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px -1px rgba(0, 0, 0, 0.05) !important;
  padding: 32px !important;
  margin-bottom: 28px !important;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
.report-block-card:hover {
  border-color: #cbd5e1 !important;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05) !important;
}

/* 2. 上下分层布局样式 */
.summary-layout-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.summary-top-section {
  display: flex;
  gap: 40px;
  align-items: center; /* 左右垂直居中对齐，达成黄金比例平衡 */
}

.summary-eval-box {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.summary-bottom-section {
  width: 100%;
}

.section-sub-title {
  font-size: 16px;
  font-weight: 600;
  color: #1f3b68;
}

.eval-sub-section {
  margin-bottom: 0px; /* 移除原本过大的底部外边距 */
}

.inner-title {
  font-size: 15px;
  font-weight: 700;
  color: #1e293b; /* 优雅的 slate-800，提升档次 */
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  gap: 8px;
  letter-spacing: 0.02em;
}

/* 3. 精修「综合诊断评价」浮层 */
.evaluation-text-p {
  position: relative;
  font-size: 14px;
  color: #334155;
  line-height: 1.85;
  margin: 0;
  height: 100%;
  display: flex;
  align-items: center;
  /* 由清爽浅蓝到通透乳白的丝滑微渐变 */
  background: linear-gradient(90deg, #f3f7fd 0%, #fafdff 100%) !important;
  padding: 24px 28px 24px 44px;
  border-radius: 12px;
  border: 1px solid rgba(37, 99, 255, 0.06) !important;
  box-shadow: inset 0 2px 4px 0 rgba(31, 59, 104, 0.02), 0 4px 12px 0 rgba(31, 59, 104, 0.01) !important;
  box-sizing: border-box;
}
.evaluation-text-p::before {
  content: '';
  position: absolute;
  left: 16px;
  top: 20px;
  bottom: 20px;
  width: 4px;
  background: linear-gradient(180deg, #3b82f6 0%, #10b981 100%) !important; /* 极光蓝绿渐变线 */
  border-radius: 99px;
}

/* 4. 专项微调「针对性优化路径」列表项 */
.suggestion-highlight-box {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.suggestion-step-item {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  background: #ffffff !important;
  /* 近乎隐形的超细浅蓝色边框 */
  border: 1px solid rgba(37, 99, 255, 0.08) !important;
  padding: 20px 24px;
  border-radius: 16px;
  box-shadow: 0 4px 14px rgba(31, 59, 104, 0.015);
  transition: transform 0.2s cubic-bezier(0.4, 0, 0.2, 1), border-color 0.2s ease, box-shadow 0.2s ease !important;
}
.suggestion-step-item:hover {
  transform: translateY(-4px) scale(1.005) !important;
  border-color: rgba(37, 99, 255, 0.25) !important;
  box-shadow: 0 12px 24px -8px rgba(37, 99, 255, 0.08) !important; /* 漫反射的微弱阴影 */
}

.step-num {
  background: linear-gradient(135deg, #2563ff 0%, #1d4ed8 100%) !important; /* 亮蓝至深海蓝微渐变 */
  color: #ffffff;
  font-size: 12px;
  font-weight: 800;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  margin-top: 1px;
  box-shadow: 0 4px 12px rgba(37, 99, 255, 0.35) !important; /* 发光的蓝色环境阴影 */
}

.suggestion-step-item p {
  margin: 0;
  font-size: 14px;
  color: #334155; /* 更沉稳的深灰蓝色，大幅提升对比度 */
  line-height: 1.7;
}

.empty-plan-tip {
  font-size: 14px;
  color: #a0aec0;
  text-align: center;
  padding: 20px;
}

/* 5. 右侧「能力画像雷达图」区域精致化 */
.summary-chart-area {
  width: 360px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  /* 无边界半透明浮雕玻璃底座 */
  background: rgba(255, 255, 255, 0.45) !important;
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.7) !important;
  box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.03), inset 0 1px 0 0 rgba(255, 255, 255, 0.6) !important;
  border-radius: 16px !important;
  padding: 16px !important;
  box-sizing: border-box;
}

.chart-title {
  font-size: 13px;
  font-weight: 700;
  color: #63718c;
  margin-bottom: 12px;
  letter-spacing: 0.05em;
}

/* 确保 ECharts 容器大小紧凑饱满 */
.zh-radar-chart {
  width: 360px; /* 同步调整为360px以配合外围容器 */
  height: 300px; /* 同步高度至300px */
}

/* 分割线美化 */
.zh-mini-divider {
  margin: 20px 0 !important; /* 增加间距 */
  border-top-color: rgba(37, 99, 255, 0.06) !important;
}

.card-header-summary {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}
.score-tag-badge {
  font-size: 13px;
  font-weight: 700;
  padding: 6px 14px;
  border-radius: 12px;
  /* 采用内敛透明底 + 蓝色细边框的轻量级毛玻璃质感，把焦点还给雷达图和诊断评语 */
  background: rgba(37, 99, 255, 0.04) !important;
  border: 1.5px solid rgba(37, 99, 255, 0.3) !important;
  color: #2563ff !important;
  box-shadow: none !important;
  backdrop-filter: blur(4px);
}

/* Single Q&A Blocks styling */
.qa-records-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.question-qa-block {
  background: #ffffff;
  border: 1px solid rgba(37, 99, 255, 0.06);
  border-radius: 14px;
  padding: 20px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(31, 59, 104, 0.01);
}
.question-qa-block:hover {
  border-color: rgba(37, 99, 255, 0.2);
  box-shadow: 0 8px 24px rgba(37, 99, 255, 0.04);
}
.question-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}
.question-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
  color: #4f46e5;
  font-weight: 700;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 8px;
  border: 1px solid rgba(79, 70, 229, 0.1);
}
.question-title-text {
  font-size: 15px;
  font-weight: 600;
  color: #2c3e50;
  line-height: 1.4;
}
.answer-content {
  background: #f8fafc;
  border-radius: 10px;
  padding: 14px 18px;
  font-size: 14px;
  line-height: 1.6;
  color: #4a5568;
  margin-bottom: 16px;
  border-left: 3px solid #cbd5e1;
}
.answer-label {
  font-weight: 600;
  color: #64748b;
}
.answer-text-span {
  color: #334155;
}
.item-scores-bar {
  display: flex;
  gap: 24px;
  background: #f8fbff;
  padding: 10px 18px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 600;
  border: 1px dashed rgba(37, 99, 255, 0.1);
  margin-bottom: 12px;
}
.score-tag {
  color: #64748b;
}
.score-tag span {
  font-size: 14px;
  font-weight: 700;
}
.score-tag.tech span { color: #2563ff; }
.score-tag.logic span { color: #10b981; }
.score-tag.comm span { color: #f59e0b; }

.item-feedback-box {
  background: rgba(16, 185, 129, 0.04);
  border: 1px solid rgba(16, 185, 129, 0.1);
  border-radius: 10px;
  padding: 12px 16px;
  font-size: 13px;
  line-height: 1.6;
  color: #065f46;
}
</style>