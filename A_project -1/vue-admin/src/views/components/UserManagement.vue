<template>
  <div class="user-management">
    <div class="action-bar">
      <div class="btn-group">
        <button class="btn-primary" @click="showCreateModal = true">
          <span>➕</span>
          <span>批量创建用户</span>
        </button>
        <button class="btn-primary" @click="showAddModal = true">
          <span>➕</span>
          <span>新增用户</span>
        </button>
        <button class="btn-danger" @click="handleBatchDelete" :disabled="selectedUsers.length === 0">
          <span>🗑️</span>
          <span>批量删除</span>
        </button>
      </div>
      <div class="search-box">
        <input type="text" placeholder="搜索用户..." v-model="searchQuery">
        <span class="search-icon">🔍</span>
      </div>
    </div>
    

    
    <div class="table-container">
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>
      <table v-else class="data-table">
        <thead>
          <tr>
            <th>
              <input type="checkbox" v-model="selectAll" @change="toggleSelectAll">
            </th>
            <th>用户ID</th>
            <th>用户名</th>
            <th>真实姓名</th>
            <th>昵称</th>
            <th>密码</th>
            <th>电话</th>
            <th>状态</th>
            <th>注册时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in filteredUsers" :key="user.id">
            <td>
              <input type="checkbox" v-model="selectedUsers" :value="user.id">
            </td>
            <td>{{ user.id }}</td>
            <td>
              <div class="user-cell">
                <img :src="user.avatar" alt="Avatar" class="user-avatar-sm">
                <span>{{ user.name }}</span>
              </div>
            </td>
            <td>{{ user.fullName || '-' }}</td>
            <td>{{ user.nickName || '-' }}</td>
            <td>••••••••</td>
            <td>{{ user.phone }}</td>
            <td>
              <span class="status-badge" :class="user.status">{{ user.statusText }}</span>
            </td>
            <td>{{ user.registerTime }}</td>
            <td>
              <button class="action-btn" @click="toggleUserStatus(user)">
                {{ user.status === 'active' ? '禁用' : '启用' }}
              </button>
              <button class="action-btn edit" @click="editUser(user)">编辑</button>
            </td>
          </tr>
          <tr v-if="filteredUsers.length === 0">
            <td colspan="10" class="empty-state">
              <p>暂无用户数据</p>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    
    <div class="pagination">
      <button class="page-btn" :disabled="currentPage === 1">上一页</button>
      <span class="page-info">第 {{ currentPage }} 页，共 {{ totalPages }} 页</span>
      <button class="page-btn" :disabled="currentPage === totalPages">下一页</button>
    </div>
    
    <div class="modal" v-if="showCreateModal" @click.self="showCreateModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>批量创建用户</h3>
          <button class="close-btn" @click="showCreateModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>上传Excel文件</label>
            <input type="file" accept=".xlsx,.xls" class="file-input">
            <p class="form-hint">支持批量导入用户信息，请下载模板填写</p>
          </div>
          <div class="form-group">
            <label>默认套餐</label>
            <select class="form-select">
              <option>基础监控版</option>
              <option>高级陪伴版</option>
              <option>尊享定制版</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showCreateModal = false">取消</button>
          <button class="btn-primary" @click="handleCreateUsers">确认创建</button>
        </div>
      </div>
    </div>
    
    <div class="modal" v-if="showAddModal" @click.self="showAddModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>新增用户</h3>
          <button class="close-btn" @click="showAddModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>头像</label>
            <div class="avatar-upload">
              <div class="avatar-preview">
                <img :src="newUser.avatar" alt="Avatar" class="avatar-img">
              </div>
              <input type="file" accept="image/*" @change="handleAvatarUpload($event, 'new')" class="avatar-input">
              <p class="form-hint">点击上传头像，支持 JPG、PNG 格式</p>
            </div>
          </div>
          <div class="form-group">
            <label>手机号码</label>
            <input type="text" class="form-input" v-model="newUser.phone" placeholder="请输入手机号码">
          </div>
          <div class="form-group">
            <label>真实姓名</label>
            <input type="text" class="form-input" v-model="newUser.fullName" placeholder="请输入真实姓名">
          </div>
          <div class="form-group">
            <label>昵称</label>
            <input type="text" class="form-input" v-model="newUser.nickName" placeholder="请输入昵称">
          </div>
          <div class="form-group">
            <label>密码</label>
            <input type="password" class="form-input" v-model="newUser.password" placeholder="请输入密码（长度8-16位）">
            <p class="form-hint">密码长度8-16位，包含字母和数字</p>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showAddModal = false">取消</button>
          <button class="btn-primary" @click="handleAddUser">确认添加</button>
        </div>
      </div>
    </div>
    
    <div class="modal" v-if="showEditModal" @click.self="showEditModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>编辑用户</h3>
          <button class="close-btn" @click="showEditModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>头像</label>
            <div class="avatar-upload">
              <div class="avatar-preview">
                <img :src="editUserForm.avatar" alt="Avatar" class="avatar-img">
              </div>
              <input type="file" accept="image/*" @change="handleAvatarUpload($event, 'edit')" class="avatar-input">
              <p class="form-hint">点击上传头像，支持 JPG、PNG 格式</p>
            </div>
          </div>
          <div class="form-group">
            <label>手机号码</label>
            <input type="text" class="form-input" v-model="editUserForm.phone" placeholder="请输入手机号码">
          </div>
          <div class="form-group">
            <label>真实姓名</label>
            <input type="text" class="form-input" v-model="editUserForm.fullName" placeholder="请输入真实姓名">
          </div>
          <div class="form-group">
            <label>昵称</label>
            <input type="text" class="form-input" v-model="editUserForm.nickName" placeholder="请输入昵称">
          </div>
          <div class="form-group">
            <label>状态</label>
            <select class="form-select" v-model="editUserForm.state">
              <option value="1">正常</option>
              <option value="0">已禁用</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showEditModal = false">取消</button>
          <button class="btn-primary" @click="handleEditUser">保存修改</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
// 导入请求工具
import request from '../../utils/request'

const searchQuery = ref('')
const currentPage = ref(1)
const totalPages = ref(5)
const showCreateModal = ref(false)
const showAddModal = ref(false)
const showEditModal = ref(false)
const currentEditUser = ref(null)
const loading = ref(false)
const selectAll = ref(false)
const selectedUsers = ref([])

const newUser = ref({
  phone: '',
  fullName: '',
  nickName: '',
  password: '',
  avatar: 'https://via.placeholder.com/100'
})

const editUserForm = ref({
  phone: '',
  fullName: '',
  nickName: '',
  state: 1,
  avatar: 'https://via.placeholder.com/100'
})

const users = ref([])

// 从API获取用户数据
const fetchUsers = async () => {
  loading.value = true
  try {
    const data = await request.get('/user')
    if (data.success) {
      // 转换数据格式以适应前端展示
      users.value = data.data.map(user => ({
        id: user.id.toString(),
        nickName: user.nickName,
        fullName: user.fullName,
        name: user.nickName || user.fullName,
        phone: user.phone,
        status: user.state === 1 ? 'active' : 'disabled',
        statusText: user.state === 1 ? '正常' : '已禁用',
        registerTime: user.createTime.split('T')[0],
        avatar: user.icon || 'https://via.placeholder.com/40',
        state: user.state
      }))
    }
  } catch (error) {
    console.error('获取用户数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 页面加载时获取数据
onMounted(() => {
  fetchUsers()
})

const filteredUsers = computed(() => {
  if (!searchQuery.value) return users.value
  return users.value.filter(user => 
    user.name.includes(searchQuery.value) || 
    user.nickName?.includes(searchQuery.value) ||
    user.fullName?.includes(searchQuery.value) ||
    user.phone.includes(searchQuery.value) ||
    user.id.includes(searchQuery.value)
  )
})

const toggleUserStatus = async (user) => {
  if (confirm(`确定要${user.status === 'active' ? '禁用' : '启用'}用户 ${user.name} 吗？`)) {
    try {
      // 发送API请求更新状态
      const newState = user.state === 1 ? 0 : 1
      const data = await request.put('/user', {
        id: parseInt(user.id),
        state: newState
      })
      
      if (data.success) {
        // 更新本地数据
        user.state = newState
        user.status = newState === 1 ? 'active' : 'disabled'
        user.statusText = newState === 1 ? '正常' : '已禁用'
        alert('用户状态更新成功')
      } else {
        alert('更新失败: ' + (data.errorMsg || '未知错误'))
      }
    } catch (error) {
      console.error('更新用户状态失败:', error)
      alert('网络错误，请稍后重试')
    }
  }
}

const handleCreateUsers = () => {
  alert('批量创建功能待实现')
  showCreateModal.value = false
}

const handleAddUser = async () => {
  if (!newUser.value.phone || !newUser.value.fullName || !newUser.value.password) {
    alert('请填写完整的用户信息')
    return
  }
  
  // 验证手机号码格式
  const phoneRegex = /^1[3-9]\d{9}$/
  if (!phoneRegex.test(newUser.value.phone)) {
    alert('请输入正确的手机号码格式')
    return
  }
  
  // 验证密码格式
  const passwordRegex = /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,16}$/
  if (!passwordRegex.test(newUser.value.password)) {
    alert('密码必须包含字母和数字，长度在8-16位之间')
    return
  }
  
  try {
    // 发送API请求创建用户
    const data = await request.post('/user', {
      phone: newUser.value.phone,
      fullName: newUser.value.fullName,
      nickName: newUser.value.nickName,
      password: newUser.value.password,
      icon: newUser.value.avatar,
      state: 1 // 默认启用状态
    })
    
    if (data.success) {
      // 重新获取用户列表，确保数据最新
      await fetchUsers()
      showAddModal.value = false
      
      // 重置表单
      newUser.value = {
        phone: '',
        fullName: '',
        nickName: '',
        password: '',
        avatar: 'https://via.placeholder.com/100'
      }
      
      alert('用户添加成功')
    } else {
      alert('添加失败: ' + (data.errorMsg || '未知错误'))
    }
  } catch (error) {
    console.error('添加用户失败:', error)
    alert('网络错误，请稍后重试')
  }
}

const editUser = (user) => {
  currentEditUser.value = user
  editUserForm.value = {
    phone: user.phone,
    fullName: user.fullName || '',
    nickName: user.nickName || '',
    state: user.state,
    avatar: user.avatar
  }
  showEditModal.value = true
}

// 处理头像上传
const handleAvatarUpload = (event, type) => {
  const file = event.target.files[0]
  if (file) {
    // 验证文件类型
    const validTypes = ['image/jpeg', 'image/png', 'image/gif']
    if (!validTypes.includes(file.type)) {
      alert('请上传 JPG、PNG 或 GIF 格式的图片')
      return
    }
    
    // 验证文件大小（2MB 限制）
    if (file.size > 2 * 1024 * 1024) {
      alert('图片大小不能超过 2MB')
      return
    }
    
    // 读取文件并显示预览
    const reader = new FileReader()
    reader.onload = (e) => {
      if (type === 'new') {
        newUser.value.avatar = e.target.result
      } else if (type === 'edit') {
        editUserForm.value.avatar = e.target.result
      }
    }
    reader.readAsDataURL(file)
  }
}

const handleEditUser = async () => {
  if (!editUserForm.value.phone || !editUserForm.value.fullName) {
    alert('请填写完整的用户信息')
    return
  }
  
  if (currentEditUser.value) {
    try {
      // 发送API请求更新用户
      const data = await request.put('/user', {
        id: parseInt(currentEditUser.value.id),
        phone: editUserForm.value.phone,
        fullName: editUserForm.value.fullName,
        nickName: editUserForm.value.nickName,
        icon: editUserForm.value.avatar,
        state: editUserForm.value.state
      })
      
      if (data.success) {
        // 更新本地数据
        currentEditUser.value.phone = editUserForm.value.phone
        currentEditUser.value.fullName = editUserForm.value.fullName
        currentEditUser.value.nickName = editUserForm.value.nickName
        currentEditUser.value.name = editUserForm.value.nickName || editUserForm.value.fullName
        currentEditUser.value.state = editUserForm.value.state
        currentEditUser.value.status = editUserForm.value.state === 1 ? 'active' : 'disabled'
        currentEditUser.value.statusText = editUserForm.value.state === 1 ? '正常' : '已禁用'
        currentEditUser.value.avatar = editUserForm.value.avatar
        
        showEditModal.value = false
        currentEditUser.value = null
        
        alert('用户信息修改成功')
      } else {
        alert('更新失败: ' + (data.errorMsg || '未知错误'))
      }
    } catch (error) {
      console.error('更新用户信息失败:', error)
      alert('网络错误，请稍后重试')
    }
  }
}

// 全选/取消全选
const toggleSelectAll = () => {
  if (selectAll.value) {
    selectedUsers.value = users.value.map(user => user.id)
  } else {
    selectedUsers.value = []
  }
}



// 批量删除用户
const handleBatchDelete = async () => {
  if (selectedUsers.value.length === 0) {
    alert('请选择要删除的用户')
    return
  }
  
  if (confirm(`确定要删除选中的 ${selectedUsers.value.length} 个用户吗？`)) {
    try {
      // 发送API请求批量删除用户
      const data = await request.delete('/user/batch', {
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(selectedUsers.value)
      })
      
      if (data.success) {
        // 更新本地数据
        users.value = users.value.filter(user => !selectedUsers.value.includes(user.id))
        // 清空选中列表
        selectedUsers.value = []
        selectAll.value = false
        alert('批量删除成功')
      } else {
        alert('批量删除失败: ' + (data.errorMsg || '未知错误'))
      }
    } catch (error) {
      console.error('批量删除用户失败:', error)
      alert('网络错误，请稍后重试')
    }
  }
}
</script>

<style scoped>
.user-management {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.btn-group {
  display: flex;
  gap: 12px;
  align-items: center;
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(168, 181, 194, 0.4);
}

.btn-danger {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: linear-gradient(135deg, #FCA5A5 0%, #F87171 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-danger:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(252, 165, 165, 0.4);
}

.btn-danger:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.search-box {
  position: relative;
  width: 300px;
}

.search-box input {
  width: 100%;
  padding: 12px 40px 12px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: all 0.3s;
}

.search-box input:focus {
  border-color: #A8B5C2;
}

.search-icon {
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 18px;
  color: #a0aec0;
}



.table-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th {
  padding: 16px;
  text-align: left;
  background: #f8f9fa;
  color: #4a5568;
  font-weight: 600;
  font-size: 14px;
  border-bottom: 2px solid #e2e8f0;
}

.data-table td {
  padding: 16px;
  border-bottom: 1px solid #e2e8f0;
  font-size: 14px;
  color: #2d3748;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.user-avatar-sm {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.active {
  background: #D1FAE5;
  color: #6EE7B7;
}

.status-badge.disabled {
  background: #FEE2E2;
  color: #FCA5A5;
}

.action-btn {
  padding: 6px 12px;
  background: #E8EEF5;
  color: #6B7280;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  margin-right: 8px;
}

.action-btn:hover {
  background: #A8B5C2;
  color: white;
}

.action-btn.edit {
  background: #F3F4F6;
  color: #9CA3AF;
}

.action-btn.edit:hover {
  background: #9CA3AF;
  color: white;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
  color: #718096;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e2e8f0;
  border-top: 3px solid #A8B5C2;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 60px 0;
  color: #718096;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 24px;
}

.page-btn {
  padding: 8px 16px;
  background: white;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  color: #4a5568;
  cursor: pointer;
  transition: all 0.3s;
}

.page-btn:hover:not(:disabled) {
  background: #A8B5C2;
  color: white;
  border-color: #A8B5C2;
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-size: 14px;
  color: #718096;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #e2e8f0;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  color: #2d3748;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #a0aec0;
  transition: color 0.3s;
}

.close-btn:hover {
  color: #4a5568;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
}

.file-input {
  width: 100%;
  padding: 10px;
  border: 2px dashed #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
}

.form-input {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: all 0.3s;
}

.form-input:focus {
  border-color: #A8B5C2;
}

.form-select {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  transition: all 0.3s;
}

.form-select:focus {
  border-color: #A8B5C2;
}

.form-hint {
  font-size: 12px;
  color: #a0aec0;
  margin: 5px 0 0 0;
}

/* 头像上传样式 */
.avatar-upload {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.avatar-preview {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  overflow: hidden;
  border: 2px solid #e2e8f0;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
}

.avatar-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-input {
  width: 100%;
  padding: 8px;
  border: 2px dashed #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s;
}

.avatar-input:hover {
  border-color: #A8B5C2;
  background: #f8f9fa;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 20px 24px;
  border-top: 1px solid #e2e8f0;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f3f4f6;
  color: #4a5568;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-secondary:hover {
  background: #e5e7eb;
}
</style>
