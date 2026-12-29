<template>
  <div class="screen-security-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>内容安全/敏感词实时监控</span>
        </div>
      </template>
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="今日拦截内容" :value="128" />
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="敏感词触发次数" :value="256" />
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="待审核内容" :value="45" />
          </el-card>
        </el-col>
        <el-col :span="6">
          <el-card shadow="hover">
            <el-statistic title="安全指数" :value="98.5" suffix="%" />
          </el-card>
        </el-col>
      </el-row>
      <el-table :data="tableData" style="width: 100%">
        <el-table-column prop="log_id" label="日志ID" width="100" />
        <el-table-column prop="content" label="触发内容" min-width="200" show-overflow-tooltip />
        <el-table-column prop="target_type" label="内容类型" width="120" />
        <el-table-column prop="keyword" label="命中敏感词" width="120">
          <template #default="{ row }">
            <el-tag type="danger">{{ row.keyword }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="trigger_time" label="触发时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button size="small" @click="handleView(row)">审核</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const tableData = ref([
  {
    log_id: 1,
    content: '这是一条包含敏感词的招聘信息...',
    target_type: 'job',
    keyword: '敏感词',
    trigger_time: '2026-05-20 10:00:00'
  },
  {
    log_id: 2,
    content: '用户评论包含不当内容...',
    target_type: 'comment',
    keyword: '不当词',
    trigger_time: '2026-05-20 11:30:00'
  }
])

const handleView = (row) => {
  console.log('审核内容:', row)
}
</script>

<style scoped>
.screen-security-container {
  padding: 20px;
}

.card-header {
  font-weight: 500;
}
</style>
