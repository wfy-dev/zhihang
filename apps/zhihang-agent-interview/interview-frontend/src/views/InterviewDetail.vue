<template>
  <div class="detail-container">
    <h2>面试详情报告</h2>
    <div v-if="detailData">
      <p><strong>面试编号：</strong>{{ detailData.session_id }}</p>
      <p><strong>综合评分：</strong>{{ detailData.total_score }}</p>
      <p><strong>技术栈分：</strong>{{ detailData.tech_score }}</p>
      <p><strong>逻辑思维分：</strong>{{ detailData.logic_score }}</p>
      <p><strong>沟通表达分：</strong>{{ detailData.comm_score }}</p>
      <div class="summary-box">
        <h3>面试总结</h3>
        <p>{{ detailData.summary_text }}</p>
      </div>
      <div class="video-box" v-if="detailData.video_url">
        <h3>面试录像</h3>
        <video :src="detailData.video_url" controls width="100%"></video>
      </div>
    </div>
    <div v-else>
      <p>正在加载...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import axios from 'axios';

const route = useRoute();
const sessionId = route.params.id;
const detailData = ref(null);

onMounted(async () => {
  try {
    const { data } = await axios.get(`/api/interview/history/detail/${sessionId}`);
    detailData.value = data;
  } catch (error) {
    console.error("加载详情失败", error);
  }
});
</script>

<style scoped>
.detail-container {
  padding: 20px;
}
.summary-box, .video-box {
  margin-top: 20px;
  background: #f5f5f5;
  padding: 15px;
  border-radius: 8px;
}
</style>
