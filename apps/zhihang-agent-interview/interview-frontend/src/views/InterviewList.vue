<template>
  <div class="list-container">
    <h2>面试记录列表</h2>
    <el-table :data="tableData" style="width: 100%">
      <el-table-column prop="session_id" label="面试编号" width="100" />
      <el-table-column prop="start_time" label="开始时间" width="200" />
      <el-table-column prop="total_score" label="综合评分" width="120" />
      <el-table-column prop="status" label="状态" width="120" />
      <el-table-column label="操作">
        <template #default="scope">
          <el-button type="primary" size="small" @click="$router.push(`/interview/detail/${scope.row.session_id}`)">查看详情</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import axios from 'axios';
import { useInterviewStore } from '../store/interviewStore';

const store = useInterviewStore();
const tableData = ref([]);

onMounted(async () => {
  try {
    // 🌟 优先从 localStorage 获取真实的 user_id（SSO登录后保存的）
    let userId = localStorage.getItem('user_id');
    
    // 如果 localStorage 中没有，尝试从 store 获取
    if (!userId) {
      userId = store.userId;
    }
    
    // 如果还是没有，使用默认值并提示错误
    if (!userId) {
      console.error('❌ 未找到用户ID，请先登录！');
      tableData.value = [];
      return;
    }
    
    console.log(`📊 正在加载用户 ${userId} 的面试记录...`);
    const { data } = await axios.get(`/api/interview/history?user_id=${userId}`);
    tableData.value = data;
    console.log(`✅ 成功加载 ${data.length} 条面试记录`);
  } catch (error) {
    console.error("加载记录失败", error);
  }
});
</script>

<style scoped>
.list-container {
  padding: 20px;
}
</style>
