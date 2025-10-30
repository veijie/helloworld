<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <div class="card-header">
          <h1>生日查询系统</h1>
        </div>
      </template>

      <el-form :model="form" :rules="rules" ref="formRef" label-width="80px">
        <el-form-item label="组织" prop="organization">
          <el-input v-model="form.organization" placeholder="请输入组织名称" />
        </el-form-item>

        <el-form-item label="手机号" prop="phone">
          <el-input v-model="form.phone" placeholder="请输入手机号" />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleLogin" :loading="loading" style="width: 100%">
            登录
          </el-button>
        </el-form-item>
      </el-form>

      <el-divider>或</el-divider>

      <el-button
        v-if="isWechat"
        type="success"
        @click="handleWechatLogin"
        :loading="loading"
        style="width: 100%"
      >
        <el-icon><ChatDotRound /></el-icon>
        <span style="margin-left: 8px">微信登录</span>
      </el-button>

      <div v-else class="wechat-tip">
        请在微信中打开以使用微信登录
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { ElMessage } from 'element-plus'
import { ChatDotRound } from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()

const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  organization: '',
  phone: '',
  password: ''
})

const rules = {
  organization: [{ required: true, message: '请输入组织名称', trigger: 'blur' }],
  phone: [{ required: true, message: '请输入手机号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

// Check if in WeChat browser
const isWechat = computed(() => {
  const ua = navigator.userAgent.toLowerCase()
  return ua.includes('micromessenger')
})

const handleLogin = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true

      const result = await authStore.login(form)

      loading.value = false

      if (result.success) {
        ElMessage.success('登录成功')
        router.push('/')
      } else {
        ElMessage.error(result.error)
      }
    }
  })
}

const handleWechatLogin = () => {
  if (!form.organization) {
    ElMessage.warning('请先输入组织名称')
    return
  }

  // Redirect to WeChat OAuth
  // This is a placeholder - actual implementation depends on WeChat config
  const appId = 'YOUR_WECHAT_APP_ID'
  const redirectUri = encodeURIComponent(window.location.origin + '/wechat-callback')
  const state = encodeURIComponent(form.organization)

  window.location.href = `https://open.weixin.qq.com/connect/oauth2/authorize?appid=${appId}&redirect_uri=${redirectUri}&response_type=code&scope=snsapi_userinfo&state=${state}#wechat_redirect`
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 400px;
  max-width: 90%;
}

.card-header {
  text-align: center;
}

.card-header h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
}

.wechat-tip {
  text-align: center;
  color: #909399;
  font-size: 14px;
}
</style>
