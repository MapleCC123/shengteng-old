<template>
  <div class="device-management">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">📱</div>
        <div class="stat-info">
          <div class="stat-value">1,234</div>
          <div class="stat-label">设备总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon online">🟢</div>
        <div class="stat-info">
          <div class="stat-value">1,180</div>
          <div class="stat-label">在线设备</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon offline">🔴</div>
        <div class="stat-info">
          <div class="stat-value">54</div>
          <div class="stat-label">离线设备</div>
        </div>
      </div>

    </div>
    
    <div class="action-bar">
      <div class="search-box">
        <input type="text" placeholder="搜索设备..." v-model="searchQuery">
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
            <th>设备编号</th>
            <th>设备名称</th>
            <th>关联用户</th>
            <th>状态</th>
            <th>激活时间</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="device in filteredDevices" :key="device.id">
            <td>{{ device.deviceNo }}</td>
            <td>{{ device.deviceName }}</td>
            <td>{{ device.userName }}</td>
            <td>
              <span class="status-badge" :class="device.status">{{ device.statusText }}</span>
            </td>
            <td>{{ device.createTime }}</td>
            <td>
              <button class="action-btn" @click="viewDevice(device)">查看</button>
              <button class="action-btn edit" @click="maintainDevice(device)">编辑</button>
            </td>
          </tr>
          <tr v-if="filteredDevices.length === 0">
            <td colspan="6" class="empty-state">
              <p>暂无设备数据</p>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import request from '../../utils/request'

const searchQuery = ref('')
const loading = ref(false)

const devices = ref([])

// 从API获取设备数据
const fetchDevices = async () => {
  loading.value = true
  try {
    const data = await request.get('/device')
    if (data.success) {
      // 转换数据格式以适应前端展示
      devices.value = data.data.map(device => ({
        id: device.id.toString(),
        deviceNo: device.deviceNo,
        deviceName: device.deviceName,
        userName: device.userName,
        createTime: device.createTime.split('T')[0],
        updateTime: device.updateTime.split('T')[0],
        state: device.state,
        status: device.state === 1 ? 'normal' : device.state === 2 ? 'abnormal' : 'shutdown',
        statusText: device.state === 1 ? '正常' : device.state === 2 ? '异常' : '关机'
      }))
    }
  } catch (error) {
    console.error('获取设备数据失败:', error)
  } finally {
    loading.value = false
  }
}

// 页面加载时获取数据
onMounted(() => {
  fetchDevices()
})

const filteredDevices = computed(() => {
  if (!searchQuery.value) return devices.value
  return devices.value.filter(device => 
    device.deviceNo.includes(searchQuery.value) || 
    device.deviceName.includes(searchQuery.value) ||
    device.userName.includes(searchQuery.value)
  )
})

const viewDevice = (device) => {
  alert(`查看设备详情：${device.deviceNo}`)
}

const maintainDevice = (device) => {
  alert(`远程维护设备：${device.deviceNo}`)
}


</script>

<style scoped>
.device-management {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: linear-gradient(135deg, #E8EEF5 0%, #F3F4F6 100%);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  color: #374151;
}

.stat-icon {
  font-size: 32px;
}

.stat-icon.online {
  font-size: 28px;
}

.stat-icon.offline {
  font-size: 28px;
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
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

.status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.normal {
  background: #D1FAE5;
  color: #6EE7B7;
}

.status-badge.abnormal {
  background: #FEF3C7;
  color: #FBBF24;
}

.status-badge.shutdown {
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

.form-select {
  width: 100%;
  padding: 10px;
  border: 2px solid #e2e8f0;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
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
