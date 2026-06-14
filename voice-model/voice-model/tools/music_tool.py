"""
音乐播放工具
支持按类别播放音乐
"""

import os
import pygame
from pathlib import Path
import threading


# 音乐类别和对应的文件夹
MUSIC_CATEGORIES = {
    "流行": "pop",
    "古典": "classical",
    "摇滚": "rock",
    "民谣": "folk",
    "轻音乐": "light",
    "电子": "electronic",
    "爵士": "jazz",
    "说唱": "rap"
}

# 音乐库根目录
MUSIC_ROOT = "music_library"

# 全局播放器状态
_player_state = {
    "initialized": False,
    "playing": False,
    "current_song": None,
    "current_category": None,
    "channel": None,  # 音乐专用通道
    "song_list": [],  # 当前类别的歌曲列表
    "category_list": []  # 可用的类别列表
}


def init_player():
    """初始化音乐播放器"""
    global _player_state
    
    if not _player_state["initialized"]:
        try:
            # 确保 pygame.mixer 已初始化
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            
            # 设置通道数（确保有足够的通道）
            pygame.mixer.set_num_channels(8)
            
            # 为音乐分配一个专用通道（通道 7）
            _player_state["channel"] = pygame.mixer.Channel(7)
            _player_state["initialized"] = True
            
            print("🎵 音乐播放器初始化成功")
        except Exception as e:
            print(f"❌ 音乐播放器初始化失败: {e}")
            return False
    
    return True


def list_music_categories(params=None):
    """
    列出所有可用的音乐类别
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 音乐类别列表
    """
    global _player_state
    
    try:
        print("\n🎵 列出音乐类别...")
        
        # 检查音乐库是否存在
        if not os.path.exists(MUSIC_ROOT):
            return "抱歉，音乐库还未设置。请先在项目目录下创建 music_library 文件夹，并按类别添加音乐文件。"
        
        # 检查哪些类别有音乐文件
        available_categories = []
        for category_name, folder_name in MUSIC_CATEGORIES.items():
            category_path = os.path.join(MUSIC_ROOT, folder_name)
            if os.path.exists(category_path):
                # 检查是否有音乐文件
                music_files = [f for f in os.listdir(category_path) 
                              if f.endswith(('.mp3', '.wav', '.ogg', '.flac'))]
                if music_files:
                    available_categories.append({
                        "name": category_name,
                        "folder": folder_name,
                        "count": len(music_files)
                    })
        
        if not available_categories:
            return "抱歉，音乐库中还没有音乐文件。请在 music_library 文件夹中按类别添加音乐。"
        
        # 保存类别列表
        _player_state["category_list"] = available_categories
        
        # 构建回复
        response = "为你推荐以下音乐类别：\n"
        for i, category in enumerate(available_categories, 1):
            response += f"{i}. {category['name']}（{category['count']}首）\n"
        
        response += '\n你可以说序号或类别名称，比如"1"或"流行"，我就为你列出歌单。'
        
        print(f"✅ 找到 {len(available_categories)} 个音乐类别")
        return response
    
    except Exception as e:
        print(f"❌ 列出音乐类别失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，列出音乐类别出现错误：{str(e)}"


def list_songs_in_category(category_input):
    """
    列出指定类别的所有歌曲
    
    Args:
        category_input: 类别名称或序号（如"流行"、"1"）
        
    Returns:
        str: 歌曲列表
    """
    global _player_state
    
    try:
        print(f"\n🎵 列出类别歌曲: {category_input}")
        
        # 谐音修正映射表
        homophone_map = {
            "留学": "流行",
            "刘星": "流行",
            "流星": "流行",
            "六星": "流行",
            "古点": "古典",
            "顾典": "古典",
            "要滚": "摇滚",
            "姚滚": "摇滚",
            "民摇": "民谣",
            "明谣": "民谣",
            "青音乐": "轻音乐",
            "清音乐": "轻音乐",
            "点子": "电子",
            "殿子": "电子",
            "觉士": "爵士",
            "说场": "说唱",
            "说畅": "说唱",
        }
        
        # 修正谐音错误
        category_input_str = str(category_input).strip()
        if category_input_str in homophone_map:
            original_input = category_input_str
            category_input_str = homophone_map[category_input_str]
            print(f"🔧 修正谐音: {original_input} → {category_input_str}")
        
        # 解析类别输入
        category_name = None
        folder_name = None
        
        # 尝试作为序号解析
        if category_input_str.isdigit():
            index = int(category_input_str) - 1
            if 0 <= index < len(_player_state["category_list"]):
                category_info = _player_state["category_list"][index]
                category_name = category_info["name"]
                folder_name = category_info["folder"]
        
        # 尝试作为类别名称解析
        if not category_name:
            for cat_name, folder in MUSIC_CATEGORIES.items():
                if category_input_str in cat_name or cat_name in category_input_str:
                    category_name = cat_name
                    folder_name = folder
                    break
        
        if not category_name or not folder_name:
            return f'抱歉，没有找到"{category_input}"这个音乐类别。你可以说"列出音乐类别"查看可用的类别。'
        
        # 获取该类别的所有音乐文件
        category_path = os.path.join(MUSIC_ROOT, folder_name)
        if not os.path.exists(category_path):
            return f"抱歉，{category_name}音乐库还未设置。"
        
        music_files = [f for f in os.listdir(category_path) 
                      if f.endswith(('.mp3', '.wav', '.ogg', '.flac'))]
        
        if not music_files:
            return f"抱歉，{category_name}类别中还没有音乐文件。"
        
        # 保存歌曲列表
        _player_state["song_list"] = [
            {
                "name": os.path.splitext(f)[0],
                "file": f,
                "path": os.path.join(category_path, f)
            }
            for f in music_files
        ]
        _player_state["current_category"] = category_name
        
        # 构建回复
        response = f"{category_name}音乐歌单（共{len(music_files)}首）：\n"
        for i, song in enumerate(_player_state["song_list"], 1):
            response += f"{i}. {song['name']}\n"
        
        response += '\n你可以说序号或歌曲名称，比如"1"或"晴天"，我就为你播放。'
        
        print(f"✅ 列出 {len(music_files)} 首歌曲")
        return response
    
    except Exception as e:
        print(f"❌ 列出歌曲失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，列出歌曲出现错误：{str(e)}"


def play_music(song_input):
    """
    播放指定的歌曲
    
    Args:
        song_input: 歌曲序号或名称（如"1"、"晴天"）
        
    Returns:
        str: 播放结果
    """
    global _player_state
    
    try:
        print(f"\n🎵 准备播放歌曲: {song_input}")
        
        # 初始化播放器
        if not init_player():
            return "抱歉，音乐播放器初始化失败。"
        
        # 检查是否有歌曲列表
        if not _player_state["song_list"]:
            return '请先说"列出音乐类别"选择类别，然后选择歌曲。'
        
        # 解析歌曲输入
        song_info = None
        
        # 尝试作为序号解析
        if str(song_input).strip().isdigit():
            index = int(song_input) - 1
            if 0 <= index < len(_player_state["song_list"]):
                song_info = _player_state["song_list"][index]
        
        # 尝试作为歌曲名称解析
        if not song_info:
            for song in _player_state["song_list"]:
                if song_input in song["name"] or song["name"] in song_input:
                    song_info = song
                    break
        
        if not song_info:
            return f'抱歉，没有找到"{song_input}"这首歌。你可以说"列出歌单"查看可用的歌曲。'
        
        # 停止当前播放
        if _player_state["playing"] and _player_state["channel"]:
            _player_state["channel"].stop()
        
        # 加载音乐为 Sound 对象
        try:
            sound = pygame.mixer.Sound(song_info["path"])
            
            # 在专用通道播放（循环播放）
            _player_state["channel"].play(sound, loops=-1)
            
            # 更新状态
            _player_state["playing"] = True
            _player_state["current_song"] = song_info["name"]
            
            # 🔥 设置全局播放状态
            try:
                from core.playback_state import playback_state
                playback_state.set_playing('music', f"{_player_state['current_category']}音乐：{song_info['name']}")
            except Exception as e:
                print(f"⚠️  设置播放状态失败: {e}")
            
            print(f"✅ 正在播放: {song_info['name']}")
            return f"好的，为你播放{_player_state['current_category']}音乐：{song_info['name']}。"
            
        except pygame.error as e:
            print(f"❌ 加载音乐文件失败: {e}")
            return f"抱歉，无法播放该音乐文件。可能文件格式不支持或文件损坏。"
    
    except Exception as e:
        print(f"❌ 播放音乐失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，播放音乐出现错误：{str(e)}"


def stop_music(params=None):
    """
    停止播放音乐
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 停止结果
    """
    global _player_state
    
    try:
        print("\n🎵 停止播放音乐...")
        
        if not _player_state["initialized"]:
            return "当前没有播放音乐。"
        
        if not _player_state["playing"]:
            return "当前没有播放音乐。"
        
        # 停止播放
        if _player_state["channel"]:
            _player_state["channel"].stop()
        
        # 更新状态
        song_name = _player_state["current_song"]
        _player_state["playing"] = False
        _player_state["current_song"] = None
        _player_state["current_category"] = None
        
        # 🔥 清除全局播放状态
        try:
            from core.playback_state import playback_state
            playback_state.clear()
        except Exception as e:
            print(f"⚠️  清除播放状态失败: {e}")
        
        print("✅ 已停止播放")
        return "好的，已停止播放音乐。"
    
    except Exception as e:
        print(f"❌ 停止音乐失败: {e}")
        return f"抱歉，停止音乐出现错误：{str(e)}"


def pause_music(params=None):
    """
    暂停播放音乐
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 暂停结果
    """
    global _player_state
    
    try:
        print("\n🎵 暂停播放音乐...")
        
        if not _player_state["playing"]:
            return "当前没有播放音乐。"
        
        # 暂停播放
        if _player_state["channel"]:
            _player_state["channel"].pause()
        
        print("✅ 已暂停播放")
        return "好的，已暂停播放。"
    
    except Exception as e:
        print(f"❌ 暂停音乐失败: {e}")
        return f"抱歉，暂停音乐出现错误：{str(e)}"


def resume_music(params=None):
    """
    继续播放音乐
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 继续播放结果
    """
    global _player_state
    
    try:
        print("\n🎵 继续播放音乐...")
        
        if not _player_state["playing"]:
            return '当前没有播放音乐。你可以说"播放音乐"来开始播放。'
        
        # 继续播放
        if _player_state["channel"]:
            _player_state["channel"].unpause()
        
        print("✅ 已继续播放")
        return "好的，继续播放。"
    
    except Exception as e:
        print(f"❌ 继续播放失败: {e}")
        return f"抱歉，继续播放出现错误：{str(e)}"


def get_current_song(params=None):
    """
    获取当前播放的歌曲信息
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 当前歌曲信息
    """
    global _player_state
    
    try:
        if not _player_state["playing"] or not _player_state["current_song"]:
            return "当前没有播放音乐。"
        
        song_name = os.path.splitext(_player_state["current_song"])[0]
        category = _player_state["current_category"]
        
        return f"正在播放{category}音乐：{song_name}。"
    
    except Exception as e:
        print(f"❌ 获取当前歌曲失败: {e}")
        return "抱歉，无法获取当前歌曲信息。"


# ============ 测试代码 ============

if __name__ == "__main__":
    print("=" * 60)
    print("音乐播放工具测试")
    print("=" * 60)
    
    # 测试1: 列出音乐类别
    print("\n测试1: 列出音乐类别")
    print("-" * 60)
    result = list_music_categories()
    print(f"\n结果:\n{result}")
    
    # 测试2: 列出歌曲
    print("\n" + "=" * 60)
    print("测试2: 列出流行音乐歌曲")
    print("-" * 60)
    result = list_songs_in_category("流行")
    print(f"\n结果:\n{result}")
    
    # 测试3: 播放歌曲
    print("\n" + "=" * 60)
    print("测试3: 播放第一首歌")
    print("-" * 60)
    result = play_music("1")
    print(f"\n结果:\n{result}")
    
    # 等待用户输入
    if _player_state["playing"]:
        input("\n按回车键停止播放...")
        result = stop_music()
        print(f"\n结果:\n{result}")


def play_next_song(params=None):
    """
    播放下一首歌曲
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 播放结果
    """
    global _player_state
    
    try:
        print("\n🎵 播放下一首...")
        
        # 检查是否有歌曲列表
        if not _player_state["song_list"]:
            return '请先说"列出音乐类别"选择类别。'
        
        # 找到当前歌曲的索引
        current_index = -1
        for i, song in enumerate(_player_state["song_list"]):
            if song["name"] == _player_state["current_song"]:
                current_index = i
                break
        
        # 计算下一首的索引（循环）
        next_index = (current_index + 1) % len(_player_state["song_list"])
        
        # 播放下一首
        return play_music(str(next_index + 1))
    
    except Exception as e:
        print(f"❌ 播放下一首失败: {e}")
        return f"抱歉，播放下一首出现错误：{str(e)}"


def play_previous_song(params=None):
    """
    播放上一首歌曲
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 播放结果
    """
    global _player_state
    
    try:
        print("\n🎵 播放上一首...")
        
        # 检查是否有歌曲列表
        if not _player_state["song_list"]:
            return '请先说"列出音乐类别"选择类别。'
        
        # 找到当前歌曲的索引
        current_index = -1
        for i, song in enumerate(_player_state["song_list"]):
            if song["name"] == _player_state["current_song"]:
                current_index = i
                break
        
        # 计算上一首的索引（循环）
        previous_index = (current_index - 1) % len(_player_state["song_list"])
        
        # 播放上一首
        return play_music(str(previous_index + 1))
    
    except Exception as e:
        print(f"❌ 播放上一首失败: {e}")
        return f"抱歉，播放上一首出现错误：{str(e)}"
