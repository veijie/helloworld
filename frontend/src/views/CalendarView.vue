<template>
  <div class="calendar-container">
    <div class="calendar-header">
      <h2>生日日历</h2>
      <div class="calendar-controls">
        <el-button @click="previousYear">
          <el-icon><ArrowLeft /></el-icon>
        </el-button>
        <el-select v-model="selectedYear" @change="handleYearChange" style="width: 120px">
          <el-option
            v-for="year in years"
            :key="year"
            :label="`${year}年`"
            :value="year"
          />
        </el-select>
        <el-button @click="nextYear">
          <el-icon><ArrowRight /></el-icon>
        </el-button>
        <el-button type="primary" @click="goToToday">
          今天
        </el-button>
      </div>
    </div>

    <div class="calendar-grid">
      <div
        v-for="month in 12"
        :key="month"
        class="month-card"
      >
        <div class="month-header">
          {{ month }}月
        </div>
        <div class="days-grid">
          <div
            v-for="day in getDaysInMonth(selectedYear, month)"
            :key="day"
            :class="getDayClass(month, day)"
            @click="showBirthdaysOnDay(month, day)"
          >
            <div class="day-number">{{ day }}</div>
            <div v-if="hasBirthdaysOnDay(month, day)" class="birthday-indicator">
              {{ getBirthdayCount(month, day) }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Birthday Detail Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="`${selectedYear}年${selectedMonth}月${selectedDay}日的生日`"
      width="500px"
    >
      <el-empty v-if="selectedDayBirthdays.length === 0" description="这天没有生日" />
      <div v-else>
        <div
          v-for="birthday in selectedDayBirthdays"
          :key="birthday.id"
          class="birthday-item"
        >
          <div class="birthday-info">
            <h3>{{ birthday.name }}</h3>
            <p>{{ birthday.phone }}</p>
            <p class="birthday-detail">
              <span v-if="birthday.birthday_type === 'lunar'">
                🌙 农历{{ birthday.yearly.original_lunar_month }}月{{ birthday.yearly.original_lunar_day }}日
              </span>
              <span v-else>
                ☀️ 阳历{{ birthday.solar_month }}月{{ birthday.solar_day }}日
              </span>
            </p>
            <p v-if="birthday.yearly.is_adjusted" class="adjustment-note">
              ⚠️ {{ birthday.yearly.adjustment_note }}
            </p>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import api from '@/api'
import { ElMessage } from 'element-plus'
import { ArrowLeft, ArrowRight } from '@element-plus/icons-vue'

const currentYear = new Date().getFullYear()
const currentMonth = new Date().getMonth() + 1
const currentDay = new Date().getDate()

const selectedYear = ref(currentYear)
const yearlyBirthdays = ref([])
const dialogVisible = ref(false)
const selectedMonth = ref(null)
const selectedDay = ref(null)
const selectedDayBirthdays = ref([])

// Generate years array (2025-2076)
const years = computed(() => {
  const arr = []
  for (let i = 2025; i <= 2076; i++) {
    arr.push(i)
  }
  return arr
})

const getDaysInMonth = (year, month) => {
  return new Date(year, month, 0).getDate()
}

const getDayClass = (month, day) => {
  const classes = ['day-cell']

  if (selectedYear.value === currentYear && month === currentMonth && day === currentDay) {
    classes.push('today')
  }

  const date = new Date(selectedYear.value, month - 1, day)
  const now = new Date()
  now.setHours(0, 0, 0, 0)

  if (date < now) {
    classes.push('past')
  } else if (date.getTime() === now.getTime()) {
    classes.push('current')
  }

  if (hasBirthdaysOnDay(month, day)) {
    classes.push('has-birthday')
  }

  return classes.join(' ')
}

const hasBirthdaysOnDay = (month, day) => {
  return yearlyBirthdays.value.some(
    b => b.yearly.calculated_month === month && b.yearly.calculated_day === day
  )
}

const getBirthdayCount = (month, day) => {
  return yearlyBirthdays.value.filter(
    b => b.yearly.calculated_month === month && b.yearly.calculated_day === day
  ).length
}

const showBirthdaysOnDay = (month, day) => {
  selectedMonth.value = month
  selectedDay.value = day
  selectedDayBirthdays.value = yearlyBirthdays.value.filter(
    b => b.yearly.calculated_month === month && b.yearly.calculated_day === day
  )
  dialogVisible.value = true
}

const fetchYearlyBirthdays = async () => {
  try {
    const response = await api.get('/birthdays/yearly', {
      params: { year: selectedYear.value }
    })
    yearlyBirthdays.value = response.data.birthdays
  } catch (error) {
    ElMessage.error('Failed to load birthdays')
  }
}

const handleYearChange = () => {
  fetchYearlyBirthdays()
}

const previousYear = () => {
  if (selectedYear.value > 2025) {
    selectedYear.value--
    fetchYearlyBirthdays()
  }
}

const nextYear = () => {
  if (selectedYear.value < 2076) {
    selectedYear.value++
    fetchYearlyBirthdays()
  }
}

const goToToday = () => {
  selectedYear.value = currentYear
  fetchYearlyBirthdays()

  // Scroll to current month
  setTimeout(() => {
    const monthCards = document.querySelectorAll('.month-card')
    if (monthCards[currentMonth - 1]) {
      monthCards[currentMonth - 1].scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }, 100)
}

onMounted(() => {
  fetchYearlyBirthdays()
  goToToday()
})
</script>

<style scoped>
.calendar-container {
  padding: 20px;
}

.calendar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.calendar-controls {
  display: flex;
  gap: 10px;
  align-items: center;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.month-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  overflow: hidden;
  background: white;
}

.month-header {
  background: #409eff;
  color: white;
  padding: 12px;
  text-align: center;
  font-weight: bold;
  font-size: 16px;
}

.days-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 1px;
  background: #e4e7ed;
  padding: 1px;
}

.day-cell {
  aspect-ratio: 1;
  background: white;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
  transition: all 0.2s;
}

.day-cell:hover {
  background: #ecf5ff;
}

.day-cell.past {
  color: #c0c4cc;
}

.day-cell.today {
  border: 2px solid #409eff;
  font-weight: bold;
}

.day-cell.current {
  background: #409eff;
  color: white;
}

.day-cell.has-birthday {
  background: #fef0f0;
  color: #f56c6c;
  font-weight: bold;
}

.day-cell.has-birthday.current {
  background: #f56c6c;
  color: white;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

.day-number {
  font-size: 14px;
}

.birthday-indicator {
  position: absolute;
  bottom: 2px;
  right: 2px;
  background: #f56c6c;
  color: white;
  border-radius: 10px;
  padding: 2px 6px;
  font-size: 10px;
}

.birthday-item {
  padding: 15px;
  border-bottom: 1px solid #ebeef5;
}

.birthday-item:last-child {
  border-bottom: none;
}

.birthday-info h3 {
  margin: 0 0 8px 0;
  color: #303133;
}

.birthday-info p {
  margin: 4px 0;
  color: #606266;
  font-size: 14px;
}

.birthday-detail {
  color: #409eff !important;
  font-weight: 500;
}

.adjustment-note {
  color: #e6a23c !important;
  font-size: 12px;
}
</style>
