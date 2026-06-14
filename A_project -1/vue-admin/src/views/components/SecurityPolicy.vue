<template>
  <div class="security-policy">
    <div class="policy-grid">
      <div class="policy-card">
        <div class="card-header">
          <div class="card-icon">🔐</div>
          <h3 class="card-title">数据加密</h3>
        </div>
        <div class="card-body">
          <div class="policy-item">
            <div class="policy-label">传输加密</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.transferEncryption" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">存储加密</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.storageEncryption" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">加密算法</div>
            <select class="policy-select" v-model="policies.encryptionAlgorithm">
              <option>AES-256</option>
              <option>RSA-2048</option>
              <option>SM4</option>
            </select>
          </div>
        </div>
      </div>
      
      <div class="policy-card">
        <div class="card-header">
          <div class="card-icon">💾</div>
          <h3 class="card-title">数据备份</h3>
        </div>
        <div class="card-body">
          <div class="policy-item">
            <div class="policy-label">自动备份</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.autoBackup" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">备份频率</div>
            <select class="policy-select" v-model="policies.backupFrequency">
              <option>每天</option>
              <option>每周</option>
              <option>每月</option>
            </select>
          </div>
          <div class="policy-item">
            <div class="policy-label">备份保留</div>
            <select class="policy-select" v-model="policies.backupRetention">
              <option>7天</option>
              <option>30天</option>
              <option>90天</option>
              <option>永久</option>
            </select>
          </div>
          <div class="policy-item">
            <div class="policy-label">最近备份</div>
            <div class="policy-value success">2025-01-15 02:00</div>
          </div>
        </div>
      </div>
      
      <div class="policy-card">
        <div class="card-header">
          <div class="card-icon">🛡️</div>
          <h3 class="card-title">防火墙设置</h3>
        </div>
        <div class="card-body">
          <div class="policy-item">
            <div class="policy-label">启用防火墙</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.firewallEnabled" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">白名单模式</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.whitelistMode">
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">IP白名单</div>
            <textarea class="policy-textarea" rows="3" placeholder="每行一个IP地址" v-model="policies.ipWhitelist">192.168.1.0/24
10.0.0.0/8</textarea>
          </div>
        </div>
      </div>
      
      <div class="policy-card">
        <div class="card-header">
          <div class="card-icon">🔑</div>
          <h3 class="card-title">密码策略</h3>
        </div>
        <div class="card-body">
          <div class="policy-item">
            <div class="policy-label">最小长度</div>
            <input type="number" class="policy-input" v-model="policies.minPasswordLength" min="6" max="20">
          </div>
          <div class="policy-item">
            <div class="policy-label">包含大写字母</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.requireUppercase" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">包含数字</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.requireNumbers" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">包含特殊字符</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.requireSpecialChars" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">密码有效期</div>
            <select class="policy-select" v-model="policies.passwordExpiry">
              <option>30天</option>
              <option>60天</option>
              <option>90天</option>
              <option>180天</option>
              <option>永不过期</option>
            </select>
          </div>
        </div>
      </div>
      
      <div class="policy-card">
        <div class="card-header">
          <div class="card-icon">🌐</div>
          <h3 class="card-title">访问控制</h3>
        </div>
        <div class="card-body">
          <div class="policy-item">
            <div class="policy-label">会话超时</div>
            <select class="policy-select" v-model="policies.sessionTimeout">
              <option>15分钟</option>
              <option>30分钟</option>
              <option>1小时</option>
              <option>2小时</option>
            </select>
          </div>
          <div class="policy-item">
            <div class="policy-label">登录失败锁定</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.loginLockout" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">最大失败次数</div>
            <input type="number" class="policy-input" v-model="policies.maxFailedAttempts" min="3" max="10">
          </div>
          <div class="policy-item">
            <div class="policy-label">锁定时长</div>
            <select class="policy-select" v-model="policies.lockoutDuration">
              <option>15分钟</option>
              <option>30分钟</option>
              <option>1小时</option>
              <option>24小时</option>
            </select>
          </div>
        </div>
      </div>
      
      <div class="policy-card">
        <div class="card-header">
          <div class="card-icon">📊</div>
          <h3 class="card-title">审计日志</h3>
        </div>
        <div class="card-body">
          <div class="policy-item">
            <div class="policy-label">启用审计</div>
            <div class="policy-control">
              <label class="toggle-switch">
                <input type="checkbox" v-model="policies.auditEnabled" checked>
                <span class="toggle-slider"></span>
              </label>
            </div>
          </div>
          <div class="policy-item">
            <div class="policy-label">日志级别</div>
            <select class="policy-select" v-model="policies.logLevel">
              <option>全部</option>
              <option>警告及以上</option>
              <option>错误及以上</option>
            </select>
          </div>
          <div class="policy-item">
            <div class="policy-label">日志保留</div>
            <select class="policy-select" v-model="policies.logRetention">
              <option>30天</option>
              <option>90天</option>
              <option>180天</option>
              <option>1年</option>
            </select>
          </div>
          <div class="policy-item">
            <div class="policy-label">当前日志大小</div>
            <div class="policy-value">2.3 GB</div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="action-bar">
      <button class="btn-reset" @click="resetPolicies">重置默认</button>
      <button class="btn-save" @click="savePolicies">保存配置</button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const policies = ref({
  transferEncryption: true,
  storageEncryption: true,
  encryptionAlgorithm: 'AES-256',
  autoBackup: true,
  backupFrequency: '每天',
  backupRetention: '30天',
  firewallEnabled: true,
  whitelistMode: false,
  ipWhitelist: '192.168.1.0/24\n10.0.0.0/8',
  minPasswordLength: 8,
  requireUppercase: true,
  requireNumbers: true,
  requireSpecialChars: true,
  passwordExpiry: '90天',
  sessionTimeout: '30分钟',
  loginLockout: true,
  maxFailedAttempts: 5,
  lockoutDuration: '30分钟',
  auditEnabled: true,
  logLevel: '全部',
  logRetention: '90天'
})

const resetPolicies = () => {
  if (confirm('确定要重置为默认配置吗？')) {
    alert('已重置为默认配置')
  }
}

const savePolicies = () => {
  alert('安全策略配置已保存')
}
</script>

<style scoped>
.security-policy {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.policy-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
  margin-bottom: 24px;
}

.policy-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
}

.card-header {
  padding: 20px;
  background: linear-gradient(135deg, #E8EEF5 0%, #F3F4F6 100%);
  display: flex;
  align-items: center;
  gap: 12px;
  color: #374151;
}

.card-icon {
  font-size: 28px;
}

.card-title {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
}

.card-body {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.policy-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.policy-label {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
  flex: 1;
}

.policy-control {
  flex-shrink: 0;
}

.toggle-switch {
  position: relative;
  display: inline-block;
  width: 48px;
  height: 24px;
}

.toggle-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: #ccc;
  transition: 0.3s;
  border-radius: 24px;
}

.toggle-slider:before {
  position: absolute;
  content: "";
  height: 18px;
  width: 18px;
  left: 3px;
  bottom: 3px;
  background-color: white;
  transition: 0.3s;
  border-radius: 50%;
}

.toggle-switch input:checked + .toggle-slider {
  background-color: #A8B5C2;
}

.toggle-switch input:checked + .toggle-slider:before {
  transform: translateX(24px);
}

.policy-select, .policy-input {
  padding: 8px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
  outline: none;
  min-width: 120px;
}

.policy-input {
  width: 80px;
}

.policy-textarea {
  width: 100%;
  padding: 8px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
  outline: none;
  resize: vertical;
  font-family: inherit;
}

.policy-value {
  font-size: 14px;
  color: #2d3748;
  font-weight: 600;
}

.policy-value.success {
  color: #6EE7B7;
}

.action-bar {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 24px;
  border-top: 1px solid #e2e8f0;
}

.btn-reset, .btn-save {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-reset {
  background: #F3F4F6;
  color: #6B7280;
}

.btn-reset:hover {
  background: #E5E7EB;
}

.btn-save {
  background: linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%);
  color: white;
}

.btn-save:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(168, 181, 194, 0.4);
}
</style>
