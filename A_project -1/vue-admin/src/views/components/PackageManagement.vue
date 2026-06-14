<template>
  <div class="package-management">
    <div class="action-bar">
      <button class="btn-primary" @click="showCreateModal = true">
        <span>➕</span>
        <span>新建套餐</span>
      </button>
    </div>
    
    <div class="packages-grid">
      <div class="package-card" v-for="pkg in packages" :key="pkg.id">
        <div class="package-header" :style="{ background: pkg.gradient }">
          <div class="package-name">{{ pkg.name }}</div>
          <div class="package-price">¥{{ pkg.price }}/月</div>
        </div>
        <div class="package-body">
          <div class="package-features">
            <div class="feature-item" v-for="feature in pkg.features" :key="feature">
              <span class="check-icon">✓</span>
              <span>{{ feature }}</span>
            </div>
          </div>
          <div class="package-stats">
            <div class="stat-item">
              <span class="stat-label">用户数</span>
              <span class="stat-value">{{ pkg.users }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">状态</span>
              <span class="stat-value" :class="pkg.status">{{ pkg.statusText }}</span>
            </div>
          </div>
          <div class="package-actions">
            <button class="btn-edit" @click="editPackage(pkg)">编辑</button>
            <button class="btn-toggle" @click="togglePackage(pkg)">
              {{ pkg.status === 'active' ? '停用' : '启用' }}
            </button>
          </div>
        </div>
      </div>
    </div>
    
    <div class="modal" v-if="showCreateModal" @click.self="showCreateModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ editingPackage ? '编辑套餐' : '新建套餐' }}</h3>
          <button class="close-btn" @click="showCreateModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>套餐名称</label>
            <input type="text" class="form-input" placeholder="请输入套餐名称" v-model="packageForm.name">
          </div>
          <div class="form-group">
            <label>价格（元/月）</label>
            <input type="number" class="form-input" placeholder="请输入价格" v-model="packageForm.price">
          </div>
          <div class="form-group">
            <label>套餐功能（每行一个）</label>
            <textarea class="form-textarea" rows="5" placeholder="请输入套餐功能" v-model="packageForm.features"></textarea>
          </div>
          <div class="form-group">
            <label>主题颜色</label>
            <div class="color-options">
              <div class="color-option" 
                   v-for="color in colorOptions" 
                   :key="color.value"
                   :style="{ background: color.gradient }"
                   :class="{ active: packageForm.gradient === color.gradient }"
                   @click="packageForm.gradient = color.gradient">
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showCreateModal = false">取消</button>
          <button class="btn-primary" @click="savePackage">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const showCreateModal = ref(false)
const editingPackage = ref(null)

const packageForm = ref({
  name: '',
  price: '',
  features: '',
  gradient: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)'
})

const colorOptions = [
  { gradient: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)' },
  { gradient: 'linear-gradient(135deg, #FECACA 0%, #FEE2E2 100%)' },
  { gradient: 'linear-gradient(135deg, #BFDBFE 0%, #DBEAFE 100%)' },
  { gradient: 'linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%)' },
  { gradient: 'linear-gradient(135deg, #FDE68A 0%, #FEF3C7 100%)' },
]

const packages = ref([
  {
    id: 1,
    name: '基础监控版',
    price: 99,
    gradient: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)',
    features: ['24小时健康监测', '紧急呼叫服务', '子女远程查看', '基础数据统计'],
    users: 523,
    status: 'active',
    statusText: '已启用'
  },
  {
    id: 2,
    name: '高级陪伴版',
    price: 199,
    gradient: 'linear-gradient(135deg, #FECACA 0%, #FEE2E2 100%)',
    features: ['24小时健康监测', '紧急呼叫服务', '子女远程查看', '基础数据统计', '智能语音助手', '在线娱乐内容', '健康咨询'],
    users: 456,
    status: 'active',
    statusText: '已启用'
  },
  {
    id: 3,
    name: '尊享定制版',
    price: 399,
    gradient: 'linear-gradient(135deg, #BFDBFE 0%, #DBEAFE 100%)',
    features: ['24小时健康监测', '紧急呼叫服务', '子女远程查看', '基础数据统计', '智能语音助手', '在线娱乐内容', '健康咨询', '专属健康顾问', '上门服务', '定制化服务'],
    users: 255,
    status: 'active',
    statusText: '已启用'
  },
])

const editPackage = (pkg) => {
  editingPackage.value = pkg
  packageForm.value = {
    name: pkg.name,
    price: pkg.price,
    features: pkg.features.join('\n'),
    gradient: pkg.gradient
  }
  showCreateModal.value = true
}

const togglePackage = (pkg) => {
  if (confirm(`确定要${pkg.status === 'active' ? '停用' : '启用'}套餐 ${pkg.name} 吗？`)) {
    pkg.status = pkg.status === 'active' ? 'inactive' : 'active'
    pkg.statusText = pkg.status === 'active' ? '已启用' : '已停用'
  }
}

const savePackage = () => {
  alert('套餐保存成功')
  showCreateModal.value = false
  editingPackage.value = null
}
</script>

<style scoped>
.package-management {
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

.packages-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
}

.package-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.package-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.package-header {
  padding: 24px;
  color: white;
}

.package-name {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 8px;
}

.package-price {
  font-size: 28px;
  font-weight: 700;
}

.package-body {
  padding: 24px;
}

.package-features {
  margin-bottom: 20px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  color: #4a5568;
  font-size: 14px;
}

.check-icon {
  color: #6EE7B7;
  font-weight: 700;
}

.package-stats {
  display: flex;
  justify-content: space-between;
  padding: 16px 0;
  border-top: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
  margin-bottom: 16px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.stat-label {
  font-size: 12px;
  color: #a0aec0;
}

.stat-value {
  font-size: 16px;
  font-weight: 600;
  color: #2d3748;
}

.stat-value.active {
  color: #10b981;
}

.stat-value.inactive {
  color: #ef4444;
}

.package-actions {
  display: flex;
  gap: 12px;
}

.btn-edit, .btn-toggle {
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
  background: #e0e7ff;
  color: #667eea;
}

.btn-edit:hover {
  background: #667eea;
  color: white;
}

.btn-toggle {
  background: #f3f4f6;
  color: #4a5568;
}

.btn-toggle:hover {
  background: #e5e7eb;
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

.form-input {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
}

.form-input:focus {
  border-color: #667eea;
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

.color-options {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.color-option {
  width: 50px;
  height: 50px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  border: 3px solid transparent;
}

.color-option:hover {
  transform: scale(1.1);
}

.color-option.active {
  border-color: #667eea;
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
