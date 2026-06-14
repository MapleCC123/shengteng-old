<template>
  <div class="alert-center">
    <div class="stats-grid">
      <div class="stat-card critical" :class="{ active: filterLevel === 'critical' }" @click="filterByLevel('critical')">
        <div class="stat-icon">🚨</div>
        <div class="stat-info">
          <div class="stat-value">{{ alertStats.critical }}</div>
          <div class="stat-label">紧急告警</div>
        </div>
      </div>
      <div class="stat-card warning" :class="{ active: filterLevel === 'warning' }" @click="filterByLevel('warning')">
        <div class="stat-icon">⚠️</div>
        <div class="stat-info">
          <div class="stat-value">{{ alertStats.warning }}</div>
          <div class="stat-label">警告告警</div>
        </div>
      </div>
      <div class="stat-card info" :class="{ active: filterLevel === 'info' }" @click="filterByLevel('info')">
        <div class="stat-icon">ℹ️</div>
        <div class="stat-info">
          <div class="stat-value">{{ alertStats.info }}</div>
          <div class="stat-label">提示告警</div>
        </div>
      </div>
      <div class="stat-card resolved" :class="{ active: filterStatus === 'resolved' }" @click="filterByStatus('resolved')">
        <div class="stat-icon">✅</div>
        <div class="stat-info">
          <div class="stat-value">{{ alertStats.resolved }}</div>
          <div class="stat-label">已处理</div>
        </div>
      </div>
    </div>
    
    <div class="filter-bar">
      <div class="filter-group">
        <label>告警级别</label>
        <select class="filter-select" v-model="filterLevel">
          <option value="">全部</option>
          <option value="critical">紧急</option>
          <option value="warning">警告</option>
          <option value="info">提示</option>
        </select>
      </div>
      <div class="filter-group">
        <label>处理状态</label>
        <select class="filter-select" v-model="filterStatus">
          <option value="">全部</option>
          <option value="pending">待处理</option>
          <option value="processing">处理中</option>
          <option value="resolved">已处理</option>
        </select>
      </div>
      <div class="filter-group">
        <label>告警类型</label>
        <select class="filter-select" v-model="filterType">
          <option value="">全部</option>
          <option value="health">健康异常</option>
          <option value="safety">安全告警</option>
          <option value="device">设备故障</option>
        </select>
      </div>
    </div>
    
    <div class="alerts-list">
      <div class="alert-item" v-for="alert in filteredAlerts" :key="alert.id" :class="alert.level">
        <div class="alert-header">
          <div class="alert-title">
            <span class="alert-badge">{{ alert.levelText }}</span>
            <span class="alert-type">{{ alert.typeText }}</span>
            <span class="alert-id">#{{ alert.id }}</span>
          </div>
          <div class="alert-time">{{ alert.time }}</div>
        </div>
        <div class="alert-body">
          <div class="alert-content">
            <div class="user-info">
              <img :src="alert.userAvatar" alt="Avatar" class="user-avatar">
              <div>
                <div class="user-name">{{ alert.userName }}</div>
                <div class="user-detail">{{ alert.userDetail }}</div>
              </div>
            </div>
            <div class="alert-message">{{ alert.message }}</div>
          </div>
          <div class="alert-actions">
            <button class="btn-view" @click="viewAlert(alert)">查看详情</button>
            <button class="btn-assign" @click="assignAlert(alert)" v-if="alert.status === 'pending'">指派处理</button>
            <button class="btn-resolve" @click="resolveAlert(alert)" v-if="alert.status !== 'resolved'">标记已处理</button>
          </div>
        </div>
      </div>
    </div>
    
    <div class="pagination">
      <button class="page-btn" :disabled="currentPage === 1">上一页</button>
      <span class="page-info">第 {{ currentPage }} 页，共 {{ totalPages }} 页</span>
      <button class="page-btn" :disabled="currentPage === totalPages">下一页</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const filterLevel = ref('')
const filterStatus = ref('')
const filterType = ref('')
const currentPage = ref(1)
const totalPages = ref(3)

const alerts = ref([
  {
    id: 'A001',
    level: 'critical',
    levelText: '紧急',
    type: 'safety',
    typeText: '安全告警',
    status: 'pending',
    statusText: '待处理',
    time: '2025-01-15 10:30',
    userName: '张奶奶',
    userDetail: '78岁 | 高级陪伴版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '检测到跌倒事件，已自动触发紧急呼叫'
  },
  {
    id: 'A002',
    level: 'warning',
    type: 'health',
    typeText: '健康异常',
    status: 'processing',
    statusText: '处理中',
    time: '2025-01-15 10:15',
    userName: '李爷爷',
    userDetail: '82岁 | 基础监控版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '心率异常升高（120次/分钟），持续超过10分钟'
  },
  {
    id: 'A003',
    level: 'info',
    type: 'device',
    typeText: '设备故障',
    status: 'resolved',
    statusText: '已处理',
    time: '2025-01-15 09:45',
    userName: '王奶奶',
    userDetail: '75岁 | 高级陪伴版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '智能手环电量低于10%，建议及时充电'
  },
  {
    id: 'A004',
    level: 'critical',
    type: 'health',
    typeText: '健康异常',
    status: 'pending',
    statusText: '待处理',
    time: '2025-01-15 09:30',
    userName: '赵爷爷',
    userDetail: '80岁 | 尊享定制版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '血压异常（收缩压180mmHg），需要立即关注'
  },
  {
    id: 'A005',
    level: 'warning',
    type: 'safety',
    typeText: '安全告警',
    status: 'pending',
    statusText: '待处理',
    time: '2025-01-15 09:00',
    userName: '孙奶奶',
    userDetail: '76岁 | 高级陪伴版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '长时间未活动（超过12小时），建议主动联系'
  },
  {
    id: 'A006',
    level: 'info',
    type: 'device',
    typeText: '设备故障',
    status: 'processing',
    statusText: '处理中',
    time: '2025-01-15 08:45',
    userName: '周爷爷',
    userDetail: '79岁 | 基础监控版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '智能手环连接不稳定，信号时断时续'
  },
  {
    id: 'A007',
    level: 'critical',
    type: 'safety',
    typeText: '安全告警',
    status: 'resolved',
    statusText: '已处理',
    time: '2025-01-15 08:30',
    userName: '吴奶奶',
    userDetail: '81岁 | 尊享定制版',
    userAvatar: 'https://via.placeholder.com/40',
    message: '检测到跌倒事件，已自动触发紧急呼叫'
  },
])

const alertStats = computed(() => {
  return {
    critical: alerts.value.filter(a => a.level === 'critical').length,
    warning: alerts.value.filter(a => a.level === 'warning').length,
    info: alerts.value.filter(a => a.level === 'info').length,
    resolved: alerts.value.filter(a => a.status === 'resolved').length
  }
})

const filteredAlerts = computed(() => {
  let result = alerts.value
  if (filterLevel.value) {
    result = result.filter(a => a.level === filterLevel.value)
  }
  if (filterStatus.value) {
    result = result.filter(a => a.status === filterStatus.value)
  }
  if (filterType.value) {
    result = result.filter(a => a.type === filterType.value)
  }
  return result
})

const filterByLevel = (level) => {
  if (filterLevel.value === level) {
    filterLevel.value = ''
  } else {
    filterLevel.value = level
    filterStatus.value = ''
  }
}

const filterByStatus = (status) => {
  if (filterStatus.value === status) {
    filterStatus.value = ''
  } else {
    filterStatus.value = status
    filterLevel.value = ''
  }
}

const viewAlert = (alert) => {
  alert(`查看告警详情：${alert.id}`)
}

const assignAlert = (alert) => {
  const staff = prompt('请输入要指派的工作人员姓名：')
  if (staff) {
    alert.status = 'processing'
    alert.statusText = '处理中'
    alert(`已指派 ${staff} 处理告警 ${alert.id}`)
  }
}

const resolveAlert = (alert) => {
  if (confirm(`确定标记告警 ${alert.id} 为已处理吗？`)) {
    alert.status = 'resolved'
    alert.statusText = '已处理'
  }
}
</script>

<style scoped>
.alert-center {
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
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

.stat-card.active {
  box-shadow: 0 0 0 4px rgba(0, 0, 0, 0.2);
  transform: scale(1.05);
}

.stat-card.critical {
  background: linear-gradient(135deg, #FEE2E2 0%, #FECACA 100%);
  color: #374151;
}

.stat-card.warning {
  background: linear-gradient(135deg, #FEF3C7 0%, #FDE68A 100%);
  color: #374151;
}

.stat-card.info {
  background: linear-gradient(135deg, #DBEAFE 0%, #BFDBFE 100%);
  color: #374151;
}

.stat-card.resolved {
  background: linear-gradient(135deg, #D1FAE5 0%, #A7F3D0 100%);
  color: #374151;
}

.stat-icon {
  font-size: 32px;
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

.filter-bar {
  display: flex;
  gap: 20px;
  margin-bottom: 24px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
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

.filter-select {
  padding: 8px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
  outline: none;
  cursor: pointer;
}

.alerts-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 24px;
}

.alert-item {
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.alert-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.alert-item.critical {
  border-color: #FCA5A5;
  background: #FEF2F2;
}

.alert-item.warning {
  border-color: #FCD34D;
  background: #FFFBEB;
}

.alert-item.info {
  border-color: #93C5FD;
  background: #EFF6FF;
}

.alert-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.alert-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.alert-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 700;
  color: white;
}

.alert-item.critical .alert-badge {
  background: #FCA5A5;
}

.alert-item.warning .alert-badge {
  background: #FCD34D;
}

.alert-item.info .alert-badge {
  background: #93C5FD;
}

.alert-type {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
}

.alert-id {
  font-size: 12px;
  color: #a0aec0;
}

.alert-time {
  font-size: 13px;
  color: #718096;
}

.alert-body {
  padding: 20px;
}

.alert-content {
  margin-bottom: 16px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.user-avatar {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  object-fit: cover;
}

.user-name {
  font-size: 16px;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 4px;
}

.user-detail {
  font-size: 13px;
  color: #718096;
}

.alert-message {
  padding: 12px;
  background: white;
  border-radius: 8px;
  font-size: 14px;
  color: #4a5568;
  line-height: 1.6;
}

.alert-actions {
  display: flex;
  gap: 12px;
}

.btn-view, .btn-assign, .btn-resolve {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-view {
  background: #E8EEF5;
  color: #6B7280;
}

.btn-view:hover {
  background: #A8B5C2;
  color: white;
}

.btn-assign {
  background: #FEF3C7;
  color: #D97706;
}

.btn-assign:hover {
  background: #FCD34D;
  color: #374151;
}

.btn-resolve {
  background: #D1FAE5;
  color: #6EE7B7;
}

.btn-resolve:hover {
  background: #6EE7B7;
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
</style>
