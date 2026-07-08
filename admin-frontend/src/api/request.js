import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

request.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    ElMessage.error('Request configuration error')
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  response => {
    const data = response.data
    if (response.status === 200) {
      if (data.message) {
        ElMessage.success(data.message)
      }
      return data
    } else {
      ElMessage.error(data.error || 'Request failed')
      return Promise.reject(data)
    }
  },
  error => {
    if (error.response) {
      const { status, data } = error.response
      if (status === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        ElMessage.error('Login expired, please login again')
        setTimeout(() => {
          window.location.href = '/login'
        }, 1000)
      } else if (status === 403) {
        ElMessage.error('No permission to access')
      } else if (status === 404) {
        ElMessage.error('Resource not found')
      } else if (status === 500) {
        ElMessage.error('Server internal error')
      } else {
        ElMessage.error(data.error || data.message || `Request failed with status ${status}`)
      }
    } else if (error.request) {
      ElMessage.error('Network error, please check your network connection')
    } else {
      ElMessage.error(`Request error: ${error.message}`)
    }
    return Promise.reject(error)
  }
)

export default request