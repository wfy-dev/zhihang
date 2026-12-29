<template>
  <div class="app-container">
    <el-card class="filter-container" shadow="never">
      <div>
        <i class="el-icon-search"></i>
        <span>筛选搜索</span>
        <el-button
          style="float: right"
          @click="handleSearchList()"
          type="primary"
          size="small">
          查询结果
        </el-button>
        <el-button
          style="float: right;margin-right: 15px"
          @click="handleResetSearch()"
          size="small">
          重置
        </el-button>
      </div>
      <div style="margin-top: 15px">
        <el-form :inline="true" :model="listQuery" size="small" label-width="140px">
          <el-form-item label="学校：">
            <el-input style="width: 203px" v-model="listQuery.school" placeholder="学校名称/模糊搜索"></el-input>
          </el-form-item>
          <el-form-item label="学历：">
            <el-select v-model="listQuery.education" placeholder="不限" clearable>
              <el-option
                v-for="item in educationOptions"
                :key="item.value"
                :label="item.label"
                :value="item.value">
              </el-option>
            </el-select>
          </el-form-item>
          <el-form-item label="注册时间：">
            <el-date-picker
              class="input-width"
              v-model="listQuery.registerDate"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              placeholder="请选择时间范围">
            </el-date-picker>
          </el-form-item>
          <el-form-item label="活跃度：">
            <el-select v-model="listQuery.activityLevel" placeholder="不限" clearable>
              <el-option
                v-for="item in activityLevelOptions"
                :key="item.value"
                :label="item.label"
                :value="item.value">
              </el-option>
            </el-select>
          </el-form-item>
        </el-form>
      </div>
    </el-card>
    <el-card class="operate-container" shadow="never">
      <i class="el-icon-tickets"></i>
      <span>数据列表</span>
    </el-card>
    <div class="table-container">
      <el-table ref="seekerTable"
                :data="list"
                style="width: 100%"
                v-loading="listLoading"
                border>
        <el-table-column label="用户ID" width="100" align="center">
          <template #default="scope">{{ scope.row.userId }}</template>
        </el-table-column>
        <el-table-column label="用户名" align="center">
          <template #default="scope">{{ scope.row.username }}</template>
        </el-table-column>
        <el-table-column label="手机号" align="center">
          <template #default="scope">{{ scope.row.phone }}</template>
        </el-table-column>
        <el-table-column label="学校" align="center">
          <template #default="scope">{{ scope.row.school }}</template>
        </el-table-column>
        <el-table-column label="学历" align="center">
          <template #default="scope">{{ scope.row.education }}</template>
        </el-table-column>
        <el-table-column label="期望职位" align="center">
          <template #default="scope">{{ scope.row.desiredJobTitle }}</template>
        </el-table-column>
        <el-table-column label="当前状态" align="center">
          <template #default="scope">{{ scope.row.currentStatus }}</template>
        </el-table-column>
        <el-table-column label="注册时间" align="center">
          <template #default="scope">{{ scope.row.createdAt }}</template>
        </el-table-column>
        <el-table-column label="账号状态" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'frozen' ? 'danger' : 'success'">
              {{ scope.row.status === 'frozen' ? '已冻结' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" align="center">
          <template #default="scope">
            <el-button
              size="small"
              @click="handleViewProfile(scope.row.userId)">查看画像
            </el-button>
            <el-button
              size="small"
              :type="scope.row.status === 'frozen' ? 'success' : 'warning'"
              v-auth="'sys:seeker:status'"
              @click="toggleAccountStatus(scope.row)">
              {{ scope.row.status === 'frozen' ? '解封' : '冻结' }}
            </el-button>
            <el-button
              size="small"
              type="danger"
              v-auth="'sys:seeker:delete'"
              @click="handleDelete(scope.row)">注销
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    <div class="pagination-container">
      <el-pagination
        background
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        layout="total, sizes,prev, pager, next,jumper"
        :page-size="listQuery.pageSize"
        :page-sizes="[5,10,15]"
        v-model:current-page="listQuery.pageNum"
        :total="total">
      </el-pagination>
    </div>

    <seeker-profile-drawer v-model:visible="drawerVisible" :user-id="selectedUserId"></seeker-profile-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import SeekerProfileDrawer from './components/SeekerProfileDrawer.vue';
import { ElMessageBox, ElMessage } from 'element-plus';
import { getSeekerPage, changeAccountStatus } from '@/api/seeker';

const listQuery = reactive({
  school: '',
  education: '',
  registerDate: '',
  activityLevel: '',
  pageNum: 1,
  pageSize: 10
});

const educationOptions = ref([
  { value: 'dazhuan', label: '大专' },
  { value: 'benke', label: '本科' },
  { value: 'shuoshi', label: '硕士' },
  { value: 'boshi', label: '博士' }
]);

const activityLevelOptions = ref([
  { value: 'high', label: '高活跃' },
  { value: 'normal', label: '常规' },
  { value: 'low', label: '僵尸/冷用户' }
]);

const list = ref([]);
const total = ref(0);
const listLoading = ref(false);
const drawerVisible = ref(false);
const selectedUserId = ref(null);

const fetchSeekerData = async () => {
  listLoading.value = true;
  try {
    const response = await getSeekerPage(listQuery);
    list.value = response.records;
    total.value = response.total;
  } catch (error) {
    console.error("Failed to fetch seeker list:", error);
  } finally {
    listLoading.value = false;
  }
}

onMounted(() => {
  fetchSeekerData();
})

const handleSearchList = () => {
  listQuery.pageNum = 1;
  fetchSeekerData();
};

const handleResetSearch = () => {
  listQuery.school = '';
  listQuery.education = '';
  listQuery.registerDate = '';
  listQuery.activityLevel = '';
  listQuery.pageNum = 1;
  fetchSeekerData();
};

const handleViewProfile = (userId) => {
  selectedUserId.value = userId;
  drawerVisible.value = true;
};

const toggleAccountStatus = (row) => {
  const action = row.status === 'frozen' ? 'unfreeze' : 'freeze';
  const confirmText = action === 'unfreeze' ? '确定要解封该账号吗？' : '确定要冻结该账号吗？';

  ElMessageBox.confirm(confirmText, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await changeAccountStatus({ userId: row.userId, action });
      ElMessage.success('操作成功');
      fetchSeekerData(); // Refresh list
    } catch (error) {
      ElMessage.error('操作失败');
    }
  }).catch(() => {});
};

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要注销该账号吗？此操作不可逆！', '高危操作警告', {
    confirmButtonText: '确定注销',
    cancelButtonText: '取消',
    type: 'error'
  }).then(async () => {
    try {
      await changeAccountStatus({ userId: row.userId, action: 'delete' });
      ElMessage.success('注销成功');
      fetchSeekerData(); // Refresh list
    } catch (error) {
      ElMessage.error('注销失败');
    }
  }).catch(() => {});
};

const handleSizeChange = (val) => {
  listQuery.pageSize = val;
  fetchSeekerData();
};

const handleCurrentChange = (val) => {
  listQuery.pageNum = val;
  fetchSeekerData();
};
</script>

<style scoped>
.filter-container {
  margin-bottom: 20px;
}
.operate-container {
  margin-bottom: 20px;
}
.table-container {
  margin-bottom: 20px;
}
</style>
