"""
感知层 Agent（LLM 语义事件判断版）
- 负责：
  1. 唤醒词监听
  2. ASR 转文本
  3. LLM 语义事件分类（只做判断，不执行）
  4. 事件驱动流程（摔倒 / 情绪 / 对话）
"""

import time
from agents.base_agent import BaseAgent


class PerceptionAgent(BaseAgent):
    """
    感知层 Agent（事件判断中枢）
    """

    def __init__(
        self,
        voice_bot,
        orchestrator,
        dialogue_agent,
        wake_word="小助手",
        no_response_timeout=60
    ):
        super().__init__("PerceptionAgent")

        self.voice_bot = voice_bot
        self.orchestrator = orchestrator
        self.dialogue_agent = dialogue_agent

        self.wake_word = wake_word
        self.no_response_timeout = no_response_timeout  # 无回复超时时间

    # ==================================================
    # 主循环
    # ==================================================

    def listen_for_wake(self):
        print(f"🎙️ 监听唤醒词: {self.wake_word}")
        self.voice_bot.recorder.start_stream()

        is_awake = False
        last_activity = time.time()
        last_user_input = time.time()
        pending_command = None  # 🔥 保存打断后的待处理命令

        try:
            print("🎤 等待说话...")
            
            while True:
                # -------------------------------
                # 检查无回复超时（已唤醒状态）
                # -------------------------------
                if is_awake and (time.time() - last_user_input > self.no_response_timeout):
                    print(f"⏰ {self.no_response_timeout}秒无回复，自动休眠")
                    self._play_sleep_notification()
                    is_awake = False
                    continue
                
                # 🔥 检查是否有待处理的打断命令
                if pending_command:
                    text = pending_command
                    pending_command = None
                    print(f"🔄 处理打断命令: {text}")
                else:
                    audio = self.voice_bot.record_until_silence(
                        max_duration=5,  # 增加最大录音时长
                        silence_duration=1.2,  # 增加静音检测时长，避免句子中间停顿被截断
                        min_speech_duration=0.3  # 🔥 降低最小说话时长，避免误判
                    )
                    if not audio:
                        continue

                    print("🔄 正在识别...")
                    text = self.voice_bot.recognize_speech(audio)
                    if not text:
                        print("⚠️  识别失败或无内容")
                        continue
                    
                    # 清理识别结果
                    text = text.strip()
                    if not text:
                        print("⚠️  识别结果为空")
                        continue
                    
                    # 🔥 过滤系统回声
                    if self._is_system_echo(text):
                        print(f"🔇 检测到系统回声，忽略: {text[:50]}...")
                        continue

                # -------------------------------
                # 唤醒判断
                # -------------------------------
                if not is_awake:
                    print(f"🧪 [IDLE ASR] 用户说: {text}")
                    if self._is_wake_word(text):
                        is_awake = True
                        last_activity = time.time()
                        last_user_input = time.time()
                        self._play_wake_sound()
                        print("✨ 已唤醒")
                    continue

                # 更新用户输入时间
                last_user_input = time.time()

                # -------------------------------
                # 检查是否是告别/休眠意图
                # -------------------------------
                if self._is_goodbye_intent(text):
                    print("👋 用户表达告别意图，准备休眠")
                    response = self._handle_goodbye()
                    print(f"💬 AI: {response}")
                    audio_out = self.voice_bot.tts_synthesize(response)
                    self.voice_bot.play_audio(audio_out)
                    is_awake = False
                    print("💤 已休眠，等待唤醒...")
                    continue

                # -------------------------------
                # 检查是否是音乐控制命令（快速检测）
                # -------------------------------
                music_command = self._detect_music_command(text)
                if music_command:
                    print(f"🎵 检测到音乐控制命令: {music_command}")
                    # 直接映射到对应的工具调用
                    command_map = {
                        "pause": "暂停",
                        "resume": "继续播放",
                        "stop": "停止播放",
                        "next": "下一首",
                        "previous": "上一首"
                    }
                    mapped_text = command_map.get(music_command, text)
                    print(f"📝 用户说: {text} → 映射为: {mapped_text}")
                    response = self.orchestrator.handle(mapped_text)
                else:
                    # -------------------------------
                    # 已唤醒 → 语义事件判断
                    # -------------------------------
                    print(f"📝 用户说: {text}")
                    print("🤔 语义分析中...")

                    event_type = self._classify_event(text)
                    print(f"📋 事件类型: {event_type}")

                    # -------------------------------
                    # 事件处理
                    # -------------------------------
                    if event_type == "fall":
                        response = self._handle_fall_event(text)

                    elif event_type == "emotion":
                        response = self._handle_emotion_event(text)

                    else:
                        response = self.orchestrator.handle(text)

                # 确保回复不为空
                if not response or not response.strip():
                    response = "好的，我明白了"
                    print(f"💬 AI: {response} (默认回复)")
                else:
                    # 🔥 打印时去除分段标记，显示完整内容
                    display_text = response.replace("[SPLIT]", "")
                    print(f"💬 AI: {display_text}")
                
                # 🔥 分段TTS优化：检查是否需要分段播放
                if "[SPLIT]" in response:
                    # 分段播放：先播放提示语，再播放内容
                    parts = response.split("[SPLIT]", 1)
                    prompt_text = parts[0].strip()
                    content_text = parts[1].strip() if len(parts) > 1 else ""
                    
                    print(f"🎵 分段播放模式")
                    print(f"   第1段: {prompt_text[:50]}... ({len(prompt_text)}字)")
                    
                    # 立即合成并播放提示语（很短，快速播放）
                    try:
                        print(f"   🔄 正在合成第1段...")
                        audio_prompt = self.voice_bot.tts_synthesize(prompt_text)
                        if audio_prompt and len(audio_prompt) > 0:
                            print(f"   ✅ 第1段合成成功 ({len(audio_prompt)} bytes)")
                            print(f"   🔊 正在播放第1段...")
                            self.voice_bot.play_audio(audio_prompt)
                            print(f"   ✅ 第1段播放完成")
                        else:
                            print(f"   ❌ 第1段合成失败：音频为空")
                    except Exception as e:
                        print(f"   ❌ 第1段处理失败: {e}")
                    
                    # 🔥 连续播放：处理所有段落（可打断 + 预合成优化）
                    if content_text:
                        # 检查是否有多个段落
                        if "[SEGMENT]" in content_text:
                            segments = content_text.split("[SEGMENT]")
                            segments = [s.strip() for s in segments if s.strip()]  # 过滤空段落
                            print(f"   📚 检测到{len(segments)}个段落，开始连续播放（支持实时打断）...")
                            
                            # 🔥 创建打断检测器
                            check_interrupt, interrupt_result = self._create_interrupt_checker()
                            
                            # 🔥 预合成第一个段落
                            next_audio = None
                            if len(segments) > 0:
                                print(f"   🔄 预合成第2段...")
                                try:
                                    next_audio = self.voice_bot.tts_synthesize(segments[0])
                                    if next_audio and len(next_audio) > 0:
                                        print(f"   ✅ 第2段预合成完成 ({len(next_audio)} bytes)")
                                except Exception as e:
                                    print(f"   ❌ 第2段预合成失败: {e}")
                                    next_audio = None
                            
                            # 播放所有段落
                            interrupted = False
                            synth_thread = None  # 跟踪上一次的合成线程
                            
                            for i, segment in enumerate(segments, start=2):
                                if not segment:
                                    continue
                                
                                print(f"   第{i}段: {segment[:50]}... ({len(segment)}字)")
                                
                                # 🔥 等待上一次的预合成完成（如果还在进行）
                                if synth_thread and synth_thread.is_alive():
                                    print(f"   ⏳ 等待第{i}段预合成完成...")
                                    synth_thread.join(timeout=10)  # 最多等待10秒
                                    if synth_thread.is_alive():
                                        print(f"   ⚠️  第{i}段预合成超时")
                                        next_audio = None
                                
                                # 使用预合成的音频
                                current_audio = next_audio
                                
                                # 🔥 边播放当前段，边合成下一段
                                next_audio = None
                                synth_thread = None
                                if i < len(segments) + 1:  # 还有下一段
                                    next_idx = i - 1  # segments数组索引
                                    if next_idx < len(segments):
                                        import threading
                                        
                                        def presynthesize_next():
                                            nonlocal next_audio
                                            try:
                                                print(f"   🔄 预合成第{i+1}段（后台）...")
                                                # 添加短暂延迟，避免请求过快
                                                import time
                                                time.sleep(0.2)
                                                next_audio = self.voice_bot.tts_synthesize(segments[next_idx])
                                                if next_audio and len(next_audio) > 0:
                                                    print(f"   ✅ 第{i+1}段预合成完成 ({len(next_audio)} bytes)")
                                                else:
                                                    print(f"   ⚠️  第{i+1}段预合成返回空音频")
                                            except Exception as e:
                                                print(f"   ❌ 第{i+1}段预合成失败: {e}")
                                        
                                        # 启动后台合成线程
                                        synth_thread = threading.Thread(target=presynthesize_next, daemon=True)
                                        synth_thread.start()
                                
                                # 🔥 使用可打断的播放
                                if current_audio and len(current_audio) > 0:
                                    print(f"   🔊 正在播放第{i}段（可随时打断）...")
                                    
                                    # 使用可打断播放
                                    completed = self.voice_bot.player.play_interruptible(
                                        current_audio,
                                        check_interrupt_callback=check_interrupt
                                    )
                                    
                                    if not completed:
                                        # 播放被打断
                                        print(f"   🛑 第{i}段播放被打断")
                                        interrupted = True
                                        break
                                    else:
                                        print(f"   ✅ 第{i}段播放完成")
                                    
                                    # 🔥 播放间隙：检测打断（使用高阈值避免回声）
                                    if i < len(segments) + 1:  # 不是最后一段
                                        print(f"   ⏸️  播放间隙，检测打断...")
                                        
                                        time.sleep(0.3)  # 短暂暂停
                                        
                                        # 在间隙期间检测是否有说话
                                        if self.voice_bot.recorder.is_speaking():
                                            print(f"   🎤 检测到说话，准备打断...")
                                            
                                            # 快速录音识别
                                            audio = self.voice_bot.record_until_silence(
                                                max_duration=3,
                                                silence_duration=0.8,
                                                min_speech_duration=0.3
                                            )
                                            
                                            if audio:
                                                text = self.voice_bot.recognize_speech(audio)
                                                if text:
                                                    print(f"   📝 用户说: {text}")
                                                    # 不需要判断关键词，直接打断
                                                    # 让主循环处理用户的命令
                                                    interrupted = True
                                                    interrupt_result["text"] = text
                                                    break
                                else:
                                    print(f"   ❌ 第{i}段音频为空，跳过")
                                    # 注意：不需要再等待线程，因为已经在循环开始时等待了
                            
                            # 如果被打断，处理用户命令
                            if interrupted and interrupt_result["text"]:
                                print(f"   📝 检测到打断命令: {interrupt_result['text']}")
                                # 🔥 清除播放状态
                                try:
                                    from core.playback_state import playback_state
                                    playback_state.clear()
                                except:
                                    pass
                                
                                # 🔥 检查是否是暂停/停止命令
                                # 如果是，打断本身就完成了暂停，不需要再处理
                                interrupt_text = interrupt_result["text"].replace(" ", "").lower()
                                pause_stop_keywords = ["暂停", "停止", "停下", "停一下", "先停", "别说了", "不听了"]
                                is_pause_stop = any(keyword in interrupt_text for keyword in pause_stop_keywords)
                                
                                if is_pause_stop:
                                    # 暂停/停止命令，直接回复，不保存到 pending_command
                                    print(f"   ℹ️  打断命令是暂停/停止，直接完成")
                                    # 播放确认消息
                                    response = "好的，已停止播放。"
                                    print(f"💬 AI: {response}")
                                    audio_out = self.voice_bot.tts_synthesize(response)
                                    self.voice_bot.play_audio(audio_out)
                                else:
                                    # 其他命令（如"下一章"、"更多新闻"），保存到 pending_command 处理
                                    pending_command = interrupt_result["text"]
                                
                                # 更新活动时间
                                last_activity = time.time()
                                last_user_input = time.time()
                        else:
                            # 只有一个段落
                            print(f"   第2段: {content_text[:50]}... ({len(content_text)}字)")
                            try:
                                print(f"   🔄 正在合成第2段...")
                                audio_content = self.voice_bot.tts_synthesize(content_text)
                                if audio_content and len(audio_content) > 0:
                                    print(f"   ✅ 第2段合成成功 ({len(audio_content)} bytes)")
                                    print(f"   🔊 正在播放第2段（可随时打断）...")
                                    
                                    # 🔥 创建打断检测器
                                    check_interrupt, interrupt_result = self._create_interrupt_checker()
                                    
                                    # 使用可打断播放
                                    completed = self.voice_bot.player.play_interruptible(
                                        audio_content,
                                        check_interrupt_callback=check_interrupt
                                    )
                                    
                                    if not completed:
                                        # 播放被打断
                                        print(f"   🛑 第2段播放被打断")
                                        # 🔥 清除播放状态
                                        try:
                                            from core.playback_state import playback_state
                                            playback_state.clear()
                                        except:
                                            pass
                                        if interrupt_result["text"]:
                                            print(f"   📝 检测到打断命令: {interrupt_result['text']}")
                                            
                                            # 🔥 检查是否是暂停/停止命令
                                            interrupt_text = interrupt_result["text"].replace(" ", "").lower()
                                            pause_stop_keywords = ["暂停", "停止", "停下", "停一下", "先停", "别说了", "不听了"]
                                            is_pause_stop = any(keyword in interrupt_text for keyword in pause_stop_keywords)
                                            
                                            if is_pause_stop:
                                                # 暂停/停止命令，直接回复，不保存到 pending_command
                                                print(f"   ℹ️  打断命令是暂停/停止，直接完成")
                                                # 播放确认消息
                                                response = "好的，已停止播放。"
                                                print(f"💬 AI: {response}")
                                                audio_out = self.voice_bot.tts_synthesize(response)
                                                self.voice_bot.play_audio(audio_out)
                                            else:
                                                # 其他命令，保存到 pending_command 处理
                                                pending_command = interrupt_result["text"]
                                            
                                            # 更新活动时间
                                            last_activity = time.time()
                                            last_user_input = time.time()
                                    else:
                                        print(f"   ✅ 第2段播放完成")
                                        
                                        # 🔥 清除播放状态（播放完成）
                                        try:
                                            from core.playback_state import playback_state
                                            playback_state.clear()
                                        except:
                                            pass
                                        
                                        # 🔥 单段落播放完成后，自动跳到下一章
                                        # 说明：content_text 是从 [SPLIT] 后的内容，包含从当前位置到章节结束的所有剩余段落
                                        # 如果没有 [SEGMENT] 分隔符，说明只有一个剩余段落
                                        # 播放完后，当前章节已经播放完了，应该自动跳到下一章
                                        print(f"   ⏭️  当前章节已播放完成，自动跳转到下一章...")
                                        
                                        # 调用下一章功能
                                        from tools.audiobook_tool import next_chapter
                                        next_response = next_chapter()
                                        
                                        # 如果成功跳转，继续播放
                                        if next_response and "已经是最后一章" not in next_response:
                                            print(f"   ✅ 自动跳转成功，继续播放")
                                            # 更新活动时间
                                            last_activity = time.time()
                                            last_user_input = time.time()
                                            # 继续循环，让系统自动播放下一章
                                        else:
                                            print(f"   ℹ️  {next_response}")
                                            # 播放提示
                                            audio_out = self.voice_bot.tts_synthesize(next_response)
                                            self.voice_bot.play_audio(audio_out)
                                else:
                                    print(f"   ❌ 第2段合成失败：音频为空")
                            except Exception as e:
                                print(f"   ❌ 第2段处理失败: {e}")
                    else:
                        print(f"   ⚠️  第2段内容为空，跳过")
                else:
                    # 普通播放流程
                    audio_out = self.voice_bot.tts_synthesize(response)
                    self.voice_bot.play_audio(audio_out)

                # 更新活动时间和用户输入时间（TTS 播放完成后）
                last_activity = time.time()
                last_user_input = time.time()  # 重置休眠计时器
                last_activity = time.time()
                last_user_input = time.time()  # 重置休眠计时器

        except KeyboardInterrupt:
            print("👋 程序结束")
        finally:
            self.voice_bot.cleanup()

    # ==================================================
    # LLM 事件分类（核心）
    # ==================================================

    def _classify_event(self, text: str) -> str:
        """
        使用 LLM 仅做「事件分类」
        返回值只能是：fall / emotion / chat
        """

        prompt = f"""
你是一个语音助手的"事件分类器"，只做判断，不回复用户。

用户的话是：
「{text}」

请判断是否属于以下三类之一：

- fall：用户明确表示摔倒、快要摔倒、站不稳、跌倒
- emotion：用户表达明显负面情绪（难过、害怕、崩溃、想哭、孤独）
- chat：其他所有情况

⚠️ 规则：
- 只返回一个英文单词
- 不要解释
- 不要输出多余内容
"""

        try:
            result = self.dialogue_agent.llm_client.chat([
                {"role": "system", "content": prompt}
            ])
            result = result.strip().lower()

            if result in ("fall", "emotion", "chat"):
                return result

        except Exception as e:
            print(f"❌ 事件分类失败: {e}")

        return "chat"

    # ==================================================
    # 事件处理逻辑
    # ==================================================

    def _handle_fall_event(self, text: str) -> str:
        """
        摔倒事件：先安抚 → 再启动检测
        """
        # ① 先语言安抚
        comfort = "你先别着急，我在。你现在安全吗？有没有受伤？"

        # ② 启动摔倒检测（异步或后台）
        try:
            from tools.fall_detection_tool import check_fall_detection
            # 传入默认检测时长 10 秒
            check_fall_detection(10)
        except Exception as e:
            print(f"❌ 启动摔倒检测失败: {e}")

        return comfort

    def _handle_emotion_event(self, text: str) -> str:
        """
        情绪事件：先共情 → 再检测
        """
        empathy = "听起来你现在有点难受，我在这里陪着你。"

        try:
            from tools.emotion_detection_tool import detect_user_emotion
            detect_user_emotion("5")
        except Exception as e:
            print(f"❌ 情绪检测失败: {e}")

        return empathy

    # ==================================================
    # 工具函数
    # ==================================================
    
    def _check_interrupt_keywords(self, text: str) -> tuple:
        """
        检查文本是否包含打断关键词
        
        Args:
            text: 识别的文本
            
        Returns:
            tuple: (是否包含打断关键词, 修正后的文本)
        """
        # 🔥 先修正常见的ASR错误
        corrected_text = self._fix_asr_errors(text)
        
        interrupt_keywords = [
            "暂停", "停止", "打断", "等一下", "等等",
            "跳转", "下一章", "上一章", "第", "章",
            "下一集", "上一集", "下一个", "上一个",  # 🔥 新增：集、个
            "下一段", "上一段", "下一节", "上一节",  # 🔥 新增：段、节
            "停下", "停一下", "先停", "暂停一下",  # 🔥 扩展：停止相关
            "别说了", "不听了", "换一个",
            "更多新闻", "切换新闻", "下一条", "上一条",  # 🔥 新增：新闻相关
            "查询新闻", "今天新闻", "最新新闻"  # 🔥 新增：新闻查询
        ]
        
        text_clean = corrected_text.replace(" ", "").lower()
        
        for keyword in interrupt_keywords:
            if keyword in text_clean:
                return True, corrected_text
        
        return False, corrected_text
    
    def _fix_asr_errors(self, text: str) -> str:
        """
        修正常见的ASR错误（用于打断检测）
        
        Args:
            text: 原始文本
            
        Returns:
            str: 修正后的文本
        """
        if not text:
            return text
        
        corrections = {
            # 章节导航
            "下一张": "下一章",
            "下意张": "下一章",
            "下意章": "下一章",
            "下以张": "下一章",
            "夏一章": "下一章",
            "下一场": "下一章",
            "下一长": "下一章",
            
            "上一张": "上一章",
            "上意张": "上一章",
            "上意章": "上一章",
            "上以张": "上一章",
            "上一场": "上一章",
            "上一长": "上一章",
            
            # 🔥 新增：集、个、段、节的谐音修正
            "下一集": "下一章",
            "下意集": "下一章",
            "下以集": "下一章",
            "夏一集": "下一章",
            
            "上一集": "上一章",
            "上意集": "上一章",
            "上以集": "上一章",
            
            "下一个": "下一章",
            "下意个": "下一章",
            "下以个": "下一章",
            
            "上一个": "上一章",
            "上意个": "上一章",
            "上以个": "上一章",
            
            "下一段": "下一章",
            "上一段": "上一章",
            
            "下一节": "下一章",
            "上一节": "上一章",
        }
        
        corrected = text
        for wrong, correct in corrections.items():
            corrected = corrected.replace(wrong, correct)
        
        if corrected != text:
            print(f"   🔧 ASR修正: '{text}' → '{corrected}'")
        
        return corrected
    
    def _is_system_echo(self, text: str) -> bool:
        """
        检测是否是系统回声（播放的声音被录入）
        
        Args:
            text: 识别的文本
            
        Returns:
            bool: 是否是系统回声
        """
        # 常见的系统回声特征
        echo_patterns = [
            "点赞", "订阅", "转发", "打赏", "收看",  # 视频结尾语
            "谢谢大家", "感谢观看", "下期再见", "谢谢收看",
            "班纳特", "太太", "先生", "女儿",  # 书籍内容
            "神经衰弱", "郑重其事", "古怪人",
        ]
        
        text_clean = text.replace(" ", "").replace(",", "").replace("，", "").lower()
        
        # 🔥 如果文本包含大量重复（如"点赞"重复多次），肯定是回声
        for pattern in echo_patterns:
            if text_clean.count(pattern) >= 3:
                return True
        
        # 如果包含多个回声特征词，很可能是系统声音
        hit_count = sum(1 for pattern in echo_patterns if pattern in text_clean)
        
        # 如果文本很长且包含多个特征词，判定为回声
        if len(text) > 50 and hit_count >= 2:
            return True
        
        # 🔥 如果文本很长（超过100字符），很可能是系统声音
        if len(text) > 100:
            return True
        
        return False
    
    def _create_interrupt_checker(self):
        """
        创建打断检测器（用于播放过程中的实时打断）
        
        Returns:
            callable: 打断检测函数，返回 (should_interrupt, user_text)
        """
        interrupt_detected = {"flag": False, "text": None}
        
        def check_interrupt():
            """检查是否需要打断播放"""
            # 如果已经检测到打断，直接返回
            if interrupt_detected["flag"]:
                return True
            
            # 检测是否有人说话（使用高阈值避免回声）
            if self.voice_bot.recorder.is_speaking():
                print(f"   🎤 检测到说话，快速识别...")
                
                # 🔥 使用 record_until_silence 代替固定时长录音
                # 这样可以录制完整的命令，而不是截断
                audio = self.voice_bot.record_until_silence(
                    max_duration=3,  # 最多3秒
                    silence_duration=0.8,  # 静音0.8秒后结束
                    min_speech_duration=0.3  # 最少说话0.3秒
                )
                
                if audio:
                    # 快速识别
                    text = self.voice_bot.recognize_speech(audio)
                    
                    if text:
                        print(f"   📝 识别到: {text}")
                        
                        # 🔥 过滤明显的系统声音（回声）
                        if self._is_system_echo(text):
                            print(f"   🔇 检测到系统回声，忽略")
                            return False
                        
                        # 检查是否包含打断关键词（会自动修正ASR错误）
                        is_interrupt, corrected_text = self._check_interrupt_keywords(text)
                        
                        if is_interrupt:
                            print(f"   ✅ 检测到打断关键词，停止播放")
                            interrupt_detected["flag"] = True
                            interrupt_detected["text"] = corrected_text  # 🔥 保存修正后的文本
                            return True
                        else:
                            print(f"   ⏭️  不是打断关键词，继续播放")
            
            return False
        
        # 返回检测函数和结果容器
        return check_interrupt, interrupt_detected

    def _is_wake_word(self, text: str) -> bool:
        """
        唤醒词检测（支持谐音字模糊匹配 - 增强版）
        """
        clean = text.replace(" ", "").lower()
        wake_clean = self.wake_word.lower()
        
        # 1. 精确匹配
        if wake_clean in clean:
            print(f"✅ 精确匹配: '{wake_clean}'")
            return True
        
        # 2. 扩展的谐音字映射表（按拼音相近分组）
        homophone_map = {
            # xiao 音系
            '小': ['小', '笑', '晓', '肖', '效', '校', '孝', '削', '消', '宵', '硝', '销', '萧', '箫', '嚣', '要', '姚', '摇', '遥', '窑', '谣', '咬', '腰'],
            # zhu 音系
            '助': ['助', '住', '注', '驻', '柱', '主', '煮', '嘱', '瞩', '著', '筑', '铸', '贮', '苎', '竹', '逐', '烛', '祝', '株', '诸', '猪', '朱', '珠'],
            # shou 音系
            '手': ['手', '首', '守', '受', '兽', '售', '寿', '瘦', '绣', '秀', '袖', '宿', '朽', '嗅', '收', '搜', '艘', '叟'],
        }
        
        # 3. 生成所有可能的谐音组合进行匹配
        wake_chars = list(self.wake_word)
        
        # 检查是否包含谐音变体
        for i in range(len(clean) - len(wake_chars) + 1):
            match = True
            matched_chars = []
            
            for j, wake_char in enumerate(wake_chars):
                text_char = clean[i + j]
                matched_chars.append(text_char)
                
                # 检查是否是原字符或其谐音字
                if wake_char in homophone_map:
                    if text_char not in homophone_map[wake_char]:
                        match = False
                        break
                else:
                    # 如果不在映射表中，只接受精确匹配
                    if text_char != wake_char:
                        match = False
                        break
            
            if match:
                matched_word = ''.join(matched_chars)
                print(f"✅ 谐音匹配成功: '{matched_word}' → '{self.wake_word}'")
                return True
        
        # 4. 模糊匹配：允许部分字符不匹配（容错率）
        # 如果唤醒词是3个字，允许1个字不匹配
        if len(wake_chars) >= 3:
            for i in range(len(clean) - len(wake_chars) + 1):
                mismatch_count = 0
                matched_chars = []
                
                for j, wake_char in enumerate(wake_chars):
                    text_char = clean[i + j]
                    matched_chars.append(text_char)
                    
                    # 检查是否匹配
                    is_match = False
                    if wake_char in homophone_map:
                        is_match = text_char in homophone_map[wake_char]
                    else:
                        is_match = text_char == wake_char
                    
                    if not is_match:
                        mismatch_count += 1
                
                # 允许1个字不匹配
                if mismatch_count <= 1:
                    matched_word = ''.join(matched_chars)
                    print(f"✅ 模糊匹配成功 (容错{mismatch_count}字): '{matched_word}' → '{self.wake_word}'")
                    return True
        
        return False

    def _detect_music_command(self, text: str) -> str:
        """
        检测音乐控制命令（快速检测，优先级高）
        
        Args:
            text: 用户输入文本
            
        Returns:
            str: 检测到的命令类型，如 "pause", "resume", "stop", "next", "previous", None
        """
        # 🔥 繁简体转换（简单映射）
        text = text.replace("暫", "暂").replace("繼", "继").replace("續", "续")
        text_clean = text.replace(" ", "").lower()
        
        # 停止命令（优先检查，因为"停止播放"包含"播放"）
        stop_keywords = ["停止", "停止播放", "别播了", "不听了", "关掉"]
        for keyword in stop_keywords:
            if keyword in text_clean:
                return "stop"
        
        # 暂停命令（优先于继续播放，因为"暂停播放"包含"播放"）
        pause_keywords = ["暂停", "停一下", "停下", "停暂停", "暂停播放", "先停一下"]
        for keyword in pause_keywords:
            if keyword in text_clean:
                return "pause"
        
        # 下一首命令（优先于继续播放，因为可能包含"播"字）
        next_keywords = ["下一首", "下一曲", "换一首", "换歌", "切歌", "下首", "下意", "下意小伙伴", "拜祢说哥", "爱你小哥"]
        for keyword in next_keywords:
            if keyword in text_clean:
                return "next"
        
        # 上一首命令
        previous_keywords = ["上一首", "上一曲", "前一首", "上首", "回到上一首"]
        for keyword in previous_keywords:
            if keyword in text_clean:
                return "previous"
        
        # 继续播放命令（最后检查，避免误匹配）
        resume_keywords = ["继续", "继续播放", "播放", "恢复", "恢复播放", "接着播"]
        for keyword in resume_keywords:
            if keyword in text_clean:
                return "resume"
        
        return None

    def _detect_music_category_selection(self, text: str) -> str:
        """
        检测音乐类别选择（处理语音识别错误）
        
        Args:
            text: 用户输入文本
            
        Returns:
            str: 修正后的类别名称或序号，如果不是类别选择则返回 None
        """
        text_clean = text.replace(" ", "").replace("，", "").replace(",", "").lower()
        
        # 先检查是否是序号（优先级最高）
        # "一"、"1"、"第一"、"第1个"等
        number_map = {
            "一": "1",
            "二": "2", 
            "三": "3",
            "四": "4",
            "五": "5",
            "六": "6",
            "七": "7",
            "八": "8",
            "1": "1",
            "2": "2",
            "3": "3",
            "4": "4",
            "5": "5",
            "6": "6",
            "7": "7",
            "8": "8",
        }
        
        # 提取数字
        for num_text, num_value in number_map.items():
            # 检查是否包含数字（可能带有其他字符）
            if num_text in text_clean:
                # 检查是否是在选择类别的上下文中
                # 如果文本很短（少于5个字符），很可能是在选择
                if len(text_clean) <= 5:
                    return num_value
                # 如果包含"第"、"个"等字，也认为是在选择
                if "第" in text_clean or "个" in text_clean:
                    return num_value
                # 如果数字在开头，也认为是在选择序号
                if text_clean.startswith(num_text):
                    return num_value
        
        # 音乐类别映射（包含常见的识别错误）
        category_map = {
            # 流行
            "流行": "流行",
            "留学": "流行",  # 常见识别错误
            "刘星": "流行",
            "流星": "流行",
            "六星": "流行",
            
            # 古典
            "古典": "古典",
            "古点": "古典",
            "顾典": "古典",
            
            # 摇滚
            "摇滚": "摇滚",
            "要滚": "摇滚",
            "姚滚": "摇滚",
            
            # 民谣
            "民谣": "民谣",
            "民摇": "民谣",
            "明谣": "民谣",
            
            # 轻音乐
            "轻音乐": "轻音乐",
            "青音乐": "轻音乐",
            "清音乐": "轻音乐",
            
            # 电子
            "电子": "电子",
            "点子": "电子",
            "殿子": "电子",
            
            # 爵士
            "爵士": "爵士",
            "爵士": "爵士",
            "觉士": "爵士",
            
            # 说唱
            "说唱": "说唱",
            "说场": "说唱",
            "说畅": "说唱",
        }
        
        # 检查是否包含类别名称（包括识别错误）
        for wrong_name, correct_name in category_map.items():
            if wrong_name in text_clean:
                return correct_name
        
        return None

    def _is_goodbye_intent(self, text: str) -> bool:
        """
        判断用户是否表达告别/休眠意图
        """
        goodbye_keywords = [
            "再见", "拜拜", "bye", "goodbye", 
            "你别说了", "别说了", "闭嘴", "安静",
            "不想聊了", "不聊了", "休息吧", "睡觉吧",
            "我走了", "我先走了", "先这样", "就这样吧"
        ]
        
        text_clean = text.replace(" ", "").lower()
        
        for keyword in goodbye_keywords:
            if keyword in text_clean:
                return True
        
        return False

    def _handle_goodbye(self) -> str:
        """
        处理告别事件，返回告别语
        """
        goodbye_responses = [
            "好的，有需要随时叫我",
            "好的，我先休息了，需要我就叫我",
            "明白，那我先不打扰你了",
            "好的，再见"
        ]
        
        # 简单随机选择（可以用 random.choice）
        import random
        return random.choice(goodbye_responses)

    def _play_wake_sound(self):
        audio = self.voice_bot.tts_synthesize("我在")
        self.voice_bot.play_audio(audio)

    def _play_sleep_notification(self):
        """播放休眠提示"""
        message = "好久没听到你说话了，我先休息了，需要我就叫我"
        print(f"💬 AI: {message}")
        audio = self.voice_bot.tts_synthesize(message)
        self.voice_bot.play_audio(audio)
