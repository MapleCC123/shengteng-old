<template>
  <div class="system-monitor">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">🖥️</div>
        <div class="stat-info">
          <div class="stat-value">正常</div>
          <div class="stat-label">服务器状态</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">🌐</div>
        <div class="stat-info">
          <div class="stat-value">99.9%</div>
          <div class="stat-label">网络可用性</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">💾</div>
        <div class="stat-info">
          <div class="stat-value">67%</div>
          <div class="stat-label">数据库使用</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">⚡</div>
        <div class="stat-info">
          <div class="stat-value">正常</div>
          <div class="stat-label">系统运行</div>
        </div>
      </div>
    </div>
    
    <div class="monitor-grid">
      <div class="monitor-card">
        <div class="card-header">
          <h3>服务器资源</h3>
          <span class="status-badge online">运行中</span>
        </div>
        <div class="monitor-content">
          <div class="resource-item">
            <div class="resource-header">
              <span class="resource-label">CPU使用率</span>
              <span class="resource-value">45%</span>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" style="width: 45%;"></div>
            </div>
          </div>
          
          <div class="resource-item">
            <div class="resource-header">
              <span class="resource-label">内存使用率</span>
              <span class="resource-value">62%</span>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" style="width: 62%;"></div>
            </div>
          </div>
          
          <div class="resource-item">
            <div class="resource-header">
              <span class="resource-label">磁盘使用率</span>
              <span class="resource-value">67%</span>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" style="width: 67%;"></div>
            </div>
          </div>
          
          <div class="resource-item">
            <div class="resource-header">
              <span class="resource-label">网络带宽</span>
              <span class="resource-value">234 Mbps</span>
            </div>
            <div class="progress-bar">
              <div class="progress-fill" style="width: 78%;"></div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="monitor-card">
        <div class="card-header">
          <h3>数据库状态</h3>
          <span class="status-badge online">正常</span>
        </div>
        <div class="monitor-content">
          <div class="db-info">
            <div class="db-item">
              <span class="db-label">数据库类型</span>
              <span class="db-value">MySQL 8.0</span>
            </div>
            <div class="db-item">
              <span class="db-label">连接数</span>
              <span class="db-value">156/500</span>
            </div>
            <div class="db-item">
              <span class="db-label">查询响应时间</span>
              <span class="db-value">12ms</span>
            </div>
            <div class="db-item">
              <span class="db-label">慢查询数</span>
              <span class="db-value">3</span>
            </div>
            <div class="db-item">
              <span class="db-label">最后备份</span>
              <span class="db-value">2025-01-15 02:00</span>
            </div>
            <div class="db-item">
              <span class="db-label">备份状态</span>
              <span class="db-value success">成功</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="monitor-card">
        <div class="card-header">
          <h3>系统日志</h3>
          <button class="btn-refresh" @click="refreshLogs">刷新</button>
        </div>
        <div class="monitor-content">
          <div class="log-list">
            <div class="log-item info">
              <span class="log-time">10:30:15</span>
              <span class="log-level">INFO</span>
              <span class="log-message">系统启动成功，所有服务正常运行</span>
            </div>
            <div class="log-item info">
              <span class="log-time">10:28:42</span>
              <span class="log-level">INFO</span>
              <span class="log-message">定时任务执行完成：数据备份</span>
            </div>
            <div class="log-item warning">
              <span class="log-time">10:15:33</span>
              <span class="log-level">WARN</span>
              <span class="log-message">检测到CPU使用率短暂超过80%</span>
            </div>
            <div class="log-item info">
              <span class="log-time">10:10:20</span>
              <span class="log-level">INFO</span>
              <span class="log-message">用户登录：admin</span>
            </div>
            <div class="log-item error">
              <span class="log-time">09:58:15</span>
              <span class="log-level">ERROR</span>
              <span class="log-message">API请求失败：第三方服务超时</span>
            </div>
            <div class="log-item info">
              <span class="log-time">09:45:00</span>
              <span class="log-level">INFO</span>
              <span class="log-message">数据库连接池初始化成功</span>
            </div>
          </div>
        </div>
      </div>
      
      <div class="monitor-card">
        <div class="card-header">
          <h3>服务状态</h3>
          <span class="status-badge online">全部正常</span>
        </div>
        <div class="monitor-content">
          <div class="service-list">
            <div class="service-item">
              <div class="service-info">
                <span class="service-name">用户服务</span>
                <span class="service-status running">运行中</span>
              </div>
              <div class="service-metrics">
                <span class="metric">QPS: 1,234</span>
                <span class="metric">响应: 45ms</span>
              </div>
            </div>
            
            <div class="service-item">
              <div class="service-info">
                <span class="service-name">设备服务</span>
                <span class="service-status running">运行中</span>
              </div>
              <div class="service-metrics">
                <span class="metric">QPS: 856</span>
                <span class="metric">响应: 32ms</span>
              </div>
            </div>
            
            <div class="service-item">
              <div class="service-info">
                <span class="service-name">告警服务</span>
                <span class="service-status running">运行中</span>
              </div>
              <div class="service-metrics">
                <span class="metric">QPS: 234</span>
                <span class="metric">响应: 18ms</span>
              </div>
            </div>
            
            <div class="service-item">
              <div class="service-info">
                <span class="service-name">推送服务</span>
                <span class="service-status running">运行中</span>
              </div>
              <div class="service-metrics">
                <span class="metric">QPS: 567</span>
                <span class="metric">响应: 28ms</span>
              </div>
            </div>
            
            <div class="service-item">
              <div class="service-info">
                <span class="service-name">数据分析</span>
                <span class="service-status running">运行中</span>
              </div>
              <div class="service-metrics">
                <span class="metric">QPS: 123</span>
                <span class="metric">响应: 156ms</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const refreshLogs = () => {
  alert('日志已刷新')
}
</script>

<style scoped>
.system-monitor {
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

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

.monitor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
}

.monitor-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 24px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.card-header h3 {
  margin: 0;
  font-size: 18px;
  color: #2d3748;
  font-weight: 700;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.status-badge.online {
  background: #D1FAE5;
  color: #6EE7B7;
}

.btn-refresh {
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

.btn-refresh:hover {
  background: #A8B5C2;
  color: white;
}

.monitor-content {
  min-height: 250px;
}

.resource-item {
  margin-bottom: 20px;
}

.resource-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.resource-label {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
}

.resource-value {
  font-size: 14px;
  color: #2d3748;
  font-weight: 700;
}

.progress-bar {
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
  border-radius: 4px;
  transition: width 0.3s;
}

.db-info {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.db-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.db-label {
  font-size: 13px;
  color: #718096;
}

.db-value {
  font-size: 15px;
  color: #2d3748;
  font-weight: 600;
}

.db-value.success {
  color: #10b981;
}

.log-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 300px;
  overflow-y: auto;
}

.log-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  font-size: 13px;
  line-height: 1.6;
}

.log-item.info {
  background: #eff6ff;
  border-left: 3px solid #3b82f6;
}

.log-item.warning {
  background: #fffbeb;
  border-left: 3px solid #f59e0b;
}

.log-item.error {
  background: #fef2f2;
  border-left: 3px solid #ef4444;
}

.log-time {
  color: #9ca3af;
  font-family: monospace;
  flex-shrink: 0;
}

.log-level {
  font-weight: 700;
  flex-shrink: 0;
}

.log-item.info .log-level {
  color: #3b82f6;
}

.log-item.warning .log-level {
  color: #f59e0b;
}

.log-item.error .log-level {
  color: #ef4444;
}

.log-message {
  color: #4a5568;
  flex: 1;
}

.service-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.service-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.service-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.service-name {
  font-size: 15px;
  color: #2d3748;
  font-weight: 600;
}

.service-status {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.service-status.running {
  background: #d1fae5;
  color: #059669;
}

.service-status.stopped {
  background: #fee2e2;
  color: #dc2626;
}

.service-metrics {
  display: flex;
  gap: 20px;
}

.metric {
  font-size: 13px;
  color: #718096;
}

.metric span {
  color: #2d3748;
  font-weight: 600;
}

@media (max-width: 768px) {
  .monitor-grid {
    grid-template-columns: 1fr;
  }
  
  .db-info {
    grid-template-columns: 1fr;
  }
}
</style>
