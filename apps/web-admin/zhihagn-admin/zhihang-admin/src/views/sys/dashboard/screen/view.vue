<template>
  <div class="screen-view-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>数字化 BI 运营大屏</span>
        </div>
      </template>
      <el-row :gutter="20">
        <el-col :span="8">
          <el-card shadow="hover">
            <el-statistic title="今日活跃用户" :value="12456" />
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover">
            <el-statistic title="今日面试场次" :value="856" />
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover">
            <el-statistic title="今日岗位发布" :value="234" />
          </el-card>
        </el-col>
      </el-row>
      <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :span="24">
          <el-card>
            <div ref="chartRef" style="height: 400px;"></div>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const chartRef = ref(null)

onMounted(() => {
  // 这里可以初始化图表
  console.log('初始化BI大屏')
})
</script>

<style scoped>
.screen-view-container {
  padding: 20px;
}

.card-header {
  font-weight: 500;
}
</style>
