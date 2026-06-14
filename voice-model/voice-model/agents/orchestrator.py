"""
Agent 协调中枢（带 Action Gate）
- 负责：
  1. 调用 DialogueAgent 生成回复
  2. 解析可能的 ACTION
  3. 通过 Action Gate 决定是否允许执行工具
  4. 安全执行 TaskAgent
"""

from agents.base_agent import BaseAgent
from typing import List, Dict
import re


class OrchestratorAgent(BaseAgent):
    """
    OrchestratorAgent（带工具执行闸门）
    """

    def __init__(self, dialogue_agent, task_agent):
        super().__init__("OrchestratorAgent")
        self.dialogue = dialogue_agent
        self.task = task_agent

        # 注入工具描述给 LLM（仅用于"知道有哪些工具"，不代表一定能用）
        self.dialogue.update_tools_prompt(
            self.task.get_tools_description()
        )

    # =========================
    # 对外统一入口
    # =========================

    def handle(self, user_text: str) -> str:
        """
        统一处理用户输入
        """
        # 🔥 预处理：修正常见的语音识别错误
        user_text = self._fix_common_asr_errors(user_text)
        
        # 🔥 特殊处理：检查是否是新闻播放时的暂停/停止命令
        pause_keywords = ["暂停", "停止", "停下", "别说了", "不听了"]
        if any(keyword in user_text for keyword in pause_keywords):
            try:
                from core.playback_state import playback_state
                if playback_state.is_news():
                    # 正在播放新闻，直接停止播放并清除状态
                    print("🛑 检测到新闻播放时的暂停命令，停止播放")
                    playback_state.clear()
                    return "好的，已停止播放新闻。"
            except Exception as e:
                print(f"⚠️  检查播放状态失败: {e}")
        
        # 1️⃣ LLM 生成原始回复（可能包含 ACTION）
        raw_reply = self.dialogue.chat(user_text)

        # 2️⃣ 解析 ACTION
        actions = self._parse_actions(raw_reply)

        # 3️⃣ Action Gate：是否允许执行
        allowed_actions = self._filter_allowed_actions(
            user_text=user_text,
            actions=actions
        )

        # 4️⃣ 如果没有任何合法 ACTION → 直接返回纯对话
        if not allowed_actions:
            # 移除所有 ACTION 标记，返回纯文本
            clean_reply = self._strip_actions(raw_reply)
            
            # 如果移除 ACTION 后为空或太短，说明 LLM 只返回了 ACTION
            # 这种情况下，我们需要让 LLM 重新生成一个纯对话回复
            if not clean_reply or len(clean_reply.strip()) == 0:
                print("⚠️  LLM 只返回了被拒绝的 ACTION，重新生成对话回复...")
                # 添加一条系统消息，告诉 LLM 不要使用工具
                fallback_prompt = f"用户说：{user_text}\n\n请直接回答用户的问题，不要使用任何工具。"
                clean_reply = self.dialogue.llm_inference(fallback_prompt)
                # 更新对话历史为fallback回复
                self.dialogue.conversation.history[-1]["content"] = clean_reply
            
            return clean_reply

        # 5️⃣ 只执行"被允许"的 ACTION
        final_result = self._execute_allowed_actions(
            raw_reply=raw_reply,
            allowed_actions=allowed_actions
        )
        
        # 6️⃣ 更新对话历史为最终结果（包含工具执行结果）
        # 这样下一轮对话时，LLM能看到完整的工具执行结果
        self.dialogue.conversation.history[-1]["content"] = final_result
        
        return final_result

    # =========================
    # Action Gate 核心逻辑
    # =========================

    def _filter_allowed_actions(
        self,
        user_text: str,
        actions: List[Dict]
    ) -> List[Dict]:
        """
        Action Gate：
        决定哪些 ACTION 可以被执行
        """

        allowed = []

        for action in actions:
            tool_name = action["name"]

            # ❌ 规则 1：工具未注册 → 直接拒绝
            if not self.task.tools.is_registered(tool_name):
                self._log_reject(
                    tool_name,
                    reason="工具未注册"
                )
                continue

            # ❌ 规则 2：用户输入语义不清 → 禁止所有工具
            if self._is_ambiguous_input(user_text):
                self._log_reject(
                    tool_name,
                    reason="用户语义不清，禁止工具调用"
                )
                continue

            # ❌ 规则 3：弱情绪 / 日常聊天 → 不允许工具
            if self._is_pure_chat(user_text):
                self._log_reject(
                    tool_name,
                    reason="普通对话，不触发工具"
                )
                continue
            
            # ❌ 规则 4：播放控制工具需要检查播放状态
            playback_control_tools = [
                "pause_reading", "resume_reading", "stop_reading",
                "pause_music", "resume_music", "stop_music",
                "next_chapter", "previous_chapter", "jump_to_chapter",
                "play_next_song", "play_previous_song"
            ]
            
            if tool_name in playback_control_tools:
                try:
                    from core.playback_state import playback_state
                    
                    # 检查是否有内容正在播放
                    if not playback_state.is_playing():
                        self._log_reject(
                            tool_name,
                            reason="当前没有播放内容"
                        )
                        continue
                except Exception as e:
                    print(f"⚠️  检查播放状态失败: {e}")

            # ✅ 通过 Gate
            allowed.append(action)

        return allowed

    # =========================
    # 工具执行
    # =========================

    def _execute_allowed_actions(
        self,
        raw_reply: str,
        allowed_actions: List[Dict]
    ) -> str:
        """
        仅执行通过 Gate 的 ACTION
        """
        result_text = self._strip_actions(raw_reply)

        for action in allowed_actions:
            name = action["name"]
            params = action["params"]

            try:
                print(f"🔧 执行工具: {name}({params})")
                tool_result = self.task.tools.execute_tool(name, params)

                if tool_result:
                    # 🔥 如果工具返回包含 [SPLIT]，直接使用工具结果
                    # 这是听书等功能的特殊格式，需要完整传递
                    if "[SPLIT]" in tool_result:
                        result_text = tool_result
                    else:
                        # 否则拼接 LLM 文本和工具结果
                        if result_text:
                            result_text = f"{result_text} {tool_result}".strip()
                        else:
                            result_text = tool_result

            except Exception as e:
                print(f"❌ 工具执行失败: {e}")

        return result_text

    # =========================
    # 辅助函数
    # =========================
    
    def _fix_common_asr_errors(self, text: str) -> str:
        """
        修正常见的语音识别错误
        
        Args:
            text: 原始识别文本
            
        Returns:
            str: 修正后的文本
        """
        if not text:
            return text
        
        # 听书相关的谐音修正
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
            
            # 跳转相关
            "跳到第三张": "跳到第三章",
            "跳到第五张": "跳到第五章",
            "跳转到第三张": "跳转到第三章",
            "跳转到第五张": "跳转到第五章",
            
            # 听书命令
            "听小说": "听书",
            "播放小说": "听书",
            "读书": "听书",
            "念书": "听书",
            "讲故事": "听书",
            "说书": "听书",
            
            # 暂停/继续
            "暂停听书": "暂停",
            "停止听书": "停止",
            "继续听书": "继续",
            "接着听": "继续",
            
            # 音乐类别谐音
            "留学": "流行",
            "刘星": "流行",
            "流星": "流行",
            "六星": "流行",
        }
        
        # 逐个替换
        corrected_text = text
        for wrong, correct in corrections.items():
            corrected_text = corrected_text.replace(wrong, correct)
        
        # 如果有修正，打印日志
        if corrected_text != text:
            print(f"🔧 ASR修正: '{text}' → '{corrected_text}'")
        
        return corrected_text

    def _parse_actions(self, text: str) -> List[Dict]:
        """
        从 LLM 输出中解析 ACTION
        支持空参数：[ACTION:tool_name:]
        """
        pattern = r'\[ACTION:(\w+):([^\]]*)\]'  # 改为 * 允许空参数
        matches = re.findall(pattern, text)

        return [
            {"name": name, "params": params}
            for name, params in matches
        ]

    def _strip_actions(self, text: str) -> str:
        """
        移除所有 ACTION 标记，仅保留自然语言
        """
        return re.sub(
            r'\[ACTION:\w+:[^\]]*\]',  # 改为 * 允许空参数
            '',
            text
        ).strip()

    # =========================
    # 语义判断（轻量规则版）
    # =========================

    def _is_ambiguous_input(self, text: str) -> bool:
        """
        判断 ASR / 用户输入是否明显不清
        """
        if not text:
            return True

        text_clean = text.strip()
        
        # 去除常见语气词和填充词后再判断（用于核心意图识别）
        text_without_modal = text_clean
        # 语气词
        for modal in ["吗", "呢", "吧", "啊", "呀", "哦", "哈", "嘛", "呗", "嘞"]:
            text_without_modal = text_without_modal.replace(modal, "")
        # 填充词
        filler_words = ["来来来", "来来", "那个", "这个", "嗯嗯", "嗯", "呃", "额"]
        for filler in filler_words:
            text_without_modal = text_without_modal.replace(filler, "")
        text_without_modal = text_without_modal.strip()

        # 特殊情况1：新闻序号表达（如"第一条"、"第2条"、"1"）是清晰的
        if re.match(r'^第?[一二三四五六七八九十\d]+条?$', text_clean):
            return False
        
        # 特殊情况2：音乐类别名称是清晰的
        music_categories = ["流行", "古典", "摇滚", "民谣", "轻音乐", "电子", "爵士", "说唱"]
        if text_clean in music_categories or text_without_modal in music_categories:
            return False
        
        # 特殊情况3：包含"播放"、"音乐"等关键词的短语是清晰的
        music_keywords = ["播放", "音乐", "歌", "听", "暂停", "停止", "继续播放"]
        if any(k in text_clean for k in music_keywords):
            return False
        
        # 特殊情况4：菜谱步骤导航指令是清晰的（支持带语气词）
        recipe_navigation = [
            "下一步", "下一个", "下一", "往下",
            "上一步", "上一个", "上一", "往上",
            "前一步", "后一步",
            "重复", "再说一遍", "再说", "重来",
            "继续", "开始", "结束",
            "第一步", "第二步", "第三步", "第四步", "第五步",
            "最后一步", "最后", "完成"
        ]
        # 检查原文或去除语气词后的文本
        if text_clean in recipe_navigation or text_without_modal in recipe_navigation:
            return False
        
        # 检查是否包含导航关键词（即使带语气词也认为清晰）
        if any(nav in text_without_modal for nav in recipe_navigation):
            return False
        
        # 特殊情况5：包含菜谱相关关键词的短语是清晰的
        recipe_keywords = ["怎么做", "怎么说", "做法", "步骤", "材料", "食材", "菜谱", "教我", "推荐"]
        if any(k in text_clean for k in recipe_keywords) or any(k in text_without_modal for k in recipe_keywords):
            return False
        
        # 特殊情况6：包含听书相关关键词的短语是清晰的（扩展模糊匹配）
        audiobook_keywords = [
            "听书", "听小说", "播放小说", "读书", "朗读", "念书", "讲故事", "说书",
            "听故事", "讲书", "念小说", "读小说", "播书", "放书",
            "听三体", "听西游", "听红楼", "听水浒",  # 常见书名
            "继续听", "接着听", "往下听", "下一章", "上一章", "下一节", "上一节",
            "暂停听", "停止听", "不听了", "退出听",
            "听到哪", "进度", "当前章节"
        ]
        if any(k in text_clean for k in audiobook_keywords) or any(k in text_without_modal for k in audiobook_keywords):
            return False
        
        # 特殊情况6：包含疑问词的查询是清晰的
        question_keywords = ["什么", "怎么", "哪", "几", "多少", "为什么", "能不能", "可以", "行不行"]
        if any(k in text_clean for k in question_keywords):
            return False

        # 过短、乱码感（但要排除去除语气词后仍有意义的短语）
        if len(text_clean) < 4 and len(text_without_modal) < 2:
            return True

        # 只有语气词和填充词的情况
        unclear_keywords = [
            "啊", "呢", "吧", "呃", "嗯",
            "这个", "那个", "就是", "好像"
        ]

        # 如果去除语气词和填充词后为空或太短，且原文只包含语气词，才判定为不清晰
        if len(text_without_modal) == 0:
            return True
        
        # 统计不清晰关键词的数量
        hit = sum(1 for k in unclear_keywords if k in text_clean)
        # 如果不清晰关键词过多（>=2），且去除后没有实质内容，才判定为不清晰
        return hit >= 2 and len(text_without_modal) < 3

    def _is_pure_chat(self, text: str) -> bool:
        """
        判断是否为普通聊天（不应触发工具）
        注意：这个方法应该非常保守，只拦截明确的寒暄语
        """
        # 只拦截纯粹的寒暄语，不要拦截可能需要工具的查询
        pure_chat_keywords = [
            "你好", "在吗", "谢谢", "再见",
            "哈哈", "呵呵"
        ]
        
        # 必须是完全匹配或非常短的句子才判定为纯聊天
        text_clean = text.strip()
        
        # 如果包含疑问词，很可能是查询，不应该拦截
        question_keywords = ["几", "什么", "怎么", "哪", "谁", "为什么", "吗", "呢"]
        if any(k in text_clean for k in question_keywords):
            return False
        
        # 只有非常短且包含寒暄词的才判定为纯聊天
        if len(text_clean) <= 4:
            return any(k in text_clean for k in pure_chat_keywords)
        
        return False

    def _log_reject(self, tool_name: str, reason: str):
        """
        统一拒绝日志
        """
        print(f"🚫 ActionGate 拒绝 {tool_name}：{reason}")

    # =========================
    # 兼容旧接口
    # =========================

    def chat(self, user_text: str) -> str:
        return self.handle(user_text)

    def test_connection(self):
        return self.dialogue.test_connection()

    def register_tool(self, name, description, function):
        self.task.register_tool(name, description, function)
        self.dialogue.update_tools_prompt(self.task.get_tools_description())
