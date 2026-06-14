<template>
  <view class="page-video-detail">
    <view class="status-bar-placeholder"></view>
    
    <view class="page-header" :class="{ 'header-scroll': isScroll }">
      <view class="header-btn" @click="goBack">
        <text class="back-icon">←</text>
      </view>
      <text class="header-title">实时画面</text>
      <view class="header-btn" @click="gotoVideoSetting">
        <text class="setting-icon">⚙️</text>
      </view>
    </view>

    <scroll-view 
      class="content-scroll" 
      scroll-y 
      @scroll="onScroll"
      scroll-with-animation
      :style="{ height: scrollViewHeight + 'px' }"
    >
      <view class="video-player-card">
        <view class="video-container" @click="toggleVideoPlay">
          <image 
            class="video-player" 
            :src="currentVideoUrl"
            mode="aspectFill"
            v-if="isVideoPlaying"
            @error="onVideoError"
          ></image>
          
          <image 
            class="video-placeholder" 
            src="/static/images/camera-placeholder.png" 
            mode="aspectFill"
            v-else
          ></image>
          
          <view class="video-play-btn" v-if="!isVideoPlaying">
            <text class="play-icon">▶</text>
          </view>
          
          <view class="live-tag" v-if="isVideoPlaying">
            <view class="status-dot pulse"></view>
            <text class="live-text">LIVE</text>
          </view>
        </view>
      </view>

      <view class="camera-info-card">
        <view class="info-header">
          <text class="info-title">设备状态</text>
          <text class="info-value online">● 已连接</text>
        </view>
        <view class="info-grid">
          <view class="info-item">
            <text class="info-label">设备名称</text>
            <text class="info-value">{{ cameraName }}</text>
          </view>
          <view class="info-item">
            <text class="info-label">实时画质</text>
            <text class="info-value">{{ videoQuality }}</text>
          </view>
        </view>
      </view>

      <view class="quality-setting-card">
        <view class="setting-header">
          <text class="setting-title">切换画质</text>
        </view>
        <view class="quality-options">
          <view 
            class="quality-option" 
            v-for="(quality, index) in qualityOptions" 
            :key="index"
            @click="changeQuality(quality)"
            :class="{ 'active': videoQuality === quality.name }"
          >
            <view>
              <text class="quality-name">{{ quality.name }}</text>
              <text class="quality-desc">{{ quality.desc }}</text>
            </view>
            <view class="check-icon" v-if="videoQuality === quality.name">✓</view>
          </view>
        </view>
      </view>
    </scroll-view>

    <custom-tabbar />
  </view>
</template>

<script setup>
import customTabbar from '@/components/custom-tabbar/custom-tabbar.vue';
import { ref, onMounted, onUnmounted } from 'vue';

// --- 配置区 ---
// 重要：真机调试请将 localhost 改为电脑的局域网 IP (如 192.168.x.x)
const BASE_VIDEO_URL = 'http://localhost:5000/video_feed'; 
const BASE_AUDIO_URL = 'http://localhost:5001/audio';

// 响应式数据
const isScroll = ref(false);
const scrollViewHeight = ref(0);
const cameraName = ref('客厅摄像头A102');
const videoQuality = ref('高清 1080P');
const isVideoPlaying = ref(false);
const currentVideoUrl = ref(''); // 实际赋值给 image 的 URL

let audioContext = null;

const qualityOptions = ref([
  { name: '流畅 480P', desc: '省流量 · 低延迟' },
  { name: '高清 1080P', desc: '清晰 · 耗流量' }
]);

// 页面加载计算高度
onMounted(() => {
  try {
    const systemInfo = uni.getSystemInfoSync();
    const screenHeight = systemInfo.windowHeight;
    const statusBarH = systemInfo.statusBarHeight || 0;
    const navBarH = 44; // px
    const tabBarH = 50; // px
    scrollViewHeight.value = screenHeight - statusBarH - navBarH - tabBarH;
  } catch (e) {
    scrollViewHeight.value = 600;
  }
});

onUnmounted(() => {
  stopAudio();
});

// 视频错误处理
const onVideoError = (e) => {
  console.error("视频加载失败:", e);
  uni.showToast({ title: '无法连接到视频服务器', icon: 'none' });
  isVideoPlaying.value = false;
  currentVideoUrl.value = '';
};

// 播放/暂停控制
const toggleVideoPlay = () => {
  if (!isVideoPlaying.value) {
    // 开始播放：增加时间戳防止缓存
    currentVideoUrl.value = `${BASE_VIDEO_URL}?t=${new Date().getTime()}`;
    isVideoPlaying.value = true;
    startAudio();
  } else {
    // 停止播放：清空地址断开连接
    currentVideoUrl.value = '';
    isVideoPlaying.value = false;
    stopAudio();
  }
};

const startAudio = () => {
  if (!window.AudioContext && !window.webkitAudioContext) return;
  if (!audioContext) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
  } else if (audioContext.state === 'suspended') {
    audioContext.resume();
  }
  // 注意：fetch 解析流逻辑较复杂，建议后端直接提供标准音频流
  console.log('音频服务尝试连接...');
};

const stopAudio = () => {
  if (audioContext) {
    audioContext.close();
    audioContext = null;
  }
};

const changeQuality = (quality) => {
  videoQuality.value = quality.name;
  if (isVideoPlaying.value) {
    // 切换画质时重连流
    currentVideoUrl.value = `${BASE_VIDEO_URL}?quality=${quality.name}&t=${new Date().getTime()}`;
  }
  uni.showToast({ title: `已切换至 ${quality.name}`, icon: 'none' });
};

const onScroll = (e) => {
  isScroll.value = e.detail.scrollTop > 20;
};

const goBack = () => uni.navigateBack();
const gotoVideoSetting = () => uni.showToast({ title: '设置功能开发中', icon: 'none' });
</script>

<style scoped>
/* 保持原有样式，仅优化布局细节 */
.page-video-detail {
  width: 100%;
  height: 100vh;
  background-color: #f8fafc;
  overflow: hidden;
}

.status-bar-placeholder {
  height: var(--status-bar-height);
  background: linear-gradient(135deg, #3b82f6 0%, #4f46e5 100%);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 30rpx;
  background: linear-gradient(135deg, #3b82f6 0%, #4f46e5 100%);
  color: #fff;
  height: 88rpx;
}

.header-title { font-size: 32rpx; font-weight: bold; }

.header-btn {
  width: 64rpx;
  height: 64rpx;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.content-scroll {
  padding: 20rpx;
  box-sizing: border-box;
}

.video-player-card {
  background: #000;
  border-radius: 24rpx;
  overflow: hidden;
  margin-bottom: 30rpx;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.1);
}

.video-container {
  width: 100%;
  aspect-ratio: 16/9;
  position: relative;
}

.video-player, .video-placeholder {
  width: 100%;
  height: 100%;
}

.video-play-btn {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: rgba(0,0,0,0.5);
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.play-icon { color: #fff; font-size: 60rpx; }

.live-tag {
  position: absolute;
  top: 20rpx;
  left: 20rpx;
  background: rgba(239, 68, 68, 0.8);
  padding: 4rpx 16rpx;
  border-radius: 8rpx;
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.live-text { color: #fff; font-size: 20rpx; font-weight: bold; }

.status-dot { width: 10rpx; height: 10rpx; background: #fff; border-radius: 50%; }
.pulse { animation: pulse 1.5s infinite; }

@keyframes pulse {
  0% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.5); opacity: 0.5; }
  100% { transform: scale(1); opacity: 1; }
}

.camera-info-card, .quality-setting-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 30rpx;
  margin-bottom: 20rpx;
}

.info-header { display: flex; justify-content: space-between; margin-bottom: 20rpx; }
.info-title { font-weight: bold; color: #1e293b; }
.info-grid { display: flex; gap: 40rpx; }
.info-label { font-size: 24rpx; color: #64748b; margin-bottom: 4rpx; display: block;}
.info-value { font-size: 26rpx; color: #1e293b; }
.online { color: #22c55e; }

.quality-options { display: flex; flex-direction: column; gap: 20rpx; }
.quality-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24rpx;
  background: #f8fafc;
  border-radius: 16rpx;
}
.quality-option.active { border: 2rpx solid #3b82f6; background: #eff6ff; }
.quality-name { font-size: 28rpx; font-weight: bold; color: #1e293b; display: block; }
.quality-desc { font-size: 22rpx; color: #64748b; }
.check-icon { color: #3b82f6; font-weight: bold; }
</style>