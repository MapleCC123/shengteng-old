<template>
  <div class="role-management">
    <div class="action-bar">
      <button class="btn-primary" @click="showCreateModal = true">
        <span>➕</span>
        <span>新建角色</span>
      </button>
    </div>
    
    <div class="roles-grid">
      <div class="role-card" v-for="role in roles" :key="role.id">
        <div class="role-header" :style="{ background: role.color }">
          <div class="role-icon">{{ role.icon }}</div>
          <div class="role-info">
            <h3 class="role-name">{{ role.name }}</h3>
            <p class="role-users">{{ role.userCount }}人</p>
          </div>
        </div>
        
        <div class="role-body">
          <div class="permissions-section">
            <h4 class="section-title">权限配置</h4>
            <div class="permissions-list">
              <div class="permission-item" v-for="permission in role.permissions" :key="permission">
                <span class="permission-icon">✓</span>
                <span class="permission-text">{{ permission }}</span>
              </div>
            </div>
          </div>
          
          <div class="role-actions">
            <button class="btn-edit" @click="editRole(role)">编辑权限</button>
            <button class="btn-users" @click="viewUsers(role)">查看用户</button>
          </div>
        </div>
      </div>
    </div>
    
    <div class="modal" v-if="showCreateModal" @click.self="showCreateModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ editingRole ? '编辑角色' : '新建角色' }}</h3>
          <button class="close-btn" @click="showCreateModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>角色名称</label>
            <input type="text" class="form-input" placeholder="请输入角色名称" v-model="roleForm.name">
          </div>
          <div class="form-group">
            <label>角色描述</label>
            <textarea class="form-textarea" rows="3" placeholder="请输入角色描述" v-model="roleForm.description"></textarea>
          </div>
          <div class="form-group">
            <label>权限配置</label>
            <div class="permission-checkboxes">
              <label class="checkbox-item" v-for="perm in allPermissions" :key="perm">
                <input type="checkbox" :value="perm" v-model="roleForm.permissions">
                <span>{{ perm }}</span>
              </label>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showCreateModal = false">取消</button>
          <button class="btn-primary" @click="saveRole">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const showCreateModal = ref(false)
const editingRole = ref(null)

const roleForm = ref({
  name: '',
  description: '',
  permissions: []
})

const allPermissions = [
  '用户管理',
  '设备管理',
  '告警处理',
  '内容管理',
  '活动管理',
  'API管理',
  '角色管理',
  '日志查看',
  '系统配置',
  '数据导出'
]

const roles = ref([
  {
    id: 1,
    name: '超级管理员',
    icon: '👑',
    color: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)',
    userCount: 3,
    permissions: [
      '用户管理',
      '设备管理',
      '告警处理',
      '内容管理',
      '活动管理',
      'API管理',
      '角色管理',
      '日志查看',
      '系统配置',
      '数据导出'
    ]
  },
  {
    id: 2,
    name: '客服专员',
    icon: '🎧',
    color: 'linear-gradient(135deg, #FECACA 0%, #FEE2E2 100%)',
    userCount: 12,
    permissions: [
      '用户管理',
      '告警处理',
      '内容管理',
      '活动管理'
    ]
  },
  {
    id: 3,
    name: '运维工程师',
    icon: '🔧',
    color: 'linear-gradient(135deg, #BFDBFE 0%, #DBEAFE 100%)',
    userCount: 5,
    permissions: [
      '设备管理',
      '告警处理',
      'API管理',
      '日志查看',
      '系统配置'
    ]
  },
  {
    id: 4,
    name: '内容运营',
    icon: '📝',
    color: 'linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%)',
    userCount: 8,
    permissions: [
      '内容管理',
      '活动管理',
      '数据导出'
    ]
  },
])

const editRole = (role) => {
  editingRole.value = role
  roleForm.value = {
    name: role.name,
    description: '',
    permissions: [...role.permissions]
  }
  showCreateModal.value = true
}

const viewUsers = (role) => {
  alert(`查看角色"${role.name}"的用户列表`)
}

const saveRole = () => {
  alert('角色保存成功')
  showCreateModal.value = false
  editingRole.value = null
}
</script>

<style scoped>
.role-management {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.action-bar {
  margin-bottom: 24px;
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

.roles-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 24px;
}

.role-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.role-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.role-header {
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  color: white;
}

.role-icon {
  width: 64px;
  height: 64px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  flex-shrink: 0;
}

.role-info {
  flex: 1;
}

.role-name {
  margin: 0 0 4px 0;
  font-size: 20px;
  font-weight: 700;
}

.role-users {
  margin: 0;
  font-size: 14px;
  opacity: 0.9;
}

.role-body {
  padding: 20px;
}

.permissions-section {
  margin-bottom: 20px;
}

.section-title {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
  margin-bottom: 12px;
}

.permissions-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.permission-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #f8f9fa;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
}

.permission-icon {
  color: #6EE7B7;
  font-weight: 700;
}

.permission-text {
  flex: 1;
}

.role-actions {
  display: flex;
  gap: 12px;
}

.btn-edit, .btn-users {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-edit {
  background: #E8EEF5;
  color: #6B7280;
}

.btn-edit:hover {
  background: #A8B5C2;
  color: white;
}

.btn-users {
  background: #F3F4F6;
  color: #9CA3AF;
}

.btn-users:hover {
  background: #9CA3AF;
  color: white;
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
  max-width: 600px;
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

.form-input {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
}

.form-input:focus {
  border-color: #A8B5C2;
}

.form-textarea {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  resize: vertical;
  font-family: inherit;
}

.permission-checkboxes {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}

.checkbox-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: #F8F9FA;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
}

.checkbox-item:hover {
  background: #E8EEF5;
}

.checkbox-item input[type="checkbox"] {
  width: 16px;
  height: 16px;
  cursor: pointer;
}

.checkbox-item span {
  font-size: 14px;
  color: #4a5568;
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
