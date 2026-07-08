<template>
  <div class="login-container">
    <div class="login-wrapper">
      <div class="login-header">
        <h1>标注系统</h1>
        <p>管理后台</p>
      </div>
      <el-card class="login-card">
        <el-form :model="form" :rules="rules" ref="formRef" label-width="0">
          <el-form-item prop="username">
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              size="large"
              prefix-icon="user"
            />
          </el-form-item>
          <el-form-item prop="password">
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              prefix-icon="lock"
              show-password
            />
          </el-form-item>
          <el-form-item>
            <div class="login-options">
              <el-checkbox v-model="rememberMe">记住我</el-checkbox>
            </div>
          </el-form-item>
          <el-form-item>
            <el-button
              type="primary"
              size="large"
              style="width: 100%"
              @click="handleLogin"
              :loading="loading"
            >
              登 录
            </el-button>
          </el-form-item>
        </el-form>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const formRef = ref(null)
const loading = ref(false)
const rememberMe = ref(false)

const form = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }]
}

const handleLogin = async () => {
  await formRef.value.validate().then(async () => {
    loading.value = true
    try {
      const { access_token, user } = await request.post('/auth/login', form)
      localStorage.setItem('token', access_token)
      localStorage.setItem('user', JSON.stringify(user))
      if (rememberMe.value) {
        localStorage.setItem('rememberMe', 'true')
        localStorage.setItem('username', form.username)
      } else {
        localStorage.removeItem('rememberMe')
        localStorage.removeItem('username')
      }
      ElMessage.success('登录成功')
      router.push('/dashboard')
    } catch (error) {
      console.error('Login failed:', error)
    } finally {
      loading.value = false
    }
  }).catch(err => {
    console.error('Validation failed:', err)
  })
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-wrapper {
  width: 420px;
}

.login-header {
  text-align: center;
  margin-bottom: 30px;
}

.login-header h1 {
  font-size: 32px;
  font-weight: 600;
  color: #fff;
  margin: 0;
}

.login-header p {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
  margin: 8px 0 0 0;
}

.login-card {
  border-radius: 12px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.login-card :deep(.el-card__body) {
  padding: 30px;
}

.login-options {
  display: flex;
  justify-content: flex-start;
}

.login-options :deep(.el-checkbox__label) {
  color: #606266;
  font-size: 14px;
}
</style>
