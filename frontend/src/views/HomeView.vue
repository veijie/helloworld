<template>
  <div class="home-container">
    <h1>欢迎使用生日查询系统</h1>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #409eff">
            <el-icon :size="32"><User /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.total_birthdays || 0 }}</div>
            <div class="stat-label">总生日数</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #67c23a">
            <el-icon :size="32"><Calendar /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.today_birthdays || 0 }}</div>
            <div class="stat-label">今日生日</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #e6a23c">
            <el-icon :size="32"><Clock /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.week_birthdays || 0 }}</div>
            <div class="stat-label">本周生日</div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-icon" style="background: #f56c6c">
            <el-icon :size="32"><Moon /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.month_birthdays || 0 }}</div>
            <div class="stat-label">本月生日</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>今日生日</span>
            </div>
          </template>
          <el-empty v-if="todayBirthdays.length === 0" description="今天没有生日" />
          <el-table v-else :data="todayBirthdays" style="width: 100%">
            <el-table-column prop="name" label="姓名" />
            <el-table-column prop="phone" label="手机号" />
            <el-table-column label="类型">
              <template #default="{ row }">
                {{ row.birthday_type === 'lunar' ? '农历' : '阳历' }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>快捷操作</span>
            </div>
          </template>
          <div class="quick-actions">
            <el-button type="primary" @click="goToCalendar">
              <el-icon><Calendar /></el-icon>
              <span>查看日历</span>
            </el-button>
            <el-button type="success" @click="goToBirthdays">
              <el-icon><List /></el-icon>
              <span>查看详情</span>
            </el-button>
            <el-button
              v-if="authStore.hasPermission('can_import')"
              type="warning"
              @click="goToImport"
            >
              <el-icon><Upload /></el-icon>
              <span>导入数据</span>
            </el-button>
            <el-button
              v-if="authStore.hasPermission('can_export')"
              type="info"
              @click="handleExport"
            >
              <el-icon><Download /></el-icon>
              <span>导出数据</span>
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { User, Calendar, Clock, Moon, List, Upload, Download } from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()

const stats = ref({})
const todayBirthdays = ref([])

const fetchStats = async () => {
  try {
    const orgId = authStore.user?.organization_id
    if (!orgId) return

    const response = await api.get(`/organizations/${orgId}/stats`)
    stats.value = response.data.stats

    // Fetch today's birthdays
    const today = new Date()
    const year = today.getFullYear()
    const month = today.getMonth() + 1
    const day = today.getDate()

    const birthdaysResponse = await api.get('/birthdays/yearly', {
      params: { year, month, day }
    })
    todayBirthdays.value = birthdaysResponse.data.birthdays
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

const goToCalendar = () => router.push('/calendar')
const goToBirthdays = () => router.push('/birthdays')
const goToImport = () => router.push('/import')

const handleExport = async () => {
  try {
    const response = await api.get('/excel/export', {
      responseType: 'blob'
    })

    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `birthdays_${new Date().getFullYear()}.xlsx`)
    document.body.appendChild(link)
    link.click()
    link.remove()

    ElMessage.success('导出成功')
  } catch (error) {
    ElMessage.error('导出失败')
  }
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.home-container {
  padding: 20px;
}

h1 {
  margin-bottom: 30px;
  color: #303133;
}

.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  padding: 20px;
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-right: 20px;
}

.stat-content {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 5px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: bold;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.quick-actions .el-button {
  width: 100%;
  justify-content: flex-start;
}
</style>
