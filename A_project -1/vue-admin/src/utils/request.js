// HTTP请求工具，自动携带token

// 从本地存储获取tokendsfe
const getToken = () => {
  return localStorage.getItem('adminToken')
}

// 设置token到本地存储asdwa
const setToken = (token) => {
  if (token) {
    localStorage.setItem('adminToken', token)
  } else {
    localStorage.removeItem('adminToken')
  }
}

// 清除token
const clearToken = () => {
  localStorage.removeItem('adminToken')
}

// 封装fetch请求
const request = async (url, options = {}) => {
  // 设置默认请求头
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers
  }

  // 添加token到请求头
  const token = getToken()
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  // 构建完整URL：/api/admin + 路径
  const apiUrl = url.startsWith('/') ? `/api/admin${url}` : `/api/admin/${url}`

  // 发送请求
  try {
    const response = await fetch(apiUrl, {
      ...options,
      headers
    })

    // 解析响应
    const data = await response.json()

    // 处理token过期或无效的情况
    if (data.code === 401 || data.message === 'Token expired' || data.message === 'Invalid token') {
      // 清除无效token
      clearToken()
      // 跳转到登录页
      window.location.href = '/admin/login'
      return Promise.reject(new Error('Token expired'))
    }

    return data
  } catch (error) {
    console.error('Request failed:', error)
    return Promise.reject(error)
  }
}

// 导出常用的请求方法
export default {
  get: (url, options = {}) => request(url, { ...options, method: 'GET' }),
  post: (url, data, options = {}) => request(url, { ...options, method: 'POST', body: JSON.stringify(data) }),
  put: (url, data, options = {}) => request(url, { ...options, method: 'PUT', body: JSON.stringify(data) }),
  delete: (url, options = {}) => request(url, { ...options, method: 'DELETE' }),
  setToken,
  clearToken,
  getToken
}
