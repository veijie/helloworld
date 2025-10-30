<template>
  <div class="birthdays-container">
    <div class="page-header">
      <h2>生日详细信息</h2>
      <div class="header-actions">
        <el-input
          v-model="searchText"
          placeholder="搜索姓名或手机号"
          style="width: 300px"
          clearable
          @change="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="filterType" placeholder="类型" style="width: 120px" @change="handleSearch">
          <el-option label="全部" value="" />
          <el-option label="农历" value="lunar" />
          <el-option label="阳历" value="solar" />
        </el-select>
      </div>
    </div>

    <el-table :data="birthdays" style="width: 100%" v-loading="loading">
      <el-table-column prop="name" label="姓名" width="120" />
      <el-table-column prop="phone" label="手机号" width="150" />
      <el-table-column label="性别" width="80">
        <template #default="{ row }">
          {{ row.gender === 'M' ? '男' : row.gender === 'F' ? '女' : '未知' }}
        </template>
      </el-table-column>
      <el-table-column label="生日类型" width="100">
        <template #default="{ row }">
          <el-tag :type="row.birthday_type === 'lunar' ? 'warning' : 'success'">
            {{ row.birthday_type === 'lunar' ? '农历' : '阳历' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="原始日期" width="150">
        <template #default="{ row }">
          <span v-if="row.birthday_type === 'lunar'">
            农历{{ row.lunar_month }}月{{ row.lunar_day }}日
          </span>
          <span v-else>
            阳历{{ row.solar_month }}月{{ row.solar_day }}日
          </span>
        </template>
      </el-table-column>
      <el-table-column label="今年日期" width="150">
        <template #default="{ row }">
          <span v-if="row.yearly">
            {{ row.yearly.calculated_month }}月{{ row.yearly.calculated_day }}日
            <el-tag v-if="row.yearly.is_adjusted" type="warning" size="small" style="margin-left: 5px">
              已调整
            </el-tag>
          </span>
        </template>
      </el-table-column>
      <el-table-column prop="notes" label="备注" show-overflow-tooltip />
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" size="small" @click="viewDetail(row)">
            详情
          </el-button>
          <el-button
            v-if="canEdit(row)"
            link
            type="warning"
            size="small"
            @click="editBirthday(row)"
          >
            编辑
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[20, 50, 100]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSearch"
        @current-change="handleSearch"
      />
    </div>

    <!-- Detail Dialog -->
    <el-dialog v-model="detailDialogVisible" title="生日详情" width="600px">
      <div v-if="selectedBirthday" class="detail-content">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="姓名">{{ selectedBirthday.name }}</el-descriptions-item>
          <el-descriptions-item label="手机号">{{ selectedBirthday.phone }}</el-descriptions-item>
          <el-descriptions-item label="性别">
            {{ selectedBirthday.gender === 'M' ? '男' : selectedBirthday.gender === 'F' ? '女' : '未知' }}
          </el-descriptions-item>
          <el-descriptions-item label="类型">
            {{ selectedBirthday.birthday_type === 'lunar' ? '农历' : '阳历' }}
          </el-descriptions-item>
          <el-descriptions-item label="原始日期" :span="2">
            <span v-if="selectedBirthday.birthday_type === 'lunar'">
              农历{{ selectedBirthday.lunar_month }}月{{ selectedBirthday.lunar_day }}日
              <span v-if="selectedBirthday.lunar_year">({{ selectedBirthday.lunar_year }}年)</span>
            </span>
            <span v-else>
              阳历{{ selectedBirthday.solar_month }}月{{ selectedBirthday.solar_day }}日
              <span v-if="selectedBirthday.solar_year">({{ selectedBirthday.solar_year }}年)</span>
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="备注" :span="2">
            {{ selectedBirthday.notes || '无' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>

    <!-- Edit Dialog -->
    <el-dialog v-model="editDialogVisible" title="编辑生日" width="500px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="姓名">
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="editForm.gender">
            <el-radio label="M">男</el-radio>
            <el-radio label="F">女</el-radio>
            <el-radio label="U">未知</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="editForm.notes" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

const authStore = useAuthStore()

const birthdays = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const searchText = ref('')
const filterType = ref('')

const detailDialogVisible = ref(false)
const editDialogVisible = ref(false)
const selectedBirthday = ref(null)
const editForm = ref({})

const fetchBirthdays = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      search: searchText.value,
      birthday_type: filterType.value
    }

    // Also get this year's data
    const year = new Date().getFullYear()
    const [birthdaysRes, yearlyRes] = await Promise.all([
      api.get('/birthdays/list', { params }),
      api.get('/birthdays/yearly', { params: { year } })
    ])

    // Merge yearly data
    const yearlyMap = new Map(
      yearlyRes.data.birthdays.map(b => [b.id, b.yearly])
    )

    birthdays.value = birthdaysRes.data.birthdays.map(b => ({
      ...b,
      yearly: yearlyMap.get(b.id)
    }))

    total.value = birthdaysRes.data.pagination.total
  } catch (error) {
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  currentPage.value = 1
  fetchBirthdays()
}

const viewDetail = (row) => {
  selectedBirthday.value = row
  detailDialogVisible.value = true
}

const canEdit = (row) => {
  if (!authStore.hasPermission('can_edit')) return false
  if (authStore.isAdmin) return true
  return row.imported_by === authStore.user?.id
}

const editBirthday = (row) => {
  selectedBirthday.value = row
  editForm.value = {
    name: row.name,
    gender: row.gender,
    notes: row.notes
  }
  editDialogVisible.value = true
}

const saveEdit = async () => {
  try {
    await api.put(`/birthdays/${selectedBirthday.value.id}`, editForm.value)
    ElMessage.success('保存成功')
    editDialogVisible.value = false
    fetchBirthdays()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

onMounted(() => {
  fetchBirthdays()
})
</script>

<style scoped>
.birthdays-container {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.detail-content {
  padding: 20px 0;
}
</style>
