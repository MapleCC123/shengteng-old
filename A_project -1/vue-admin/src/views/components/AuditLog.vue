<template>
  <div class="audit-log">
    <div class="filter-bar">
      <div class="filter-group">
        <label>操作类型</label>
        <select class="filter-select" v-model="filterType">
          <option value="">全部</option>
          <option value="login">登录</option>
          <option value="create">创建</option>
          <option value="update">更新</option>
          <option value="delete">删除</option>
          <option value="export">导出</option>
        </select>
      </div>
      <div class="filter-group">
        <label>操作人员</label>
        <input type="text" class="filter-input" placeholder="输入用户名" v-model="filterUser">
      </div>
      <div class="filter-group">
        <label>时间范围</label>
        <select class="filter-select" v-model="filterTime">
          <option value="">全部</option>
          <option value="today">今天</option>
          <option value="week">最近7天</option>
          <option value="month">最近30天</option>
        </select>
      </div>
      <button class="btn-export" @click="exportLogs">
        <span>📥</span>
        <span>导出日志</span>
      </button>
    </div>
    
    <div class="log-table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th>时间</th>
            <th>操作人员</th>
            <th>操作类型</th>
            <th>操作内容</th>
            <th>IP地址</th>
            <th>状态</th>
            <th>详情</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="log in filteredLogs" :key="log.id">
            <td>{{ log.time }}</td>
            <td>{{ log.user }}</td>
            <td>
              <span class="type-badge" :class="log.type">{{ log.typeText }}</span>
            </td>
            <td>{{ log.content }}</td>
            <td>{{ log.ip }}</td>
            <td>
              <span class="status-badge" :class="log.status">{{ log.statusText }}</span>
            </td>
            <td>
              <button class="btn-view" @click="viewLogDetail(log)">查看</button>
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
    
    <div class="modal" v-if="showDetailModal" @click.self="showDetailModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>日志详情</h3>
          <button class="close-btn" @click="showDetailModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="detail-grid">
            <div class="detail-item">
              <span class="detail-label">操作时间</span>
              <span class="detail-value">{{ selectedLog?.time }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">操作人员</span>
              <span class="detail-value">{{ selectedLog?.user }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">操作类型</span>
              <span class="detail-value">{{ selectedLog?.typeText }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">IP地址</span>
              <span class="detail-value">{{ selectedLog?.ip }}</span>
            </div>
            <div class="detail-item full-width">
              <span class="detail-label">操作内容</span>
              <span class="detail-value">{{ selectedLog?.content }}</span>
            </div>
            <div class="detail-item full-width">
              <span class="detail-label">操作结果</span>
              <span class="detail-value" :class="selectedLog?.status">{{ selectedLog?.statusText }}</span>
            </div>
            <div class="detail-item full-width">
              <span class="detail-label">详细信息</span>
              <pre class="detail-json">{{ selectedLog?.detail }}</pre>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const filterType = ref('')
const filterUser = ref('')
const filterTime = ref('')
const currentPage = ref(1)
const totalPages = ref(5)
const showDetailModal = ref(false)
const selectedLog = ref(null)

const logs = ref([
  {
    id: 1,
    time: '2025-01-15 10:30:15',
    user: 'admin',
    type: 'login',
    typeText: '登录',
    content: '用户登录系统',
    ip: '192.168.1.100',
    status: 'success',
    statusText: '成功',
    detail: '{"user": "admin", "method": "password", "device": "Chrome/Windows"}'
  },
  {
    id: 2,
    time: '2025-01-15 10:28:42',
    user: 'kefu01',
    type: 'update',
    typeText: '更新',
    content: '更新用户信息：张奶奶',
    ip: '192.168.1.101',
    status: 'success',
    statusText: '成功',
    detail: '{"userId": "U001", "fields": ["phone", "address"]}'
  },
  {
    id: 3,
    time: '2025-01-15 10:15:33',
    user: 'admin',
    type: 'delete',
    typeText: '删除',
    content: '删除内容：经典老歌合集',
    ip: '192.168.1.100',
    status: 'success',
    statusText: '成功',
    detail: '{"contentId": 123, "contentType": "music"}'
  },
  {
    id: 4,
    time: '2025-01-15 10:10:20',
    user: 'kefu02',
    type: 'create',
    typeText: '创建',
    content: '创建活动：春季健康讲座',
    ip: '192.168.1.102',
    status: 'success',
    statusText: '成功',
    detail: '{"activityId": 456, "title": "春季健康讲座", "type": "offline"}'
  },
  {
    id: 5,
    time: '2025-01-15 09:58:15',
    user: 'yunwei01',
    type: 'export',
    typeText: '导出',
    content: '导出用户数据',
    ip: '192.168.1.103',
    status: 'success',
    statusText: '成功',
    detail: '{"exportType": "user", "recordCount": 1234, "format": "xlsx"}'
  },
  {
    id: 6,
    time: '2025-01-15 09:45:00',
    user: 'kefu01',
    type: 'update',
    typeText: '更新',
    content: '更新设备状态：D001',
    ip: '192.168.1.101',
    status: 'failed',
    statusText: '失败',
    detail: '{"error": "权限不足", "deviceId": "D001", "requiredPermission": "device:manage"}'
  },
])

const filteredLogs = computed(() => {
  let result = logs.value
  if (filterType.value) {
    result = result.filter(log => log.type === filterType.value)
  }
  if (filterUser.value) {
    result = result.filter(log => log.user.includes(filterUser.value))
  }
  return result
})

const viewLogDetail = (log) => {
  selectedLog.value = log
  showDetailModal.value = true
}

const exportLogs = () => {
  alert('日志导出功能待实现')
}
</script>

<style scoped>
.audit-log {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.filter-bar {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  align-items: flex-end;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-group label {
  font-size: 13px;
  color: #4a5568;
  font-weight: 600;
}

.filter-select, .filter-input {
  padding: 8px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
  outline: none;
}

.filter-input {
  width: 150px;
}

.btn-export {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-export:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(168, 181, 194, 0.4);
}

.log-table-container {
  overflow-x: auto;
  margin-bottom: 24px;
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
  white-space: nowrap;
}

.data-table td {
  padding: 16px;
  border-bottom: 1px solid #e2e8f0;
  font-size: 14px;
  color: #2d3748;
}

.type-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.type-badge.login {
  background: #E8EEF5;
  color: #6B7280;
}

.type-badge.create {
  background: #D1FAE5;
  color: #6EE7B7;
}

.type-badge.update {
  background: #FEF3C7;
  color: #FCD34D;
}

.type-badge.delete {
  background: #FEE2E2;
  color: #FCA5A5;
}

.type-badge.export {
  background: #F3E8FF;
  color: #C4B5FD;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.success {
  background: #D1FAE5;
  color: #6EE7B7;
}

.status-badge.failed {
  background: #FEE2E2;
  color: #FCA5A5;
}

.btn-view {
  padding: 6px 12px;
  background: #E8EEF5;
  color: #6B7280;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-view:hover {
  background: #A8B5C2;
  color: white;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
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

.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.detail-item.full-width {
  grid-column: 1 / -1;
}

.detail-label {
  font-size: 13px;
  color: #a0aec0;
}

.detail-value {
  font-size: 14px;
  color: #2d3748;
  font-weight: 600;
}

.detail-value.success {
  color: #10b981;
}

.detail-value.failed {
  color: #ef4444;
}

.detail-json {
  background: #f8f9fa;
  padding: 12px;
  border-radius: 6px;
  font-size: 13px;
  color: #4a5568;
  overflow-x: auto;
  margin: 0;
}
</style>
