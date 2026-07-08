import axios from 'axios'
import { useMessage } from 'naive-ui'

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
    return Promise.reject(error)
  }
)

request.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    if (error.response) {
      if (error.response.status === 401) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        window.location.href = '/login'
      }
      const message = useMessage()
      message.error(error.response.data.error || '请求失败')
    } else {
      const message = useMessage()
      message.error('网络错误')
    }
    return Promise.reject(error)
  }
)

export default request