<template>
  <el-drawer
    title="求职者画像"
    v-model="drawerVisible"
    direction="rtl"
    size="50%"
    @opened="handleDrawerOpened"
    @closed="handleDrawerClosed"
  >
    <div class="drawer-container" v-loading="loading">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="能力雷达" name="radar">
          <div ref="radarChart" style="width: 100%; height: 400px;"></div>
        </el-tab-pane>
        <el-tab-pane label="简历解析" name="resume">
          <div class="resume-section">
            <h4>核心技能栈</h4>
            <el-tag v-for="skill in resume.skills" :key="skill" style="margin-right: 10px; margin-bottom: 10px;">{{ skill }}</el-tag>
          </div>
          <div class="resume-section">
            <h4>项目经历</h4>
            <el-timeline>
              <el-timeline-item
                v-for="(project, index) in resume.projects"
                :key="index"
                :timestamp="project.timeRange">
                <el-card>
                  <h4>{{ project.name }} - {{ project.role }}</h4>
                  <p v-if="project.technologies"><strong>核心技术:</strong> {{ project.technologies.join(', ') }}</p>
                  <p><strong>职责描述:</strong> {{ project.description }}</p>
                </el-card>
              </el-timeline-item>
            </el-timeline>
          </div>
        </el-tab-pane>
        <el-tab-pane label="行为流水" name="activity">
          <el-timeline>
            <el-timeline-item
              v-for="(activity, index) in activityStream"
              :key="index"
              :timestamp="activity.actionTime">
              {{ activity.actionText }}
            </el-timeline-item>
          </el-timeline>
        </el-tab-pane>
      </el-tabs>
    </div>
  </el-drawer>
</template>

<script setup>
import { ref, watch, nextTick, computed } from 'vue';
import * as echarts from 'echarts';
import { getSeekerDetail, getSeekerTimeline } from '@/api/seeker';

const props = defineProps({
  visible: Boolean,
  userId: Number
});

const emit = defineEmits(['update:visible']);

const drawerVisible = computed({
  get: () => props.visible,
  set: (val) => emit('update:visible', val)
});

const loading = ref(false);
const activeTab = ref('radar');
const radarChart = ref();
let myChart = null;

const resume = ref({ skills: [], projects: [] });
const activityStream = ref([]);
const radarData = ref([]);

const fetchSeekerDetails = async () => {
  if (!props.userId) return;
  loading.value = true;
  try {
    const detail = await getSeekerDetail(props.userId);
    resume.value = detail.resumeParsedJson || { skills: [], projects: [] };
    radarData.value = detail.abilityRadarJson || [];

    if (activeTab.value === 'radar') {
      nextTick(initRadarChart);
    }
  } catch (error) {
    console.error("Failed to fetch seeker details:", error);
  } finally {
    loading.value = false;
  }
};

const fetchSeekerTimeline = async () => {
  if (!props.userId) return;
  loading.value = true;
  try {
    activityStream.value = await getSeekerTimeline(props.userId);
  } catch (error) {
    console.error("Failed to fetch seeker timeline:", error);
  } finally {
    loading.value = false;
  }
};


const initRadarChart = () => {
  if (!radarChart.value || !radarData.value) return;
  if (!myChart) {
    myChart = echarts.init(radarChart.value);
  }
  const option = {
    radar: {
      indicator: [
        { name: '技能分', max: 100 },
        { name: '沟通分', max: 100 },
        { name: '项目分', max: 100 },
        { name: '学习力', max: 100 },
        { name: '抗压度', max: 100 }
      ]
    },
    series: [{
      type: 'radar',
      data: [{ value: radarData.value, name: '能力五维图' }]
    }]
  };
  myChart.setOption(option);
};

const handleDrawerOpened = () => {
  fetchSeekerDetails();
  if (activeTab.value === 'activity') {
    fetchSeekerTimeline();
  }
};

const handleDrawerClosed = () => {
  if (myChart) {
    myChart.dispose();
    myChart = null;
  }
  resume.value = { skills: [], projects: [] };
  activityStream.value = [];
  radarData.value = [];
};

watch(activeTab, (newTab) => {
  if (props.visible) {
    if (newTab === 'radar' && !myChart) {
      nextTick(initRadarChart);
    } else if (newTab === 'activity') {
      fetchSeekerTimeline();
    }
  }
});

</script>

<style scoped>
.drawer-container {
  padding: 20px;
  height: 100%;
}
.resume-section {
  margin-bottom: 20px;
}
</style>
