"""
新闻查询工具（爬虫版）
直接爬取权威新闻网站获取完整新闻内容
支持：新华网、人民网、央视新闻等
"""

import requests
import json
from datetime import datetime
import re
from bs4 import BeautifulSoup


# 全局新闻缓存（用于记住当前新闻列表）
_news_cache = {
    "news_list": [],
    "current_index": 0,
    "last_update": None,
    "source": ""
}


def crawl_xinhua_news():
    """
    爬取新华网新闻
    
    Returns:
        list: 新闻列表
    """
    try:
        print("📰 正在爬取新华网新闻...")
        
        url = "http://www.news.cn/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        news_list = []
        
        # 查找新闻链接（新华网的新闻链接格式多样）
        # 方法1: 查找包含新闻的链接
        news_items = soup.find_all('a', href=True)
        
        for item in news_items:
            href = item.get('href', '')
            title = item.get_text().strip()
            
            # 过滤有效的新闻链接
            if ((r'/\d{4}-\d{2}/\d{2}/c_' in href or 
                 'xinhuanet.com' in href or
                 '/politics/' in href or
                 '/fortune/' in href or
                 '/world/' in href) and 
                title and len(title) > 5):
                
                if not href.startswith('http'):
                    href = 'http://www.news.cn' + href
                
                news_list.append({
                    "title": title,
                    "url": href,
                    "source": "新华网",
                    "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
                
                if len(news_list) >= 20:
                    break
        
        print(f"✅ 获取成功，共 {len(news_list)} 条新闻")
        return news_list if news_list else None
    
    except Exception as e:
        print(f"❌ 爬取新华网新闻出错: {e}")
        return None


def crawl_people_news():
    """
    爬取人民网新闻
    
    Returns:
        list: 新闻列表
    """
    try:
        print("📰 正在爬取人民网新闻...")
        
        url = "http://www.people.com.cn/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        # 使用 apparent_encoding 自动检测编码
        response.encoding = response.apparent_encoding
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        news_list = []
        
        # 查找新闻链接
        news_items = soup.find_all('a', href=re.compile(r'/n1/\d{4}/\d{4}/c\d+-\d+\.html'))
        
        for item in news_items[:20]:
            title = item.get_text().strip()
            link = item.get('href', '')
            
            if not link.startswith('http'):
                link = 'http://www.people.com.cn' + link
            
            if title and len(title) > 5:
                news_list.append({
                    "title": title,
                    "url": link,
                    "source": "人民网",
                    "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
        
        print(f"✅ 获取成功，共 {len(news_list)} 条新闻")
        return news_list if news_list else None
    
    except Exception as e:
        print(f"❌ 爬取人民网新闻出错: {e}")
        return None


def crawl_163_news():
    """
    爬取网易新闻
    
    Returns:
        list: 新闻列表
    """
    try:
        print("📰 正在爬取网易新闻...")
        
        url = "https://news.163.com/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        # 使用 apparent_encoding 自动检测编码
        response.encoding = response.apparent_encoding
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        news_list = []
        
        # 查找新闻链接
        news_items = soup.find_all('a', href=re.compile(r'https://www\.163\.com/.*\.html'))
        
        for item in news_items[:20]:
            title = item.get_text().strip()
            link = item.get('href', '')
            
            if title and len(title) > 5 and link.startswith('http'):
                news_list.append({
                    "title": title,
                    "url": link,
                    "source": "网易新闻",
                    "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
        
        print(f"✅ 获取成功，共 {len(news_list)} 条新闻")
        return news_list if news_list else None
    
    except Exception as e:
        print(f"❌ 爬取网易新闻出错: {e}")
        return None


def crawl_sina_news():
    """
    爬取新浪新闻
    
    Returns:
        list: 新闻列表
    """
    try:
        print("📰 正在爬取新浪新闻...")
        
        url = "https://news.sina.com.cn/"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = 'utf-8'
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        news_list = []
        
        # 查找新闻链接
        news_items = soup.find_all('a', href=re.compile(r'https://news\.sina\.com\.cn/.*\.shtml'))
        
        for item in news_items[:20]:
            title = item.get_text().strip()
            url = item.get('href', '')
            
            if title and len(title) > 5 and url.startswith('http'):
                news_list.append({
                    "title": title,
                    "url": url,
                    "source": "新浪新闻",
                    "date": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                })
        
        print(f"✅ 获取成功，共 {len(news_list)} 条新闻")
        return news_list if news_list else None
    
    except Exception as e:
        print(f"❌ 爬取新浪新闻出错: {e}")
        return None


def extract_news_content(url, source=""):
    """
    从新闻URL提取详细内容
    
    Args:
        url: 新闻链接
        source: 新闻来源
        
    Returns:
        str: 新闻内容，如果提取失败返回 None
    """
    try:
        print(f"🔍 正在提取新闻内容: {url}")
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = response.apparent_encoding
        
        if response.status_code != 200:
            print(f"⚠️ 请求失败，状态码: {response.status_code}")
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 移除脚本和样式
        for script in soup(["script", "style"]):
            script.decompose()
        
        content = None
        
        # 根据不同新闻源使用不同的提取策略
        if "新华网" in source or "xinhua" in url:
            # 新华网的内容通常在 #detail 或 .article 中
            article = soup.find('div', {'id': 'detail'}) or soup.find('div', class_='article')
            if article:
                paragraphs = article.find_all('p')
                content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
        
        elif "人民网" in source or "people" in url:
            # 人民网的内容通常在 .rm_txt_con 或 .box_con 中
            article = soup.find('div', class_='rm_txt_con') or soup.find('div', class_='box_con')
            if article:
                paragraphs = article.find_all('p')
                content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
        
        elif "163" in url or "网易" in source:
            # 网易新闻的内容通常在 .post_body、.post_text 或 article 中
            article = soup.find('div', class_='post_body') or soup.find('div', class_='post_text') or soup.find('article')
            if article:
                paragraphs = article.find_all('p')
                content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
            
            # 如果还是没有，尝试查找 data-role="content"
            if not content:
                article = soup.find('div', attrs={'data-role': 'content'})
                if article:
                    paragraphs = article.find_all('p')
                    content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
        
        elif "sina" in url or "新浪" in source:
            # 新浪新闻的内容通常在 #article 或 .article 中
            article = soup.find('div', {'id': 'article'}) or soup.find('div', class_='article')
            if article:
                paragraphs = article.find_all('p')
                content = ' '.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
        
        # 通用方法：提取所有段落
        if not content:
            # 尝试提取 meta description
            meta_desc = soup.find('meta', {'name': 'description'}) or soup.find('meta', {'property': 'og:description'})
            if meta_desc and meta_desc.get('content'):
                desc = meta_desc.get('content', '').strip()
                if len(desc) > 20:
                    content = desc
            
            # 如果 meta 也没有，提取所有段落
            if not content:
                paragraphs = soup.find_all('p')
                # 过滤掉太短的段落
                valid_paragraphs = [p.get_text().strip() for p in paragraphs if len(p.get_text().strip()) > 15]
                if valid_paragraphs:
                    content = ' '.join(valid_paragraphs[:10])  # 取前10段
        
        if content and len(content) > 20:
            print(f"✅ 成功提取内容: {len(content)} 字符")
            # 清理多余的空白字符
            content = ' '.join(content.split())
            return content
        
        print("⚠️ 未能提取到有效内容")
        return None
    
    except Exception as e:
        print(f"❌ 提取新闻内容失败: {e}")
        return None


def get_hot_news(source="auto"):
    """
    获取热点新闻（爬虫方式）
    
    Args:
        source: 新闻源（"xinhua", "people", "163", "sina", "auto"）
        
    Returns:
        tuple: (news_list, source_name)
    """
    sources = {
        "163": (crawl_163_news, "网易新闻"),
        "sina": (crawl_sina_news, "新浪新闻"),
        "xinhua": (crawl_xinhua_news, "新华网"),
        "people": (crawl_people_news, "人民网"),
    }
    
    # 如果指定了源，只尝试该源
    if source != "auto" and source in sources:
        func, name = sources[source]
        news_list = func()
        if news_list:
            return news_list, name
        return None, None
    
    # 自动模式：依次尝试各个源（优先人民网，内容提取成功率高）
    priority_order = ["people", "sina", "163", "xinhua"]
    
    for source_key in priority_order:
        if source_key in sources:
            func, name = sources[source_key]
            news_list = func()
            if news_list:
                return news_list, name
    
    return None, None


def query_news(params=None):
    """
    查询热点新闻（供语音助手调用）
    返回前5条新闻标题
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 新闻标题列表
    """
    global _news_cache
    
    try:
        print("\n📰 开始查询热点新闻...")
        
        # 获取新闻
        news_list, source = get_hot_news()
        
        if not news_list:
            return "抱歉，暂时无法获取新闻。请稍后再试。"
        
        # 更新缓存
        _news_cache["news_list"] = news_list
        _news_cache["current_index"] = 0
        _news_cache["last_update"] = datetime.now()
        _news_cache["source"] = source
        
        # 构建回复（前5条）
        top_5 = news_list[:5]
        
        response = f"为你播报{source}前5条热点新闻：\n"
        for i, news in enumerate(top_5, 1):
            title = news.get("title", "")
            response += f"{i}. {title}\n"
        
        response += '\n你可以说"第几条"来了解详情，或说"更多新闻"查看其他新闻。'
        
        print(f"✅ 新闻查询成功")
        return response
    
    except Exception as e:
        print(f"❌ 查询新闻失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，查询新闻出现错误：{str(e)}"


def get_news_detail(index_str):
    """
    获取指定新闻的详情
    
    Args:
        index_str: 新闻序号（如 "1", "第一条", "第2条"）
        
    Returns:
        str: 新闻详情（支持分段播放和打断）
    """
    global _news_cache
    
    try:
        # 🔥 设置播放状态为新闻
        from core.playback_state import playback_state
        
        # 检查是否有缓存的新闻
        if not _news_cache["news_list"]:
            return '请先说"查询新闻"或"今天有什么新闻"来获取新闻列表。'
        
        # 解析序号
        index_str = str(index_str).strip()
        
        # 处理各种输入格式
        index = None
        if index_str.isdigit():
            index = int(index_str) - 1
        elif "第" in index_str:
            # 提取数字
            match = re.search(r'\d+', index_str)
            if match:
                index = int(match.group()) - 1
        
        if index is None:
            return '请说出新闻的序号，比如"第一条"或"第2条"。'
        
        # 检查序号是否有效
        if index < 0 or index >= len(_news_cache["news_list"]):
            return f"没有第{index + 1}条新闻。当前共有{len(_news_cache['news_list'])}条新闻。"
        
        # 获取新闻
        news = _news_cache["news_list"][index]
        title = news.get("title", "")
        url = news.get("url", "")
        source = news.get("source", _news_cache['source'])
        
        # 🔥 设置播放状态
        playback_state.set_playing('news', f"第{index + 1}条新闻：{title}")
        
        # 爬取新闻详细内容
        content = extract_news_content(url, source)
        
        if content:
            # 🔥 使用分段播放格式（支持打断）
            # 第一段：标题（快速播放）
            prompt = f"第{index + 1}条新闻：{title}。"
            
            # 第二段：内容（可打断）
            # 将长内容分段（每300字一段，避免单次播放过长）
            segments = _split_content_into_segments(content, max_length=300)
            content_with_segments = "[SEGMENT]".join(segments)
            
            # 添加结束提示
            ending = f'你可以说"更多新闻"查看其他新闻，或说"切换新闻源"查看其他来源的新闻。'
            
            # 使用 [SPLIT] 分隔提示语和内容，使用 [SEGMENT] 分隔内容段落
            response = f"{prompt}[SPLIT]{content_with_segments}[SEGMENT]{ending}"
            
            print(f"✅ 返回第{index + 1}条新闻详情（共{len(segments)}段）")
            return response
        else:
            # 如果提取失败，显示基本信息
            response = f"第{index + 1}条新闻：{title}。来源：{source}。"
            response += f'抱歉，无法获取详细内容。你可以在浏览器中搜索"{title}"了解更多。'
            
            # 清除播放状态
            playback_state.clear()
            
            print(f"⚠️  第{index + 1}条新闻内容提取失败")
            return response
    
    except Exception as e:
        print(f"❌ 获取新闻详情失败: {e}")
        import traceback
        traceback.print_exc()
        
        # 清除播放状态
        try:
            from core.playback_state import playback_state
            playback_state.clear()
        except:
            pass
        
        return f"抱歉，获取新闻详情出现错误：{str(e)}"


def _split_content_into_segments(content, max_length=300):
    """
    将长内容分割成多个段落（用于分段播放）
    
    Args:
        content: 完整内容
        max_length: 每段最大长度
        
    Returns:
        list: 段落列表
    """
    if not content:
        return []
    
    # 如果内容不长，直接返回
    if len(content) <= max_length:
        return [content]
    
    segments = []
    current_segment = ""
    
    # 按句子分割（优先按句号、问号、感叹号分割）
    sentences = re.split(r'([。！？\.\!\?])', content)
    
    for i in range(0, len(sentences), 2):
        sentence = sentences[i]
        punctuation = sentences[i + 1] if i + 1 < len(sentences) else ""
        full_sentence = sentence + punctuation
        
        # 如果当前段落加上新句子不超过最大长度，就添加
        if len(current_segment) + len(full_sentence) <= max_length:
            current_segment += full_sentence
        else:
            # 否则，保存当前段落，开始新段落
            if current_segment:
                segments.append(current_segment.strip())
            current_segment = full_sentence
    
    # 添加最后一段
    if current_segment:
        segments.append(current_segment.strip())
    
    return segments


def get_more_news(params=None):
    """
    获取更多新闻（第6-10条）
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 新闻标题列表
    """
    global _news_cache
    
    try:
        # 检查是否有缓存的新闻
        if not _news_cache["news_list"]:
            return '请先说"查询新闻"或"今天有什么新闻"来获取新闻列表。'
        
        # 获取下一批新闻（每次5条）
        start_index = _news_cache["current_index"] + 5
        end_index = start_index + 5
        
        if start_index >= len(_news_cache["news_list"]):
            return '已经没有更多新闻了。你可以说"查询新闻"重新获取最新新闻，或说"切换新闻源"查看其他来源的新闻。'
        
        news_batch = _news_cache["news_list"][start_index:end_index]
        
        # 更新当前索引
        _news_cache["current_index"] = start_index
        
        # 构建回复
        source = _news_cache["source"]
        response = f"继续为你播报{source}：\n"
        for i, news in enumerate(news_batch, start_index + 1):
            title = news.get("title", "")
            response += f"{i}. {title}\n"
        
        if end_index < len(_news_cache["news_list"]):
            response += '\n你可以说"第几条"来了解详情，或说"更多新闻"查看其他新闻。'
        else:
            response += '\n这是最后一批新闻了。你可以说"第几条"来了解详情，或说"切换新闻源"查看其他来源的新闻。'
        
        print(f"✅ 返回第{start_index + 1}-{min(end_index, len(_news_cache['news_list']))}条新闻")
        return response
    
    except Exception as e:
        print(f"❌ 获取更多新闻失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，获取更多新闻出现错误：{str(e)}"


def switch_news_source(params=None):
    """
    切换新闻源
    
    Args:
        params: 参数（可选）
        
    Returns:
        str: 新的新闻源的新闻列表
    """
    global _news_cache
    
    try:
        print("\n📰 切换新闻源...")
        
        # 获取当前新闻源
        current_source = _news_cache.get("source", "")
        
        # 定义新闻源优先级
        sources_priority = ["people", "sina", "163", "xinhua"]
        source_names = {
            "people": "人民网",
            "sina": "新浪新闻",
            "163": "网易新闻",
            "xinhua": "新华网"
        }
        
        # 找到当前源的索引
        current_index = -1
        for i, (key, name) in enumerate(source_names.items()):
            if name == current_source:
                current_index = i
                break
        
        # 尝试下一个源
        tried_sources = []
        for i in range(len(sources_priority)):
            next_index = (current_index + 1 + i) % len(sources_priority)
            source_key = sources_priority[next_index]
            source_name = source_names[source_key]
            
            # 跳过当前源
            if source_name == current_source:
                continue
            
            tried_sources.append(source_name)
            
            # 尝试获取新闻
            news_list, source = get_hot_news(source=source_key)
            
            if news_list:
                # 更新缓存
                _news_cache["news_list"] = news_list
                _news_cache["current_index"] = 0
                _news_cache["last_update"] = datetime.now()
                _news_cache["source"] = source
                
                # 构建回复（前5条）
                top_5 = news_list[:5]
                
                response = f"已切换到{source}，为你播报前5条热点新闻：\n"
                for i, news in enumerate(top_5, 1):
                    title = news.get("title", "")
                    response += f"{i}. {title}\n"
                
                response += '\n你可以说"第几条"来了解详情，或说"更多新闻"查看其他新闻。'
                
                print(f"✅ 已切换到{source}")
                return response
        
        # 所有源都失败
        return f"抱歉，尝试了{', '.join(tried_sources)}，都无法获取新闻。请稍后再试。"
    
    except Exception as e:
        print(f"❌ 切换新闻源失败: {e}")
        import traceback
        traceback.print_exc()
        return f"抱歉，切换新闻源出现错误：{str(e)}"


# ============ 测试代码 ============

if __name__ == "__main__":
    print("=" * 60)
    print("新闻查询工具测试（爬虫版）")
    print("=" * 60)
    
    # 测试1: 查询新闻
    print("\n测试1: 查询热点新闻")
    print("-" * 60)
    result = query_news()
    print(f"\n结果:\n{result}")
    
    # 测试2: 获取新闻详情
    print("\n" + "=" * 60)
    print("测试2: 获取第1条新闻详情")
    print("-" * 60)
    result = get_news_detail("1")
    print(f"\n结果:\n{result}")
    
    # 测试3: 获取更多新闻
    print("\n" + "=" * 60)
    print("测试3: 获取更多新闻")
    print("-" * 60)
    result = get_more_news()
    print(f"\n结果:\n{result}")
    
    # 测试4: 切换新闻源
    print("\n" + "=" * 60)
    print("测试4: 切换新闻源")
    print("-" * 60)
    result = switch_news_source()
    print(f"\n结果:\n{result}")
