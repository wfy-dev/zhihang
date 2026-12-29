<template>
  <div class="app-container">
    <el-card>
      <el-table :data="alerts" style="width: 100%" v-loading="loading">
        <el-table-column prop="alertId" label="ID" width="80"></el-table-column>
        <el-table-column prop="level" label="Level" width="100"></el-table-column>
        <el-table-column prop="source" label="Source" width="180"></el-table-column>
        <el-table-column prop="message" label="Message"></el-table-column>
        <el-table-column prop="status" label="Status" width="100"></el-table-column>
        <el-table-column prop="createdAt" label="Created At" width="180"></el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/utils/request'

const alerts = ref([])
const loading = ref(true)

const fetchAlerts = async () => {
  try {
    loading.value = true
    const res = await request.get('/api/admin/seeker/alerts')
    alerts.value = res.data
  } catch (error) {
    console.error('Failed to fetch alerts:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchAlerts()
})
</script>

<style scoped>
.app-container {
  padding: 20px;
}
</style>
