<template>
  <div class="activity-management">
    <div class="action-bar">
      <button class="btn-primary" @click="showCreateModal = true">
        <span>➕</span>
        <span>创建活动</span>
      </button>
      <div class="search-box">
        <input type="text" placeholder="搜索活动..." v-model="searchQuery">
        <span class="search-icon">🔍</span>
      </div>
    </div>
    
    <div class="activity-list">
      <div v-if="paginatedActivities.length > 0" class="activity-grid">
        <div class="activity-card" v-for="activity in paginatedActivities" :key="activity.id">
        <div class="activity-image" :style="{ backgroundImage: `url(${activity.image})` }">
          <div class="activity-badge" :class="activity.status">{{ activity.statusText }}</div>
        </div>
        <div class="activity-content">
          <h3 class="activity-title">{{ activity.title }}</h3>
          <div class="activity-info">
            <span class="info-item">📅 {{ activity.date }}</span>
            <span class="info-item">📍 {{ activity.location }}</span>
            <span class="info-item">👥 {{ activity.participants }}人参与</span>
          </div>
          <p class="activity-description">{{ activity.description }}</p>
          <div class="activity-actions">
            <button class="btn-push" @click="pushNotification(activity)">
              <span>📢</span>
              <span>推送通知</span>
            </button>
            <button class="btn-edit" @click="editActivity(activity)">编辑</button>
            <button class="btn-delete" @click="deleteActivity(activity)">删除</button>
          </div>
        </div>
        </div>
      </div>
      <div v-else class="empty-state">
        <div class="empty-icon">📅</div>
        <h3>暂无活动</h3>
        <p>点击"创建活动"按钮添加新活动</p>
      </div>
    </div>
    
    <div class="pagination" v-if="paginatedActivities.length > 0">
      <button class="page-btn" :disabled="currentPage === 1" @click="prevPage">上一页</button>
      <span class="page-info">第 {{ currentPage }} 页，共 {{ totalPages }} 页</span>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="nextPage">下一页</button>
    </div>
    
    <div class="modal" v-if="showCreateModal" @click.self="showCreateModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ editingActivity ? '编辑活动' : '创建活动' }}</h3>
          <button class="close-btn" @click="showCreateModal = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>活动标题</label>
            <input type="text" class="form-input" placeholder="请输入活动标题" v-model="activityForm.title">
          </div>
          <div class="form-group">
            <label>活动类型</label>
            <select class="form-select" v-model="activityForm.type">
              <option value="online">线上活动</option>
              <option value="offline">线下活动</option>
            </select>
          </div>
          <div class="form-group">
            <label>活动时间</label>
            <input type="datetime-local" class="form-input" v-model="activityForm.date">
          </div>
          <div class="form-group">
            <label>活动地点</label>
            <input type="text" class="form-input" placeholder="请输入活动地点" v-model="activityForm.location">
          </div>
          <div class="form-group">
            <label>活动描述</label>
            <textarea class="form-textarea" rows="4" placeholder="请输入活动描述" v-model="activityForm.description"></textarea>
          </div>
          <div class="form-group">
            <label>活动封面</label>
            <div class="file-upload">
              <input type="file" id="activityImage" class="file-input" accept="image/*" @change="handleFileChange">
              <label for="activityImage" class="upload-area">
                <div v-if="activityForm.image" class="image-preview">
                  <img :src="activityForm.image" alt="预览图" class="preview-img">
                  <button type="button" class="remove-image" @click.stop="removeImage">✕</button>
                </div>
                <div v-else class="upload-hint">
                  <span>📷</span>
                  <span>点击上传封面图片</span>
                </div>
              </label>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="showCreateModal = false">取消</button>
          <button class="btn-primary" @click="saveActivity">保存</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const searchQuery = ref('')
const currentPage = ref(1)
const itemsPerPage = ref(3)
const showCreateModal = ref(false)
const editingActivity = ref(null)

const activityForm = ref({
  title: '',
  type: 'offline',
  date: '',
  location: '',
  description: '',
  image: ''
})

const activities = ref([
  {
    id: 1,
    title: '春季健康讲座',
    type: 'offline',
    status: 'upcoming',
    statusText: '即将开始',
    date: '2025-01-20 14:00',
    location: '社区活动中心',
    participants: 45,
    description: '邀请专业医生讲解春季养生知识，包括饮食、运动、作息等方面的建议。',
    image: 'https://via.placeholder.com/400x200/667eea/ffffff?text=健康讲座'
  },
  {
    id: 2,
    title: '线上书法教学',
    type: 'online',
    status: 'ongoing',
    statusText: '进行中',
    date: '2025-01-18 10:00',
    location: '线上直播',
    participants: 123,
    description: '邀请书法老师在线教学，教授基础书法技巧和作品欣赏。',
    image: 'https://via.placeholder.com/400x200/f093fb/ffffff?text=书法教学'
  },
  {
    id: 3,
    title: '广场舞比赛',
    type: 'offline',
    status: 'completed',
    statusText: '已结束',
    date: '2025-01-15 09:00',
    location: '市中心广场',
    participants: 234,
    description: '年度广场舞比赛，各社区代表队参赛，展示老年风采。',
    image: 'https://via.placeholder.com/400x200/43e97b/ffffff?text=广场舞比赛'
  },
])

const filteredActivities = computed(() => {
  if (!searchQuery.value) return activities.value
  const query = searchQuery.value.toLowerCase()
  return activities.value.filter(activity => 
    activity.title.toLowerCase().includes(query) || 
    activity.location.toLowerCase().includes(query) ||
    activity.description.toLowerCase().includes(query)
  )
})

// 分页后的活动列表
const paginatedActivities = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage.value
  const end = start + itemsPerPage.value
  return filteredActivities.value.slice(start, end)
})

// 总页数
const totalPages = computed(() => {
  return Math.ceil(filteredActivities.value.length / itemsPerPage.value)
})

const pushNotification = (activity) => {
  if (confirm(`确定要推送活动"${activity.title}"的通知吗？`)) {
    alert('通知已推送给所有相关用户')
  }
}

const editActivity = (activity) => {
  editingActivity.value = activity
  activityForm.value = {
    title: activity.title,
    type: activity.type,
    date: activity.date,
    location: activity.location,
    description: activity.description,
    image: activity.image
  }
  showCreateModal.value = true
}

const deleteActivity = (activity) => {
  if (confirm(`确定要删除活动"${activity.title}"吗？`)) {
    const index = activities.value.findIndex(a => a.id === activity.id)
    if (index > -1) {
      activities.value.splice(index, 1)
    }
  }
}

// 处理文件上传
const handleFileChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    // 检查文件大小（限制5MB）
    if (file.size > 5 * 1024 * 1024) {
      alert('图片大小不能超过5MB')
      return
    }
    
    // 检查文件类型
    const validTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
    if (!validTypes.includes(file.type)) {
      alert('只支持JPG、PNG、GIF和WebP格式的图片')
      return
    }
    
    // 创建预览URL
    const reader = new FileReader()
    reader.onload = (e) => {
      activityForm.value.image = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

// 移除图片
const removeImage = () => {
  activityForm.value.image = ''
  // 清空文件输入
  const fileInput = document.getElementById('activityImage')
  if (fileInput) {
    fileInput.value = ''
  }
}

// 保存活动
const saveActivity = async () => {
  // 表单验证
  if (!activityForm.value.title) {
    alert('请输入活动标题')
    return
  }
  if (!activityForm.value.date) {
    alert('请选择活动时间')
    return
  }
  if (!activityForm.value.location) {
    alert('请输入活动地点')
    return
  }
  
  try {
    // 模拟保存过程
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    if (editingActivity.value) {
      // 编辑现有活动
      const index = activities.value.findIndex(a => a.id === editingActivity.value.id)
      if (index > -1) {
        activities.value[index] = {
          ...activities.value[index],
          title: activityForm.value.title,
          type: activityForm.value.type,
          date: activityForm.value.date,
          location: activityForm.value.location,
          description: activityForm.value.description,
          image: activityForm.value.image || activities.value[index].image
        }
      }
    } else {
      // 创建新活动
      const newActivity = {
        id: Date.now(),
        title: activityForm.value.title,
        type: activityForm.value.type,
        status: 'upcoming',
        statusText: '即将开始',
        date: activityForm.value.date,
        location: activityForm.value.location,
        participants: 0,
        description: activityForm.value.description,
        image: activityForm.value.image || `https://via.placeholder.com/400x200/667eea/ffffff?text=${encodeURIComponent(activityForm.value.title)}`
      }
      activities.value.unshift(newActivity)
    }
    
    alert('活动保存成功')
    showCreateModal.value = false
    editingActivity.value = null
    // 重置表单
    resetForm()
  } catch (error) {
    console.error('保存失败:', error)
    alert('保存失败，请稍后重试')
  }
}

// 重置表单
const resetForm = () => {
  activityForm.value = {
    title: '',
    type: 'offline',
    date: '',
    location: '',
    description: '',
    image: ''
  }
  // 清空文件输入
  const fileInput = document.getElementById('activityImage')
  if (fileInput) {
    fileInput.value = ''
  }
}

// 上一页
const prevPage = () => {
  if (currentPage.value > 1) {
    currentPage.value--
  }
}

// 下一页
const nextPage = () => {
  if (currentPage.value < totalPages.value) {
    currentPage.value++
  }
}

// 当搜索词变化时重置页码
watch(searchQuery, () => {
  currentPage.value = 1
})
</script>

<style scoped>
.activity-management {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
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

.activity-list {
  margin-bottom: 24px;
}

.activity-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 24px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: #F9FAFB;
  border-radius: 12px;
  border: 2px dashed #E5E7EB;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state h3 {
  margin: 0 0 8px 0;
  color: #4B5563;
  font-size: 18px;
}

.empty-state p {
  margin: 0;
  color: #9CA3AF;
  font-size: 14px;
}

.activity-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.activity-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.activity-image {
  height: 200px;
  background-size: cover;
  background-position: center;
  position: relative;
}

.activity-badge {
  position: absolute;
  top: 16px;
  right: 16px;
  padding: 6px 16px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 700;
  color: white;
}

.activity-badge.upcoming {
  background: #93C5FD;
}

.activity-badge.ongoing {
  background: #6EE7B7;
}

.activity-badge.completed {
  background: #9CA3AF;
}

.activity-content {
  padding: 20px;
}

.activity-title {
  margin: 0 0 12px 0;
  font-size: 18px;
  color: #2d3748;
  font-weight: 700;
}

.activity-info {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  margin-bottom: 12px;
}

.info-item {
  font-size: 13px;
  color: #718096;
}

.activity-description {
  font-size: 14px;
  color: #4a5568;
  line-height: 1.6;
  margin-bottom: 16px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.activity-actions {
  display: flex;
  gap: 8px;
}

.btn-push, .btn-edit, .btn-delete {
  flex: 1;
  padding: 8px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

.btn-push {
  background: #FEF3C7;
  color: #D97706;
}

.btn-push:hover {
  background: #FCD34D;
  color: #374151;
}

.btn-edit {
  background: #E8EEF5;
  color: #6B7280;
}

.btn-edit:hover {
  background: #A8B5C2;
  color: white;
}

.btn-delete {
  background: #FEE2E2;
  color: #FCA5A5;
}

.btn-delete:hover {
  background: #FCA5A5;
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

.file-upload {
  position: relative;
}

.file-input {
  display: none;
}

.upload-area {
  display: block;
  border: 2px dashed #e2e8f0;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  background: #F9FAFB;
}

.upload-area:hover {
  border-color: #A8B5C2;
  background: #F3F4F6;
}

.upload-hint {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  font-size: 14px;
  color: #718096;
}

.upload-hint span:first-child {
  font-size: 24px;
}

.image-preview {
  position: relative;
  width: 100%;
  max-height: 200px;
  overflow: hidden;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}

.preview-img {
  width: 100%;
  height: auto;
  max-height: 200px;
  object-fit: cover;
}

.remove-image {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.9);
  color: #EF4444;
  font-size: 16px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.remove-image:hover {
  background: #EF4444;
  color: white;
  transform: scale(1.1);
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
