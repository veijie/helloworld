<template>
  <div class="import-container">
    <h2>导入生日数据</h2>

    <el-card>
      <template #header>
        <div class="card-header">
          <span>Excel 导入</span>
          <el-button type="primary" link @click="downloadTemplate">
            <el-icon><Download /></el-icon>
            下载导入模板
          </el-button>
        </div>
      </template>

      <el-alert
        title="导入说明"
        type="info"
        :closable="false"
        style="margin-bottom: 20px"
      >
        <ul style="margin: 10px 0; padding-left: 20px">
          <li>请先下载导入模板，按照模板格式填写数据</li>
          <li>必填字段：姓名、手机号、生日类型</li>
          <li>生日类型：填写 "lunar" 或 "阳历" 表示农历，"solar" 或 "阳历" 表示阳历</li>
          <li>农历生日需填写：农历月、农历日</li>
          <li>阳历生日需填写：阳历月、阳历日</li>
          <li>如手机号已存在，将更新该记录</li>
        </ul>
      </el-alert>

      <el-upload
        ref="uploadRef"
        :action="uploadUrl"
        :headers="uploadHeaders"
        :on-success="handleSuccess"
        :on-error="handleError"
        :before-upload="beforeUpload"
        :limit="1"
        :auto-upload="false"
        drag
        accept=".xlsx,.xls"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 xlsx/xls 文件，且不超过 50MB
          </div>
        </template>
      </el-upload>

      <div class="upload-actions">
        <el-button type="primary" @click="submitUpload" :loading="uploading">
          <el-icon><Upload /></el-icon>
          开始导入
        </el-button>
        <el-button @click="clearFiles">
          <el-icon><Delete /></el-icon>
          清空
        </el-button>
      </div>
    </el-card>

    <!-- Import Result -->
    <el-card v-if="importResult" style="margin-top: 20px">
      <template #header>
        <span>导入结果</span>
      </template>

      <el-result
        :icon="importResult.error_count === 0 ? 'success' : 'warning'"
        :title="importResult.message"
        :sub-title="`成功: ${importResult.success_count} 条，失败: ${importResult.error_count} 条`"
      />

      <el-table
        v-if="importResult.errors && importResult.errors.length > 0"
        :data="importResult.errors"
        style="width: 100%; margin-top: 20px"
      >
        <el-table-column prop="row" label="行号" width="100" />
        <el-table-column prop="error" label="错误信息" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/store/auth'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { Download, UploadFilled, Upload, Delete } from '@element-plus/icons-vue'

const authStore = useAuthStore()

const uploadRef = ref(null)
const uploading = ref(false)
const importResult = ref(null)

const uploadUrl = computed(() => {
  return `${import.meta.env.VITE_API_BASE_URL || '/api'}/excel/import`
})

const uploadHeaders = computed(() => {
  return {
    Authorization: `Bearer ${authStore.accessToken}`
  }
})

const downloadTemplate = async () => {
  try {
    const response = await api.get('/excel/template', {
      responseType: 'blob'
    })

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'birthday_import_template.xlsx')
    document.body.appendChild(link)
    link.click()
    link.remove()

    ElMessage.success('模板下载成功')
  } catch (error) {
    ElMessage.error('模板下载失败')
  }
}

const beforeUpload = (file) => {
  const isExcel = file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
                  file.type === 'application/vnd.ms-excel'
  const isLt50M = file.size / 1024 / 1024 < 50

  if (!isExcel) {
    ElMessage.error('只能上传 Excel 文件！')
    return false
  }

  if (!isLt50M) {
    ElMessage.error('文件大小不能超过 50MB！')
    return false
  }

  return true
}

const submitUpload = () => {
  if (!uploadRef.value) return

  uploading.value = true
  importResult.value = null
  uploadRef.value.submit()
}

const handleSuccess = (response) => {
  uploading.value = false
  importResult.value = response

  if (response.error_count === 0) {
    ElMessage.success('导入成功！')
  } else {
    ElMessage.warning(`导入完成，但有 ${response.error_count} 条记录失败`)
  }
}

const handleError = (error) => {
  uploading.value = false
  console.error('Upload error:', error)
  ElMessage.error('导入失败，请检查文件格式')
}

const clearFiles = () => {
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
  importResult.value = null
}
</script>

<style scoped>
.import-container {
  padding: 20px;
}

h2 {
  margin-bottom: 20px;
  color: #303133;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.upload-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}
</style>
