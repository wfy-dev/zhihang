<template>
  <div class="external-data-import">
    <el-card shadow="hover" class="zh-card">
      <template #header>
        <div class="card-header">
          <span>外部就业台账数据导入</span>
          <el-tag type="info">支持CSV格式文件</el-tag>
        </div>
      </template>

      <!-- Record1 导入 -->
      <el-card shadow="never" class="import-section">
        <template #header>
          <div class="section-header">
            <el-icon><Document /></el-icon>
            <span>就业人员基础台账（Record1）</span>
            <el-tag size="small">宏观劳动力状态调查</el-tag>
          </div>
        </template>
        
        <el-alert
          title="说明"
          type="info"
          :closable="false"
          show-icon
          style="margin-bottom: 20px;"
        >
          <p>用于导入全区/全网劳动力人口排查分类数据，侧重摸清人员的"劳动力属性"和"当前就业/未就业状态"。</p>
          <p><strong>CSV字段顺序：</strong>ID、姓名、身份证号、手机号、是否劳动力、是否已就业、退出原因、未就业原因、单位名称、就业地点、就业方式、灵活就业途径、学历代码、培训意愿</p>
        </el-alert>

        <el-upload
          ref="uploadRef1"
          :auto-upload="false"
          :on-change="handleFileChange1"
          :limit="1"
          accept=".csv,.xlsx,.xls"
          drag
        >
          <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
          <div class="el-upload__text">
            拖拽文件到此处或 <em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              仅支持 CSV/Excel 文件，文件大小不超过 50MB
            </div>
          </template>
        </el-upload>

        <div v-if="importResult1" class="import-result">
          <el-divider />
          <h4>导入结果</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="成功行数">
              <el-tag type="success">{{ importResult1.successCount || 0 }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="失败行数">
              <el-tag type="danger">{{ importResult1.failCount || 0 }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div style="margin-top: 20px;">
          <el-button 
            type="primary" 
            @click="handleImport1" 
            :loading="importing1"
            :disabled="!selectedFile1"
          >
            <el-icon><Upload /></el-icon>
            开始导入
          </el-button>
          <el-button @click="resetUpload1">重置</el-button>
        </div>
      </el-card>

      <!-- Record2 导入 -->
      <el-card shadow="never" class="import-section" style="margin-top: 20px;">
        <template #header>
          <div class="section-header">
            <el-icon><DocumentCopy /></el-icon>
            <span>就业人员详细服务台账（Record2）</span>
            <el-tag size="small">微观就业跟踪与精细化服务</el-tag>
          </div>
        </template>
        
        <el-alert
          title="说明"
          type="info"
          :closable="false"
          show-icon
          style="margin-bottom: 20px;"
        >
          <p>用于导入就业跟踪与精细化服务数据，记录更详细的"教育背景"、"帮扶状态"以及"求职意向"。</p>
          <p><strong>CSV字段顺序：</strong>姓名、身份证号、手机号、学历、毕业院校、所学专业、毕业时间、是否困难人员、是否登记失业、是否高校毕业生、是否参保、特长技能、安置机构、已获得服务、期望就业方式、期望行业、期望岗位、期望薪资</p>
        </el-alert>

        <el-upload
          ref="uploadRef2"
          :auto-upload="false"
          :on-change="handleFileChange2"
          :limit="1"
          accept=".csv,.xlsx,.xls"
          drag
        >
          <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
          <div class="el-upload__text">
            拖拽文件到此处或 <em>点击上传</em>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              仅支持 CSV/Excel 文件，文件大小不超过 50MB
            </div>
          </template>
        </el-upload>

        <div v-if="importResult2" class="import-result">
          <el-divider />
          <h4>导入结果</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="成功行数">
              <el-tag type="success">{{ importResult2.successCount || 0 }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="失败行数">
              <el-tag type="danger">{{ importResult2.failCount || 0 }}</el-tag>
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div style="margin-top: 20px;">
          <el-button 
            type="primary" 
            @click="handleImport2" 
            :loading="importing2"
            :disabled="!selectedFile2"
          >
            <el-icon><Upload /></el-icon>
            开始导入
          </el-button>
          <el-button @click="resetUpload2">重置</el-button>
        </div>
      </el-card>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, DocumentCopy, Upload, UploadFilled } from '@element-plus/icons-vue'
import { importRecord1, importRecord2 } from '@/api/externalData'

const uploadRef1 = ref(null)
const uploadRef2 = ref(null)
const selectedFile1 = ref(null)
const selectedFile2 = ref(null)
const importing1 = ref(false)
const importing2 = ref(false)
const importResult1 = ref(null)
const importResult2 = ref(null)

// Record1 文件选择
const handleFileChange1 = (file) => {
  selectedFile1.value = file.raw
  importResult1.value = null
}

// Record2 文件选择
const handleFileChange2 = (file) => {
  selectedFile2.value = file.raw
  importResult2.value = null
}

// 导入Record1
const handleImport1 = async () => {
  if (!selectedFile1.value) {
    ElMessage.warning('请先选择文件')
    return
  }

  importing1.value = true
  try {
    const res = await importRecord1(selectedFile1.value)
    console.log('✅ Record1 导入响应:', res)
    
    if (res && res.successCount !== undefined) {
      importResult1.value = res
      ElMessage.success(`导入完成！成功 ${res.successCount} 行，失败 ${res.failCount} 行`)
    } else {
      ElMessage.error('导入失败')
    }
  } catch (error) {
    console.error('❌ Record1 导入失败:', error)
    ElMessage.error('导入失败: ' + (error.message || '未知错误'))
  } finally {
    importing1.value = false
  }
}

// 导入Record2
const handleImport2 = async () => {
  if (!selectedFile2.value) {
    ElMessage.warning('请先选择文件')
    return
  }

  importing2.value = true
  try {
    const res = await importRecord2(selectedFile2.value)
    console.log('✅ Record2 导入响应:', res)
    
    if (res && res.successCount !== undefined) {
      importResult2.value = res
      ElMessage.success(`导入完成！成功 ${res.successCount} 行，失败 ${res.failCount} 行`)
    } else {
      ElMessage.error('导入失败')
    }
  } catch (error) {
    console.error('❌ Record2 导入失败:', error)
    ElMessage.error('导入失败: ' + (error.message || '未知错误'))
  } finally {
    importing2.value = false
  }
}

// 重置Record1
const resetUpload1 = () => {
  if (uploadRef1.value) {
    uploadRef1.value.clearFiles()
  }
  selectedFile1.value = null
  importResult1.value = null
}

// 重置Record2
const resetUpload2 = () => {
  if (uploadRef2.value) {
    uploadRef2.value.clearFiles()
  }
  selectedFile2.value = null
  importResult2.value = null
}
</script>

<style scoped>
.external-data-import {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.import-section {
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.import-result {
  margin-top: 20px;
}

.el-upload {
  width: 100%;
}

.el-upload-dragger {
  width: 100% !important;
}
</style>
