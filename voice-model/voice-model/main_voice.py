"""
语音助手主程序
"""

from agents.dialogue_agent import DialogueAgent
from agents.task_agent import TaskAgent
from agents.orchestrator import OrchestratorAgent
from agents.perception_agent import PerceptionAgent
from core.voice_bot import VoiceBot
from config import API_KEY

# 工具导入
from tools.call_tool import make_video_call, make_voice_call, send_message
from tools.fall_detection_tool import check_fall_detection, start_continuous_monitoring
from tools.emotion_detection_tool import detect_user_emotion
from tools.time_tool import query_beijing_time, query_date_info

def main():
    print("=" * 60)
    print("🎙️  语音助手")
    print("=" * 60)
    
    # 检查 API Key
    if not API_KEY:
        print("\n❌ 错误：API Key 未配置！")
        print("请在 config.py 中设置 API_KEY")
        return
    
    print(f"\n✅ 使用硅基流动 API Key: {API_KEY[:20]}...")
    print("✅ 使用本地 Whisper 进行语音识别")
    
    # 创建 Agent
    dialogue_agent = DialogueAgent(api_key=API_KEY)
    task_agent = TaskAgent()
    orchestrator = OrchestratorAgent(dialogue_agent, task_agent)

    # 注册工具
    print("📦 注册工具...")
    task_agent.register_tool("make_video_call", "发起视频通话", make_video_call)
    task_agent.register_tool("make_voice_call", "发起语音通话", make_voice_call)
    task_agent.register_tool("send_message", "发送消息", send_message)
    task_agent.register_tool("check_fall_detection", "检测摔倒", check_fall_detection)
    task_agent.register_tool("start_continuous_monitoring", "持续摔倒监控", start_continuous_monitoring)
    task_agent.register_tool("detect_user_emotion", "检测用户情绪", detect_user_emotion)
    task_agent.register_tool("query_beijing_time", "查询当前时间", query_beijing_time)
    task_agent.register_tool("query_date_info", "查询日期信息（支持：下周三是几号、今年什么时候过节、春节是几号等）", query_date_info)
    
    # 导入菜谱工具
    from tools.recipe_tool import (
        search_recipe_by_name, search_recipe_by_ingredient, recommend_random_recipe,
        get_next_step, get_previous_step, repeat_current_step, get_recipe_status, cancel_recipe,
        jump_to_step,
        filter_recipes_by_difficulty, filter_recipes_by_tag, filter_recipes_by_time
    )
    task_agent.register_tool("search_recipe_by_name", "查询菜谱做法（参数：菜名，如'西红柿炒鸡蛋'）", search_recipe_by_name)
    task_agent.register_tool("search_recipe_by_ingredient", "查询包含某食材的菜谱（参数：食材名，如'鸡蛋'）", search_recipe_by_ingredient)
    task_agent.register_tool("recommend_random_recipe", "随机推荐一道菜", recommend_random_recipe)
    task_agent.register_tool("get_next_step", "获取做菜的下一步", get_next_step)
    task_agent.register_tool("get_previous_step", "获取做菜的上一步", get_previous_step)
    task_agent.register_tool("repeat_current_step", "重复当前步骤", repeat_current_step)
    task_agent.register_tool("get_recipe_status", "查询当前做菜进度", get_recipe_status)
    task_agent.register_tool("cancel_recipe", "取消当前菜谱", cancel_recipe)
    task_agent.register_tool("jump_to_step", "跳转到指定步骤（参数：步骤号，如'2'或'第三步'）", jump_to_step)
    task_agent.register_tool("filter_recipes_by_difficulty", "按难度筛选菜谱（参数：简单、中等、困难）", filter_recipes_by_difficulty)
    task_agent.register_tool("filter_recipes_by_tag", "按标签筛选菜谱（参数：川菜、粤菜、汤菜、凉菜、素菜、快手菜等）", filter_recipes_by_tag)
    task_agent.register_tool("filter_recipes_by_time", "按时间筛选菜谱（参数：时间分钟数，如'10'或'半小时'）", filter_recipes_by_time)
    
    # 导入天气工具
    from tools.weather_tool import get_weather
    task_agent.register_tool("get_weather", "查询天气（参数：城市名称，不传参数则自动定位当前城市）", get_weather)
    
    # 导入新闻工具
    from tools.news_tool import query_news, get_news_detail, get_more_news, switch_news_source
    task_agent.register_tool("query_news", "查询今日热点新闻（返回前5条）", query_news)
    task_agent.register_tool("get_news_detail", '获取指定新闻的详情（参数：新闻序号，如"1"或"第一条"）', get_news_detail)
    task_agent.register_tool("get_more_news", "获取更多新闻（下一批5条）", get_more_news)
    task_agent.register_tool("switch_news_source", "切换新闻源（切换到其他新闻网站）", switch_news_source)
    
    # 导入音乐工具
    from tools.music_tool import list_music_categories, list_songs_in_category, play_music, stop_music, pause_music, resume_music, get_current_song, play_next_song, play_previous_song
    task_agent.register_tool("list_music_categories", "列出所有可用的音乐类别", list_music_categories)
    task_agent.register_tool("list_songs_in_category", '列出指定类别的歌曲（参数：类别名称或序号，如"流行"或"1"）', list_songs_in_category)
    task_agent.register_tool("play_music", '播放指定的歌曲（参数：歌曲序号或名称，如"1"或"晴天"）', play_music)
    task_agent.register_tool("stop_music", "停止播放音乐", stop_music)
    task_agent.register_tool("pause_music", "暂停播放音乐", pause_music)
    task_agent.register_tool("resume_music", "继续播放音乐", resume_music)
    task_agent.register_tool("get_current_song", "获取当前播放的歌曲信息", get_current_song)
    task_agent.register_tool("play_next_song", "播放下一首歌曲", play_next_song)
    task_agent.register_tool("play_previous_song", "播放上一首歌曲", play_previous_song)
    
    # 导入听书工具
    from tools.audiobook_tool import (
        list_categories, list_books_in_category, list_books, 
        start_reading, pause_reading, resume_reading, 
        next_chapter, previous_chapter, jump_to_chapter, get_reading_status, stop_reading
    )
    task_agent.register_tool("list_categories", "列出书籍分类（科幻、古典、现代等）", list_categories)
    task_agent.register_tool("list_books_in_category", '列出指定分类下的书籍（参数：分类名，如"科幻"、"古典"）', list_books_in_category)
    task_agent.register_tool("list_books", "列出可用的书籍", list_books)
    task_agent.register_tool("start_reading", '开始听书（参数：书名，如"三体"）', start_reading)
    task_agent.register_tool("pause_reading", "暂停听书", pause_reading)
    task_agent.register_tool("resume_reading", "继续听书", resume_reading)
    task_agent.register_tool("next_chapter", "下一章", next_chapter)
    task_agent.register_tool("previous_chapter", "上一章", previous_chapter)
    task_agent.register_tool("jump_to_chapter", '跳转到指定章节（参数：章节编号，如"3"、"第三章"、"第5章"）', jump_to_chapter)
    task_agent.register_tool("get_reading_status", "查询当前听书进度", get_reading_status)
    task_agent.register_tool("stop_reading", "停止听书", stop_reading)

    # 测试连接
    print("🔍 测试 LLM 连接...")
    if not orchestrator.test_connection():
        print("❌ LLM 连接失败！请检查 API Key")
        return
    
    print("✅ LLM 连接成功！")
    
    # 创建 VoiceBot（只负责 I/O）
    voice_bot = VoiceBot(
        orchestrator=orchestrator,
        api_key=API_KEY,
        asr_provider="local_whisper"
    )

    print("\n✅ 初始化完成！")
    print("=" * 60)
    print("💡 提示：")
    print("  - 说'小助手'唤醒助手")
    print("  - 唤醒后 60 秒无回复自动休眠并提示")
    print("  - 说'再见'、'你别说了'等可主动休眠")
    print("=" * 60)

    # 创建 PerceptionAgent（负责唤醒词识别和事件触发）
    perception_agent = PerceptionAgent(
        voice_bot=voice_bot,
        orchestrator=orchestrator,
        dialogue_agent=dialogue_agent,
        wake_word="小助手",
        no_response_timeout=60
    )

    # 开始监听唤醒词
    perception_agent.listen_for_wake()

if __name__ == "__main__":
    main()
