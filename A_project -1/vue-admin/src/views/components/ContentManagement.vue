<template>
  <div class="content-management">
    <div class="action-bar">
      <button class="btn-primary" @click="showUploadModal = true">
        <span>📤</span>
        <span>上传内容</span>
      </button>
      <div class="search-box">
        <input type="text" placeholder="搜索内容..." v-model="searchQuery">
        <span class="search-icon">🔍</span>
      </div>
    </div>
    
    <div class="tabs">
      <button class="tab-btn" :class="{ active: activeTab === '全部' }" @click="activeTab = '全部'">全部</button>
      <button class="tab-btn" :class="{ active: activeTab === '音乐' }" @click="activeTab = '音乐'">音乐</button>
      <button class="tab-btn" :class="{ active: activeTab === '戏曲' }" @click="activeTab = '戏曲'">戏曲</button>
      <button class="tab-btn" :class="{ active: activeTab === '健康知识' }" @click="activeTab = '健康知识'">健康知识</button>
    </div>
    
    <div class="content-grid">
      <div class="content-card" v-for="item in paginatedContent" :key="item.id">
        <div class="content-thumbnail" :style="{ background: item.color }">
          <span class="content-icon">{{ item.icon }}</span>
        </div>
        <div class="content-info">
          <h4 class="content-title">{{ item.title }}</h4>
          <p class="content-type">{{ item.type }}</p>
          <div class="content-stats">
            <span class="stat">👁️ {{ item.views }}</span>
            <span class="stat">❤️ {{ item.likes }}</span>
          </div>
          <div class="content-actions">
            <button class="btn-edit" @click="editContent(item)">编辑</button>
            <button class="btn-delete" @click="deleteContent(item)">删除</button>
          </div>
        </div>
      </div>
    </div>
    
    <div class="pagination">
      <button class="page-btn" :disabled="currentPage === 1" @click="prevPage">上一页</button>
      <span class="page-info">第 {{ currentPage }} 页，共 {{ totalPages }} 页</span>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="nextPage">下一页</button>
    </div>
    
    <!-- 上传模态框 -->
    <div class="modal" v-if="showUploadModal" @click.self="showUploadModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>上传内容</h3>
          <button class="close-btn" @click="closeUploadModal">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>内容标题</label>
            <input type="text" class="form-input" placeholder="请输入内容标题" v-model="uploadForm.title">
          </div>
          <div class="form-group">
            <label>内容类型</label>
            <select class="form-select" v-model="uploadForm.type">
              <option>音乐</option>
              <option>戏曲</option>
              <option>健康知识</option>
            </select>
          </div>
          <div class="form-group">
            <label>上传文件</label>
            <div class="file-upload">
              <input 
                type="file" 
                id="fileInput"
                class="file-input" 
                accept="audio/*,video/*,image/*" 
                @change="handleFileSelect"
              >
              <label for="fileInput" class="file-label">
                {{ uploadForm.file ? uploadForm.file.name : '点击或拖拽文件到此处上传' }}
              </label>
            </div>
          </div>
          <div class="form-group">
            <label>内容描述</label>
            <textarea class="form-textarea" rows="3" placeholder="请输入内容描述" v-model="uploadForm.description"></textarea>
          </div>
          <div class="form-group">
            <label>标签</label>
            <input type="text" class="form-input" placeholder="请输入标签，用逗号分隔" v-model="uploadForm.tags">
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="closeUploadModal" :disabled="isUploading">取消</button>
          <button class="btn-primary" @click="handleUpload" :disabled="isUploading">
            <span v-if="isUploading">上传中...</span>
            <span v-else>确认上传</span>
          </button>
        </div>
      </div>
    </div>
    
    <!-- 编辑模态框 -->
    <div class="modal" v-if="showEditModal" @click.self="closeEditModal">
      <div class="modal-content">
        <div class="modal-header">
          <h3>编辑内容</h3>
          <button class="close-btn" @click="closeEditModal">✕</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>内容标题</label>
            <input type="text" class="form-input" placeholder="请输入内容标题" v-model="editForm.title">
          </div>
          <div class="form-group">
            <label>内容类型</label>
            <select class="form-select" v-model="editForm.type">
              <option>音乐</option>
              <option>戏曲</option>
              <option>健康知识</option>
            </select>
          </div>
          <div class="form-group">
            <label>内容描述</label>
            <textarea class="form-textarea" rows="3" placeholder="请输入内容描述" v-model="editForm.description"></textarea>
          </div>
          <div class="form-group">
            <label>标签</label>
            <input type="text" class="form-input" placeholder="请输入标签，用逗号分隔" v-model="editForm.tags">
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn-secondary" @click="closeEditModal" :disabled="isEditing">取消</button>
          <button class="btn-primary" @click="handleEdit" :disabled="isEditing">
            <span v-if="isEditing">保存中...</span>
            <span v-else>保存修改</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, reactive } from 'vue'

const searchQuery = ref('')
const currentPage = ref(1)
const itemsPerPage = ref(6) // 每页显示的内容数量
const showUploadModal = ref(false)
const activeTab = ref('全部')

// 上传表单数据
const uploadForm = reactive({
  title: '',
  type: '音乐',
  file: null,
  description: '',
  tags: ''
})

// 上传状态
const isUploading = ref(false)

// 编辑功能
const showEditModal = ref(false)
const currentEditItem = ref(null)

// 编辑表单数据
const editForm = reactive({
  title: '',
  type: '',
  description: '',
  tags: ''
})

// 编辑状态
const isEditing = ref(false)

const content = ref([
  { id: 1, title: '经典老歌合集', type: '音乐', icon: '🎵', color: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)', views: 1234, likes: 567 },
  { id: 2, title: '京剧选段', type: '戏曲', icon: '🎭', color: 'linear-gradient(135deg, #FECACA 0%, #FEE2E2 100%)', views: 856, likes: 345 },
  { id: 3, title: '高血压预防指南', type: '健康知识', icon: '📖', color: 'linear-gradient(135deg, #BFDBFE 0%, #DBEAFE 100%)', views: 2345, likes: 890 },
  { id: 5, title: '养生保健知识', type: '健康知识', icon: '📖', color: 'linear-gradient(135deg, #FDE68A 0%, #FEF3C7 100%)', views: 1876, likes: 678 },
  { id: 6, title: '民歌精选', type: '音乐', icon: '🎵', color: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)', views: 2341, likes: 890 },
])

// 过滤后的内容
const filteredContent = computed(() => {
  let result = content.value
  
  // 根据标签过滤
  if (activeTab.value !== '全部') {
    result = result.filter(item => item.type === activeTab.value)
  }
  
  // 根据搜索词过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(item => 
      item.title.toLowerCase().includes(query) || 
      item.type.toLowerCase().includes(query) ||
      (item.description && item.description.toLowerCase().includes(query)) ||
      (item.tags && item.tags.toLowerCase().includes(query))
    )
  }
  
  return result
})

// 总页数
const totalPages = computed(() => {
  return Math.ceil(filteredContent.value.length / itemsPerPage.value)
})

// 当前页显示的内容
const paginatedContent = computed(() => {
  const startIndex = (currentPage.value - 1) * itemsPerPage.value
  const endIndex = startIndex + itemsPerPage.value
  return filteredContent.value.slice(startIndex, endIndex)
})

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

// 当分类或搜索词改变时，重置到第一页
const resetPage = () => {
  currentPage.value = 1
}

// 监听分类和搜索词的变化
watch(activeTab, () => {
  // 当分类变化时重置页码
  resetPage()
})

watch(searchQuery, () => {
  // 当搜索词变化时重置页码
  resetPage()
})

// 打开编辑模态框
const editContent = (item) => {
  currentEditItem.value = item
  // 填充表单数据
  editForm.title = item.title
  editForm.type = item.type
  editForm.description = item.description || ''
  editForm.tags = item.tags || ''
  showEditModal.value = true
}

// 关闭编辑模态框并重置表单
const closeEditModal = () => {
  showEditModal.value = false
  currentEditItem.value = null
  // 重置表单
  editForm.title = ''
  editForm.type = ''
  editForm.description = ''
  editForm.tags = ''
  isEditing.value = false
}

// 处理编辑保存
const handleEdit = async () => {
  // 验证表单
  if (!editForm.title) {
    alert('请输入内容标题')
    return
  }
  
  try {
    // 设置编辑状态
    isEditing.value = true
    
    // 模拟保存过程（延迟1秒）
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    // 更新内容
    const index = content.value.findIndex(c => c.id === currentEditItem.value.id)
    if (index > -1) {
      // 根据类型设置图标和颜色
      const typeConfig = {
        '音乐': { icon: '🎵', color: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)' },
        '戏曲': { icon: '🎭', color: 'linear-gradient(135deg, #FECACA 0%, #FEE2E2 100%)' },
        '健康知识': { icon: '📖', color: 'linear-gradient(135deg, #BFDBFE 0%, #DBEAFE 100%)' }
      }
      
      const config = typeConfig[editForm.type]
      
      // 更新内容项
      content.value[index] = {
        ...content.value[index],
        title: editForm.title,
        type: editForm.type,
        icon: config.icon,
        color: config.color,
        description: editForm.description,
        tags: editForm.tags
      }
    }
    
    // 关闭模态框
    closeEditModal()
    
    // 显示成功提示
    alert('内容编辑成功')
    
  } catch (error) {
    console.error('编辑失败:', error)
    alert('编辑失败，请稍后重试')
  } finally {
    // 重置编辑状态
    isEditing.value = false
  }
}

const deleteContent = (item) => {
  if (confirm(`确定要删除内容"${item.title}"吗？`)) {
    const index = content.value.findIndex(c => c.id === item.id)
    if (index > -1) {
      content.value.splice(index, 1)
    }
  }
}

// 处理文件选择
const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    uploadForm.file = file
  }
}

// 关闭上传模态框并重置表单
const closeUploadModal = () => {
  showUploadModal.value = false
  // 重置表单
  uploadForm.title = ''
  uploadForm.type = '音乐'
  uploadForm.file = null
  uploadForm.description = ''
  uploadForm.tags = ''
  isUploading.value = false
}

// 处理上传
const handleUpload = async () => {
  // 验证表单
  if (!uploadForm.title) {
    alert('请输入内容标题')
    return
  }
  
  if (!uploadForm.file) {
    alert('请选择要上传的文件')
    return
  }
  
  try {
    // 设置上传状态
    isUploading.value = true
    
    // 模拟上传过程（延迟2秒）
    await new Promise(resolve => setTimeout(resolve, 2000))
    
    // 生成新内容的ID
    const newId = Math.max(...content.value.map(item => item.id), 0) + 1
    
    // 根据类型设置图标和颜色
    const typeConfig = {
      '音乐': { icon: '🎵', color: 'linear-gradient(135deg, #A8B5C2 0%, #9CA3AF 100%)' },
      '戏曲': { icon: '🎭', color: 'linear-gradient(135deg, #FECACA 0%, #FEE2E2 100%)' },
      '健康知识': { icon: '📖', color: 'linear-gradient(135deg, #BFDBFE 0%, #DBEAFE 100%)' }
    }
    
    const config = typeConfig[uploadForm.type]
    
    // 创建新内容
    const newContent = {
      id: newId,
      title: uploadForm.title,
      type: uploadForm.type,
      icon: config.icon,
      color: config.color,
      views: 0,
      likes: 0
    }
    
    // 添加到内容列表
    content.value.unshift(newContent)
    
    // 关闭模态框
    closeUploadModal()
    
    // 显示成功提示
    alert('内容上传成功')
    
  } catch (error) {
    console.error('上传失败:', error)
    alert('上传失败，请稍后重试')
  } finally {
    // 重置上传状态
    isUploading.value = false
  }
}
</script>

<style scoped>
.content-management {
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

.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 24px;
  border-bottom: 2px solid #e2e8f0;
}

.tab-btn {
  padding: 12px 24px;
  background: none;
  border: none;
  border-bottom: 3px solid transparent;
  font-size: 15px;
  color: #718096;
  cursor: pointer;
  transition: all 0.3s;
}

.tab-btn.active {
  color: #6B7280;
  border-bottom-color: #A8B5C2;
  font-weight: 600;
}

.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 24px;
}

.content-card {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s;
}

.content-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.content-thumbnail {
  height: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.content-icon {
  font-size: 48px;
}

.content-info {
  padding: 16px;
}

.content-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #2d3748;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.content-type {
  font-size: 13px;
  color: #718096;
  margin-bottom: 12px;
}

.content-stats {
  display: flex;
  gap: 16px;
  margin-bottom: 12px;
}

.stat {
  font-size: 13px;
  color: #718096;
}

.content-actions {
  display: flex;
  gap: 8px;
}

.btn-edit, .btn-delete {
  flex: 1;
  padding: 8px;
  border: none;
  border-radius: 6px;
  font-size: 13px;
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
  border: 2px dashed #e2e8f0;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.file-upload {
  position: relative;
  border: 2px dashed #e2e8f0;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.file-upload:hover {
  border-color: #A8B5C2;
  background: #F9FAFB;
}

.file-input {
  display: none;
}

.file-label {
  display: block;
  width: 100%;
  height: 100%;
  cursor: pointer;
  font-size: 14px;
  color: #718096;
}

.file-label:hover {
  color: #A8B5C2;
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
