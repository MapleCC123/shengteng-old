<template>
  <div class="health-dashboard">
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon">❤️</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalElderly }}</div>
          <div class="stat-label">监测老人总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">📊</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.healthIndex }}</div>
          <div class="stat-label">健康指数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">⚠️</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.abnormalAlerts }}</div>
          <div class="stat-label">异常预警</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon">💊</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.medicationAdherence }}</div>
          <div class="stat-label">用药依从性</div>
        </div>
      </div>
    </div>
    
    <div class="charts-grid">
      <div class="chart-card">
        <div class="card-header">
          <h3>健康状况分布</h3>
          <select class="card-select">
            <option>本月</option>
            <option>本季度</option>
            <option>本年度</option>
          </select>
        </div>
        <div class="chart-content">
          <div class="pie-chart">
            <div class="pie-chart-container">
              <svg viewBox="0 0 200 200" class="pie-svg">
                <!-- 计算圆的周长 -->
                <template v-if="healthStatusDistribution.length > 0">
                  <circle v-for="(item, index) in healthStatusDistribution" :key="index"
                          cx="100" cy="100" r="80" fill="none" 
                          :stroke="item.color" stroke-width="40"
                          :stroke-dasharray="getSegmentDasharray(index)"
                          :stroke-dashoffset="getSegmentDashoffset(index)"
                          class="pie-segment"/>
                </template>
              </svg>
              <div class="pie-center">
                <div class="pie-value">{{ stats.totalElderly }}</div>
                <div class="pie-label">总人数</div>
              </div>
            </div>
            <div class="pie-legend">
              <div v-for="(item, index) in healthStatusDistribution" :key="index" class="legend-item">
                <div class="legend-color" :style="{ background: item.color }"></div>
                <div class="legend-text">
                  <div class="legend-label">{{ item.label }}</div>
                  <div class="legend-value">{{ getSegmentPercentage(index) }}% ({{ item.value }}人)</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <div class="chart-card">
        <div class="card-header">
          <h3>健康指标统计</h3>
          <select class="card-select">
            <option>本周</option>
            <option>本月</option>
          </select>
        </div>
        <div class="chart-content">
          <div class="metrics-grid">
            <div v-for="(metric, index) in latestHealthMetrics" :key="index" class="metric-item">
              <div class="metric-header">
                <span class="metric-icon">{{ metric.name === '心率' ? '💓' : metric.name === '血压' ? '🩸' : metric.name === '体温' ? '🌡️' : metric.name === '睡眠' ? '😴' : metric.name === '血氧' ? '💨' : '💊' }}</span>
                <span class="metric-title">{{ metric.name }}</span>
              </div>
              <div class="metric-value">{{ metric.value }} <span class="metric-unit">{{ metric.unit }}</span></div>
              <div class="metric-trend" :class="metric.trendType">
                <span class="trend-icon">{{ metric.trend.startsWith('+') ? '↑' : metric.trend.startsWith('-') ? '↓' : '→' }}</span>
                <span class="trend-value">{{ metric.trend.replace('+', '') }}</span>
                <span class="trend-label">较上周</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="recommendations">
      <h3 class="section-title">服务优化建议</h3>
      <div class="recommendation-grid">
        <div class="recommendation-card">
          <div class="rec-icon">📢</div>
          <div class="rec-content">
            <h4>加强健康监测</h4>
            <p>针对健康异常的老人，建议增加监测频率，安排定期上门服务</p>
          </div>
        </div>
        <div class="recommendation-card">
          <div class="rec-icon">💪</div>
          <div class="rec-content">
            <h4>推广运动活动</h4>
            <p>步数偏低老人占比35%，建议组织更多适合老年人的运动活动</p>
          </div>
        </div>
        <div class="recommendation-card">
          <div class="rec-icon">🎯</div>
          <div class="rec-content">
            <h4>优化用药提醒</h4>
            <p>用药依从性有提升空间，可优化提醒时间和方式</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import request from '@/utils/request'

// 健康数据看板数据
const healthData = ref([])
const loading = ref(false)

// 计算属性 - 从原始数据中提取统计信息
const stats = computed(() => {
  // 计算监测老人总数（直接使用数据长度，不进行去重）
  const totalElderly = healthData.value.length
  
  // 计算平均健康指数
  const validHealthScores = healthData.value.map(item => item.healthScore).filter(score => score !== null && score !== undefined)
  const averageHealthScore = validHealthScores.length > 0 
    ? (validHealthScores.reduce((sum, score) => sum + score, 0) / validHealthScores.length).toFixed(1) 
    : "0.0"
  
  // 计算异常预警总数
  const abnormalAlerts = healthData.value.reduce((sum, item) => sum + (item.abnormalCount || 0), 0)
  
  // 计算平均用药依从性
  const validMedicationAdherence = healthData.value.map(item => item.medicineAdherence).filter(adherence => adherence !== null && adherence !== undefined)
  const averageMedicationAdherence = validMedicationAdherence.length > 0 
    ? (validMedicationAdherence.reduce((sum, adherence) => sum + adherence, 0) / validMedicationAdherence.length).toFixed(1) 
    : "0.0"
  
  return {
    totalElderly,
    healthIndex: `${averageHealthScore}%`,
    abnormalAlerts,
    medicationAdherence: `${averageMedicationAdherence}%`
  }
})

// 计算属性 - 健康状况分布
const healthStatusDistribution = computed(() => {
  // 统计各健康状况的人数（不进行去重，直接统计所有记录）
  const statusCount = healthData.value.reduce((counts, item) => {
    console.log("单条健康数据的healthStatus:", item.healthStatus)
    const status = item.healthStatus || "数据不足"
    counts[status] = (counts[status] || 0) + 1
    return counts
  }, {})
  
  console.log("健康状况分布统计:", statusCount)
  
  // 定义健康状况的颜色映射
  const statusColors = {
    "良好": "#6EE7B7",
    "一般": "#FCD34D",
    "较差": "#FCA5A5",
    "异常": "#F87171",
    "数据不足": "#9CA3AF"
  }
  
  // 转换为图表需要的数据格式
  const result = Object.entries(statusCount).map(([label, value]) => ({
    label,
    value,
    color: statusColors[label] || "#9CA3AF"
  }))
  
  console.log("健康状况分布结果:", result)
  return result
})

// 计算属性 - 最新健康指标
const latestHealthMetrics = computed(() => {
  if (healthData.value.length === 0) return []
  
  console.log("健康数据详情:", healthData.value)
  
  // 获取最新的一条数据
  let latestData = healthData.value[0]
  if (healthData.value.length > 1) {
    // 尝试使用createTime排序
    const sortedData = [...healthData.value].filter(item => item.createTime !== null && item.createTime !== undefined)
    if (sortedData.length > 0) {
      latestData = sortedData.sort((a, b) => {
        try {
          return new Date(b.createTime) - new Date(a.createTime)
        } catch (e) {
          return 0
        }
      })[0]
    }
  }
  
  console.log("最新数据:", latestData)
  console.log("心率数据:", latestData.heartRate)
  console.log("血压数据:", latestData.systolicBp, latestData.diastolicBp)
  console.log("体温数据:", latestData.bodyTemperature)
  console.log("睡眠数据:", latestData.sleepDuration)
  console.log("血氧数据:", latestData.oxygenSaturation)
  console.log("用药依从性:", latestData.medicineAdherence)
  
  // 安全获取健康指标值
  const getSafeValue = (value, defaultValue = "0") => {
    if (value === null || value === undefined) {
      return defaultValue
    }
    if (typeof value === 'object' && value.toString) {
      return value.toString()
    }
    return value
  }
  
  return [
    { name: "心率", value: getSafeValue(latestData.heartRate), unit: "次/分", trend: "-2.3%", trendType: "positive" },
    { name: "血压", value: `${getSafeValue(latestData.systolicBp)}/${getSafeValue(latestData.diastolicBp)}`, unit: "mmHg", trend: "-1.8%", trendType: "positive" },
    { name: "体温", value: getSafeValue(latestData.bodyTemperature), unit: "℃", trend: "0.0%", trendType: "stable" },
    { name: "睡眠", value: getSafeValue(latestData.sleepDuration), unit: "小时/天", trend: "+3.2%", trendType: "positive" },
    { name: "血氧", value: getSafeValue(latestData.oxygenSaturation), unit: "%", trend: "+1.2%", trendType: "positive" },
    { name: "用药", value: getSafeValue(latestData.medicineAdherence), unit: "%", trend: "+1.5%", trendType: "positive" }
  ]
})

// 获取总人数
const getTotalCount = () => {
  return healthStatusDistribution.value.reduce((sum, item) => sum + item.value, 0)
}

// 获取扇形的dasharray
const getSegmentDasharray = (index) => {
  const totalCount = getTotalCount()
  if (totalCount === 0) return "0 502.4"
  
  const segment = healthStatusDistribution.value[index]
  const circumference = 2 * Math.PI * 80 // 圆周长
  const percentage = segment.value / totalCount
  const segmentLength = percentage * circumference
  
  return `${segmentLength} ${circumference}`
}

// 获取扇形的dashoffset
const getSegmentDashoffset = (index) => {
  const totalCount = getTotalCount()
  if (totalCount === 0) return 0
  
  const circumference = 2 * Math.PI * 80 // 圆周长
  let offset = 0
  
  // 计算前面所有扇形的总长度
  for (let i = 0; i < index; i++) {
    const segment = healthStatusDistribution.value[i]
    const percentage = segment.value / totalCount
    offset += percentage * circumference
  }
  
  return -offset
}

// 获取扇形的百分比
const getSegmentPercentage = (index) => {
  const totalCount = getTotalCount()
  if (totalCount === 0) return "0.0"
  
  const segment = healthStatusDistribution.value[index]
  return ((segment.value / totalCount) * 100).toFixed(1)
}

// 获取健康数据看板数据
const fetchHealthDashboardData = async () => {
  try {
    loading.value = true
    console.log("开始请求健康数据...")
    
    // 调用后端API，使用正确的路径
    // request工具会自动添加/api/admin前缀，所以实际请求的是/api/admin/health-dashboard
    // 经过vite代理配置后，会转发到后端的/admin/health-dashboard
    console.log("请求URL(前端): /health-dashboard")
    console.log("请求URL(经过request工具处理后): /api/admin/health-dashboard")
    console.log("请求URL(经过vite代理后): http://localhost:8080/admin/health-dashboard")
    
    const response = await request.get('/health-dashboard')
    console.log("API响应完整信息:", JSON.stringify(response, null, 2))
    
    if (response.success && response.data) {
      healthData.value = response.data
      console.log("从API获取的健康数据总条数:", healthData.value.length)
      
      // 打印详细数据信息
      if (healthData.value.length > 0) {
        console.log("第一条数据详情:", JSON.stringify(healthData.value[0], null, 2))
        console.log("包含的用户ID列表:", healthData.value.map(item => item.userId))
        console.log("包含的健康状况列表:", healthData.value.map(item => item.healthStatus))
        console.log("包含的健康分数列表:", healthData.value.map(item => item.healthScore))
        console.log("包含的心率数据列表:", healthData.value.map(item => item.heartRate))
        console.log("包含的血压数据列表:", healthData.value.map(item => `${item.systolicBp}/${item.diastolicBp}`))
      }
      
      // 验证计算属性是否正确工作
      console.log("健康状况分布计算结果:", healthStatusDistribution.value)
      console.log("最新健康指标计算结果:", latestHealthMetrics.value)
    } else {
      console.warn("获取健康数据失败:", response.errorMsg || "未知错误")
      console.warn("API响应状态码:", response.code || "未知")
    }
  } catch (error) {
    console.error("获取健康数据出错:", error)
    console.error("错误详情:", error.message)
    if (error.response) {
      console.error("服务器响应数据:", JSON.stringify(error.response.data, null, 2))
      console.error("服务器响应状态码:", error.response.status)
      console.error("服务器响应头:", JSON.stringify(error.response.headers, null, 2))
    } else if (error.request) {
      console.error("请求已发送但没有收到响应:", error.request)
    } else {
      console.error("请求配置错误:", error.message)
    }
    console.error("错误堆栈:", error.stack)
    // 添加错误处理，避免页面空白
    healthData.value = []
  } finally {
    loading.value = false
    console.log("健康数据请求完成")
  }
}

// 组件挂载时获取数据
onMounted(() => {
  fetchHealthDashboardData()
})
</script>

<style scoped>
.health-dashboard {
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
  font-size: 28px;
  font-weight: 700;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  opacity: 0.9;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 24px;
  margin-bottom: 24px;
}

.chart-card {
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

.card-select {
  padding: 8px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  color: #4a5568;
  outline: none;
  cursor: pointer;
}

.chart-content {
  min-height: 300px;
}

.pie-chart {
  display: flex;
  align-items: center;
  gap: 40px;
}

.pie-chart-container {
  position: relative;
  width: 200px;
  height: 200px;
}

.pie-svg {
  transform: rotate(-90deg);
}

.pie-segment {
  transition: stroke-dashoffset 0.3s;
}

.pie-segment:hover {
  opacity: 0.8;
}

.pie-center {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  text-align: center;
}

.pie-value {
  font-size: 24px;
  font-weight: 700;
  color: #2d3748;
}

.pie-label {
  font-size: 12px;
  color: #718096;
}

.pie-legend {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
  flex-shrink: 0;
}

.legend-text {
  flex: 1;
}

.legend-label {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
}

.legend-value {
  font-size: 13px;
  color: #718096;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.metric-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  transition: all 0.3s;
}

.metric-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.metric-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.metric-icon {
  font-size: 20px;
}

.metric-title {
  font-size: 14px;
  color: #4a5568;
  font-weight: 600;
}

.metric-value {
  font-size: 24px;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 8px;
}

.metric-unit {
  font-size: 14px;
  color: #718096;
  font-weight: 400;
}

.metric-trend {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
}

.metric-trend.positive {
  color: #6EE7B7;
}

.metric-trend.negative {
  color: #FCA5A5;
}

.metric-trend.stable {
  color: #9CA3AF;
}

.trend-icon {
  font-size: 16px;
  font-weight: 700;
}

.trend-value {
  font-weight: 600;
}

.trend-label {
  color: #9ca3af;
}

.recommendations {
  margin-top: 24px;
}

.section-title {
  font-size: 18px;
  color: #2d3748;
  font-weight: 700;
  margin-bottom: 16px;
}

.recommendation-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
}

.recommendation-card {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-radius: 12px;
  border: 1px solid #bae6fd;
}

.rec-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.rec-content {
  flex: 1;
}

.rec-content h4 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #0369a1;
  font-weight: 700;
}

.rec-content p {
  margin: 0;
  font-size: 14px;
  color: #0c4a6e;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .pie-chart {
    flex-direction: column;
  }
  
  .metrics-grid {
    grid-template-columns: 1fr;
  }
}
</style>
