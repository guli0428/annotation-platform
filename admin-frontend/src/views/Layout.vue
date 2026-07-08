<template>
  <el-container class="layout-container">
    <el-aside width="200px" class="sidebar">
      <div class="logo">
        <h3>{{ userInfo.role === 'admin' ? '管理后台' : '标注工作台' }}</h3>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/dashboard">
          <span>仪表盘</span>
        </el-menu-item>

        <el-menu-item index="/quality">
          <span>📊 数据质量中心</span>
        </el-menu-item>

        <template v-if="userInfo.role === 'admin'">
          <el-menu-item index="/users">
            <span>用户管理</span>
          </el-menu-item>
          <el-menu-item index="/data">
            <span>数据管理</span>
          </el-menu-item>
          <el-menu-item index="/tasks">
            <span>任务管理</span>
          </el-menu-item>
          <el-menu-item index="/review">
            <span>审核管理</span>
          </el-menu-item>
          <el-menu-item index="/logs">
            <span>操作日志</span>
          </el-menu-item>
        </template>

        <template v-else>
          <el-menu-item index="/my-tasks">
            <span>我的任务</span>
          </el-menu-item>
          <el-menu-item index="/annotate">
            <span>标注工作台</span>
          </el-menu-item>
          <el-menu-item index="/my-annotations">
            <span>我的标注</span>
          </el-menu-item>
        </template>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <span class="page-title">{{ pageTitle }}</span>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              {{ userInfo.username }}
              <el-tag size="small" :type="userInfo.role === 'admin' ? 'danger' : 'success'" style="margin-left: 8px;">
                {{ userInfo.role === 'admin' ? '管理员' : '标注员' }}
              </el-tag>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowDown } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userInfo = ref(JSON.parse(localStorage.getItem('user') || '{}'))

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const titles = {
    '/dashboard': userInfo.value.role === 'admin' ? '仪表盘' : '我的工作台',
    '/users': '用户管理',
    '/data': '数据管理',
    '/tasks': '任务管理',
    '/review': '审核管理',
    '/logs': '操作日志',
    '/my-tasks': '我的任务',
    '/annotate': '标注工作台',
    '/my-annotations': '我的标注',
    '/quality': '数据质量中心'
  }
  return titles[route.path] || '标注系统'
})

const handleCommand = (command) => {
  if (command === 'logout') {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    router.push('/login')
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  border-bottom: 1px solid #1f2d3d;
}

.logo h3 {
  margin: 0;
  font-size: 18px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #fff;
  box-shadow: 0 1px 4px rgba(0,21,41,.08);
  padding: 0 20px;
}

.page-title {
  font-size: 18px;
  font-weight: 500;
}

.user-info {
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 5px;
}

.main-content {
  background-color: #f0f2f5;
  padding: 20px;
}
</style>
