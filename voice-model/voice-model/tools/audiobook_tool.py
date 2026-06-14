"""
听书工具
提供小说朗读功能
"""

import os
import json
import re
from datetime import datetime


# 配置
AUDIOBOOKS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'audiobooks')
BOOKS_DIR = os.path.join(AUDIOBOOKS_DIR, 'books')
CACHE_DIR = os.path.join(AUDIOBOOKS_DIR, 'cache')
METADATA_FILE = os.path.join(CACHE_DIR, 'metadata.json')

# 🔥 书籍分类配置
CATEGORIES = {
    '科幻': 'scifi',
    '古典': 'classic',
    '现代': 'modern',
    '外国': 'foreign',
    '历史': 'history',
    '武侠': 'wuxia',
    '言情': 'romance',
    '悬疑': 'mystery'
}

# 全局状态管理
_audiobook_state = {
    'current_book': None,       # 当前书籍文件名
    'book_title': None,         # 书名
    'current_chapter': 0,       # 当前章节索引
    'current_segment': 0,       # 当前段落索引
    'is_playing': False,        # 是否正在播放
    'chapters': [],             # 章节列表
    'segments': [],             # 当前章节的段落列表
    'total_chapters': 0,        # 总章节数
    'current_category': None,   # 🔥 当前选择的分类
    'category_books': []        # 🔥 当前分类下的书籍列表
}


# ==================== 辅助函数 ====================

def detect_encoding(file_path):
    """检测文件编码"""
    encodings = ['utf-8', 'gbk', 'gb2312', 'utf-16']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read(1000)
                # 检查是否有乱码
                if '�' not in content and len(content) > 0:
                    return encoding
        except:
            continue
    
    return 'gbk'  # 默认返回gbk


def load_metadata():
    """加载元数据"""
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'books': {}, 'settings': {}}


def save_metadata(metadata):
    """保存元数据"""
    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


def parse_chapters(file_path, encoding, max_chapters=None):
    """
    解析章节
    
    Args:
        file_path: 文件路径
        encoding: 文件编码
        max_chapters: 最多解析多少章（None表示全部解析）
    
    Returns:
        tuple: (chapters列表, 总章节数)
    """
    import time
    start_time = time.time()
    
    with open(file_path, 'r', encoding=encoding) as f:
        content = f.read()
    
    lines = content.split('\n')
    
    # 章节模式（按优先级）
    patterns = [
        r'^(上部|下部)\s+.+\s+(序章|第\d+节)',  # 三体格式
        r'^第[一二三四五六七八九十百千\d]+章\s*.{0,30}$',
        r'^第[一二三四五六七八九十百千\d]+回\s*.{0,30}$',
        r'^Chapter\s+\d+',
        r'^\d{3,4}\s*.{0,30}$',
    ]
    
    chapters = []
    total_chapters = 0  # 总章节数
    
    # 尝试每种模式
    for pattern in patterns:
        temp_chapters = []
        current_chapter = None
        current_content = []
        chapter_count = 0  # 当前模式找到的章节数
        
        for line in lines:
            line_stripped = line.strip()
            
            if re.match(pattern, line_stripped, re.IGNORECASE):
                chapter_count += 1
                
                # 保存上一章（如果在限制范围内）
                if current_chapter and (max_chapters is None or len(temp_chapters) < max_chapters):
                    temp_chapters.append({
                        'title': current_chapter,
                        'content': '\n'.join(current_content).strip()
                    })
                
                # 如果已达到限制，只统计不解析内容
                if max_chapters and len(temp_chapters) >= max_chapters:
                    current_chapter = None
                    current_content = []
                    continue
                
                # 开始新章
                current_chapter = line_stripped
                current_content = []
            else:
                if current_chapter and line_stripped:
                    current_content.append(line)
        
        # 保存最后一章
        if current_chapter and (max_chapters is None or len(temp_chapters) < max_chapters):
            temp_chapters.append({
                'title': current_chapter,
                'content': '\n'.join(current_content).strip()
            })
        
        # 如果找到至少3章，认为成功
        if chapter_count >= 3:
            chapters = temp_chapters
            total_chapters = chapter_count
            break
    
    # 如果没找到章节，按字数分段
    if not chapters:
        chapters = split_by_length(content)
        total_chapters = len(chapters)
    
    elapsed = time.time() - start_time
    print(f"⏱️  解析耗时: {elapsed:.2f}秒 (解析了{len(chapters)}章，共{total_chapters}章)")
    
    return chapters, total_chapters
    
    return chapters


def split_by_length(content, chunk_size=5000):
    """按字数分段（无章节标题时使用）"""
    paragraphs = re.split(r'\n\s*\n', content)
    
    chapters = []
    current_content = []
    current_length = 0
    chapter_num = 1
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        current_content.append(para)
        current_length += len(para)
        
        if current_length >= chunk_size:
            chapters.append({
                'title': f'第{chapter_num}部分',
                'content': '\n\n'.join(current_content)
            })
            current_content = []
            current_length = 0
            chapter_num += 1
    
    if current_content:
        chapters.append({
            'title': f'第{chapter_num}部分',
            'content': '\n\n'.join(current_content)
        })
    
    return chapters


def split_to_segments(text, max_length=150):
    """
    将文本分成适合TTS的段落
    
    Args:
        text: 要分割的文本
        max_length: 每段最大字数（默认150字，约10-15秒朗读时间）
    
    Returns:
        list: 分割后的段落列表
    """
    # 按段落分割
    paragraphs = text.split('\n\n')
    
    segments = []
    current = ""
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        
        # 如果单个段落就超过max_length，需要按句子分割
        if len(para) > max_length:
            # 按句子分割（中文句号、问号、感叹号）
            import re
            sentences = re.split(r'([。！？])', para)
            
            # 重新组合句子和标点
            temp_sentences = []
            for i in range(0, len(sentences)-1, 2):
                if i+1 < len(sentences):
                    temp_sentences.append(sentences[i] + sentences[i+1])
            
            # 如果最后一个元素不是标点，也加入
            if len(sentences) % 2 == 1 and sentences[-1]:
                temp_sentences.append(sentences[-1])
            
            # 将句子组合成段落
            for sentence in temp_sentences:
                if len(current) + len(sentence) < max_length:
                    current += sentence
                else:
                    if current:
                        segments.append(current.strip())
                    current = sentence
        else:
            # 如果当前段落加上新段落不超过max_length
            if len(current) + len(para) < max_length:
                current += para + "\n\n"
            else:
                if current:
                    segments.append(current.strip())
                current = para + "\n\n"
    
    if current:
        segments.append(current.strip())
    
    return segments


def save_progress():
    """保存阅读进度"""
    if not _audiobook_state['current_book']:
        return
    
    metadata = load_metadata()
    book_name = _audiobook_state['current_book']
    
    if book_name not in metadata['books']:
        metadata['books'][book_name] = {}
    
    metadata['books'][book_name].update({
        'current_chapter': _audiobook_state['current_chapter'],
        'current_segment': _audiobook_state['current_segment'],
        'last_read': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    
    save_metadata(metadata)
    print(f"💾 已保存进度: 第{_audiobook_state['current_chapter']+1}章 第{_audiobook_state['current_segment']+1}段")


# ==================== 核心功能函数 ====================

def list_categories(params=None):
    """
    列出书籍分类（带序号）
    
    Returns:
        str: 分类列表（带序号）
    """
    print("📚 正在列出书籍分类...")
    
    # 检查哪些分类有书籍
    available_categories = []
    category_names = []  # 保存分类名称（用于序号选择）
    
    for category_name, category_dir in CATEGORIES.items():
        category_path = os.path.join(BOOKS_DIR, category_dir)
        if os.path.exists(category_path):
            books = [f for f in os.listdir(category_path) if f.endswith('.txt')]
            if books:
                category_names.append(category_name)
                available_categories.append(f"{len(category_names)}号{category_name}（{len(books)}本）")
    
    # 检查根目录是否有书籍
    if os.path.exists(BOOKS_DIR):
        root_books = [f for f in os.listdir(BOOKS_DIR) if f.endswith('.txt') and os.path.isfile(os.path.join(BOOKS_DIR, f))]
        if root_books:
            category_names.append("其他")
            available_categories.append(f"{len(category_names)}号其他（{len(root_books)}本）")
    
    if not available_categories:
        return "还没有添加任何书籍。请将TXT文件放入audiobooks/books/目录或分类文件夹"
    
    # 🔥 保存分类列表到状态（用于序号选择）
    _audiobook_state['available_categories'] = category_names
    
    categories_text = '、'.join(available_categories)
    return f"有{categories_text}，你想听哪类书？可以说分类名或序号"


def list_books_in_category(category_name):
    """
    列出指定分类下的书籍（带序号）
    支持通过分类名或序号选择
    
    Args:
        category_name: 分类名称（如"科幻"、"古典"）或序号（如"1"、"2"）
        
    Returns:
        str: 该分类下的书籍列表（带序号）
    """
    print(f"📚 正在列出{category_name}类书籍...")
    
    # 🔥 检查是否是序号选择
    import re
    
    # 中文数字映射
    chinese_numbers = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10
    }
    
    category_number = None
    category_name_clean = category_name.strip()
    
    # 🔥 更严格的序号识别：只有纯数字或明确的序号格式才识别为序号
    # 1. 纯阿拉伯数字（如"1"、"2"）
    if category_name_clean.isdigit():
        category_number = int(category_name_clean)
    # 2. 带单位的数字（如"1号"、"第1类"、"2号"）
    elif re.match(r'^(\d+)[号类个]$', category_name_clean):
        match = re.match(r'^(\d+)[号类个]$', category_name_clean)
        category_number = int(match.group(1))
    elif re.match(r'^第(\d+)[号类个]$', category_name_clean):
        match = re.match(r'^第(\d+)[号类个]$', category_name_clean)
        category_number = int(match.group(1))
    # 3. 中文数字（如"第一个"、"第二类"、"一"）
    elif re.match(r'^第?([一二三四五六七八九十])[号类个]?$', category_name_clean):
        match = re.match(r'^第?([一二三四五六七八九十])[号类个]?$', category_name_clean)
        chinese_num = match.group(1)
        if chinese_num in chinese_numbers:
            category_number = chinese_numbers[chinese_num]
    
    # 如果识别到序号，且有保存的分类列表
    if category_number and _audiobook_state.get('available_categories'):
        categories = _audiobook_state['available_categories']
        
        if 1 <= category_number <= len(categories):
            # 使用序号选择分类
            category_name = categories[category_number - 1]
            print(f"   ✅ 通过序号选择分类: {category_number} → {category_name}")
        else:
            return f"序号{category_number}超出范围，当前只有{len(categories)}个分类"
    
    # 查找匹配的分类
    category_dir = None
    
    # 精确匹配
    if category_name in CATEGORIES:
        category_dir = CATEGORIES[category_name]
    else:
        # 模糊匹配
        for cat_name, cat_dir in CATEGORIES.items():
            if category_name in cat_name or cat_name in category_name:
                category_dir = cat_dir
                category_name = cat_name
                break
    
    # 如果是"其他"，查找根目录
    if not category_dir and category_name in ['其他', '其它', '别的', '其他的']:
        category_path = BOOKS_DIR
    elif category_dir:
        category_path = os.path.join(BOOKS_DIR, category_dir)
    else:
        return f"没有找到'{category_name}'这个分类。可用分类：{'、'.join(CATEGORIES.keys())}"
    
    if not os.path.exists(category_path):
        return f"{category_name}类还没有书籍"
    
    # 获取书籍列表
    books = []
    if category_path == BOOKS_DIR:
        # 根目录：只列出文件，不包括文件夹
        for file in os.listdir(category_path):
            if file.endswith('.txt') and os.path.isfile(os.path.join(category_path, file)):
                books.append(file[:-4])
    else:
        # 分类目录：列出所有txt文件
        for file in os.listdir(category_path):
            if file.endswith('.txt'):
                books.append(file[:-4])
    
    if not books:
        return f"{category_name}类还没有书籍"
    
    # 🔥 保存当前分类和书籍列表到状态（用于序号选择）
    _audiobook_state['current_category'] = category_name
    _audiobook_state['category_books'] = books
    
    if len(books) == 1:
        return f"{category_name}类有《{books[0]}》，要开始吗？"
    elif len(books) <= 5:
        # 少于5本，带序号列出
        books_with_num = []
        for i, book in enumerate(books, 1):
            books_with_num.append(f"{i}号《{book}》")
        books_text = '、'.join(books_with_num)
        return f"{category_name}类有{books_text}，你想听哪本？可以说书名或序号"
    else:
        # 超过5本，列出前5本并提示
        books_with_num = []
        for i, book in enumerate(books[:5], 1):
            books_with_num.append(f"{i}号《{book}》")
        books_text = '、'.join(books_with_num)
        return f"{category_name}类有{len(books)}本书，比如{books_text}等，你想听哪本？可以说书名或序号"


def list_books(params=None):
    """
    列出可用书籍（兼容旧版，现在引导用户选择分类）
    
    Returns:
        str: 书籍列表或分类提示
    """
    print("📚 正在列出可用书籍...")
    
    # 统计所有书籍数量
    total_books = 0
    
    # 统计分类书籍
    for category_dir in CATEGORIES.values():
        category_path = os.path.join(BOOKS_DIR, category_dir)
        if os.path.exists(category_path):
            books = [f for f in os.listdir(category_path) if f.endswith('.txt')]
            total_books += len(books)
    
    # 统计根目录书籍
    if os.path.exists(BOOKS_DIR):
        root_books = [f for f in os.listdir(BOOKS_DIR) if f.endswith('.txt') and os.path.isfile(os.path.join(BOOKS_DIR, f))]
        total_books += len(root_books)
    
    if total_books == 0:
        return "还没有添加任何书籍。请将TXT文件放入audiobooks/books/目录"
    elif total_books <= 3:
        # 书籍很少，直接列出所有书
        all_books = []
        
        # 收集所有书籍
        for category_dir in CATEGORIES.values():
            category_path = os.path.join(BOOKS_DIR, category_dir)
            if os.path.exists(category_path):
                for file in os.listdir(category_path):
                    if file.endswith('.txt'):
                        all_books.append(file[:-4])
        
        if os.path.exists(BOOKS_DIR):
            for file in os.listdir(BOOKS_DIR):
                if file.endswith('.txt') and os.path.isfile(os.path.join(BOOKS_DIR, file)):
                    all_books.append(file[:-4])
        
        if len(all_books) == 1:
            return f"有《{all_books[0]}》可以听，要开始吗？"
        else:
            books_text = '》、《'.join(all_books)
            return f"有《{books_text}》可以听，你想听哪本？"
    else:
        # 书籍较多，引导用户选择分类
        return f"有{total_books}本书可以听。你想听什么类型的书？比如科幻、古典、现代、外国名著等"


def start_reading(book_name):
    """
    开始听书（支持书名或序号）
    
    Args:
        book_name: 书名（可以是部分匹配）或序号（如"1"、"2"）
        
    Returns:
        str: 开始播放的提示
    """
    print(f"📖 正在打开: {book_name}")
    
    # 🔥 检查是否是序号选择
    book_name_clean = book_name.strip()
    
    # 提取数字（支持"1"、"第1本"、"1号"、"第一本"等）
    import re
    
    # 中文数字映射
    chinese_numbers = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10
    }
    
    book_number = None
    
    # 🔥 更严格的序号识别：只有纯数字或明确的序号格式才识别为序号
    # 1. 纯阿拉伯数字（如"1"、"2"）
    if book_name_clean.isdigit():
        book_number = int(book_name_clean)
    # 2. 带单位的数字（如"1号"、"第1本"、"2号"）
    elif re.match(r'^(\d+)[号本]$', book_name_clean):
        match = re.match(r'^(\d+)[号本]$', book_name_clean)
        book_number = int(match.group(1))
    elif re.match(r'^第(\d+)[号本]$', book_name_clean):
        match = re.match(r'^第(\d+)[号本]$', book_name_clean)
        book_number = int(match.group(1))
    # 3. 中文数字（如"第一本"、"第二号"、"一"）
    elif re.match(r'^第?([一二三四五六七八九十])[号本]?$', book_name_clean):
        match = re.match(r'^第?([一二三四五六七八九十])[号本]?$', book_name_clean)
        chinese_num = match.group(1)
        if chinese_num in chinese_numbers:
            book_number = chinese_numbers[chinese_num]
    
    # 如果识别到序号，且有保存的书籍列表
    if book_number and _audiobook_state.get('category_books'):
        books = _audiobook_state['category_books']
        
        if 1 <= book_number <= len(books):
            # 使用序号选择书籍
            selected_book = books[book_number - 1]
            print(f"   ✅ 通过序号选择: {book_number} → 《{selected_book}》")
            book_name_clean = selected_book
            # 🔥 标记为序号选择，跳过后续的清理逻辑
            is_number_selection = True
        else:
            return f"序号{book_number}超出范围，当前列表只有{len(books)}本书"
    else:
        is_number_selection = False
    
    # 查找匹配的书籍（在所有目录中查找）
    if not os.path.exists(BOOKS_DIR):
        return "书籍目录不存在"
    
    # 获取所有书籍（包括分类目录）
    all_books = []
    
    # 🔥 搜索分类目录
    for category_dir in CATEGORIES.values():
        category_path = os.path.join(BOOKS_DIR, category_dir)
        if os.path.exists(category_path):
            for file in os.listdir(category_path):
                if file.endswith('.txt'):
                    all_books.append((file, category_path))
    
    # 🔥 搜索根目录
    for file in os.listdir(BOOKS_DIR):
        file_path = os.path.join(BOOKS_DIR, file)
        if file.endswith('.txt') and os.path.isfile(file_path):
            all_books.append((file, BOOKS_DIR))
    
    if not all_books:
        return "还没有添加任何书籍"
    
    # 🔥 如果不是序号选择，清理用户输入
    if not is_number_selection:
        # 清理用户输入（去除常见的前缀后缀和语气词）
        # 去除前缀
        prefixes = ['《', '书名：', '书名:', '听', '播放', '我想听', '我要听', '我想', '我要', 
                    '读', '念', '讲', '说', '放', '播', '开始听', '开始播放', '开始读', '开始念']
        for prefix in prefixes:
            if book_name_clean.startswith(prefix):
                book_name_clean = book_name_clean[len(prefix):]
        
        # 去除后缀
        suffixes = ['》', '这本书', '小说', '书', '吧', '呢', '啊', '呀', '吗']
        for suffix in suffixes:
            if book_name_clean.endswith(suffix):
                book_name_clean = book_name_clean[:-len(suffix)]
        
        book_name_clean = book_name_clean.strip()
    
    # 如果清理后为空，且只有一本书，直接返回
    if not book_name_clean and len(all_books) == 1:
        matched_book, book_dir = all_books[0]
    else:
        # 匹配策略（按优先级）
        matched_book = None
        book_dir = None
        
        # 1. 精确匹配（去掉.txt后缀）
        for file, dir_path in all_books:
            if file[:-4] == book_name_clean:
                matched_book = file
                book_dir = dir_path
                break
        
        # 2. 包含匹配（书名包含用户输入）
        if not matched_book:
            for file, dir_path in all_books:
                file_name = file[:-4]
                if book_name_clean in file_name:
                    matched_book = file
                    book_dir = dir_path
                    break
        
        # 3. 反向包含匹配（用户输入包含书名）
        if not matched_book:
            for file, dir_path in all_books:
                file_name = file[:-4]
                if file_name in book_name_clean:
                    matched_book = file
                    book_dir = dir_path
                    break
        
        # 4. 模糊匹配（去掉数字、标点、空格等）
        if not matched_book:
            import re
            # 提取中文字符
            book_name_chars = re.sub(r'[^\u4e00-\u9fa5]', '', book_name_clean)
            
            for file, dir_path in all_books:
                file_name = file[:-4]
                file_chars = re.sub(r'[^\u4e00-\u9fa5]', '', file_name)
                
                # 如果用户输入的中文字符都在书名中
                if book_name_chars and all(c in file_chars for c in book_name_chars):
                    matched_book = file
                    book_dir = dir_path
                    break
        
        # 5. 拼音首字母匹配（可选，暂不实现）
        
        if not matched_book:
            # 如果只有一本书，直接返回
            if len(all_books) == 1:
                matched_book, book_dir = all_books[0]
            else:
                available_books = '、'.join([f[0][:-4] for f in all_books[:10]])  # 最多显示10本
                if len(all_books) > 10:
                    available_books += f"等{len(all_books)}本"
                return f"没有找到《{book_name}》这本书。可用的书籍：{available_books}"
    
    # 加载书籍
    book_path = os.path.join(book_dir, matched_book)
    encoding = detect_encoding(book_path)
    
    print(f"📝 检测到编码: {encoding}")
    
    # 🔥 懒加载优化：只解析前5章
    print("🚀 使用懒加载模式，只解析前5章...")
    chapters, total_chapters = parse_chapters(book_path, encoding, max_chapters=5)
    
    if not chapters:
        return "无法解析这本书的章节"
    
    # 更新状态
    _audiobook_state['current_book'] = matched_book
    _audiobook_state['book_title'] = matched_book[:-4]
    _audiobook_state['chapters'] = chapters
    _audiobook_state['total_chapters'] = total_chapters  # 使用实际的总章节数
    _audiobook_state['is_playing'] = True
    
    # 检查是否有保存的进度
    metadata = load_metadata()
    if matched_book in metadata['books']:
        saved_chapter = metadata['books'][matched_book].get('current_chapter', 0)
        saved_segment = metadata['books'][matched_book].get('current_segment', 0)
        
        # 如果保存的章节超出已加载范围，需要重新加载
        if saved_chapter >= len(chapters):
            print(f"⚠️  保存的章节({saved_chapter})超出已加载范围，重新加载...")
            chapters, total_chapters = parse_chapters(book_path, encoding, max_chapters=saved_chapter + 3)
            _audiobook_state['chapters'] = chapters
        
        if saved_chapter > 0 or saved_segment > 0:
            _audiobook_state['current_chapter'] = saved_chapter
            _audiobook_state['current_segment'] = saved_segment
            
            # 获取保存的章节内容
            chapter = chapters[saved_chapter]
            segments = split_to_segments(chapter['content'])
            _audiobook_state['segments'] = segments
            
            if not segments:
                return f"跳转到{chapter['title']}，但内容为空"
            
            # 🔥 从保存的段落开始播放
            chapter_title = chapter['title']
            remaining_segments = segments[saved_segment:]
            
            if not remaining_segments:
                # 如果当前章节已播放完，跳到下一章
                return next_chapter()
            
            # 提示语
            prompt = f"继续播放《{_audiobook_state['book_title']}》，从{chapter_title}第{saved_segment+1}段开始。"
            
            # 将剩余段落用[SEGMENT]连接
            all_segments = "[SEGMENT]".join(remaining_segments)
            
            # 使用[SPLIT]分隔提示语和内容
            response = f"{prompt}[SPLIT]{all_segments}"
            
            print(f"✅ 继续播放: {chapter_title} 第{saved_segment+1}段 (共{len(remaining_segments)}段)")
            return response
    
    # 从头开始
    _audiobook_state['current_chapter'] = 0
    _audiobook_state['current_segment'] = 0
    
    # 获取第一章内容
    first_chapter = chapters[0]
    segments = split_to_segments(first_chapter['content'])
    _audiobook_state['segments'] = segments
    
    if not segments:
        return "第一章内容为空"
    
    # 🔥 连续播放优化：返回所有段落
    chapter_title = first_chapter['title']
    
    # 提示语
    prompt = f"开始播放《{_audiobook_state['book_title']}》{chapter_title}。"
    
    # 将所有段落用[SEGMENT]连接
    all_segments = "[SEGMENT]".join(segments)
    
    # 使用[SPLIT]分隔提示语和内容
    response = f"{prompt}[SPLIT]{all_segments}"
    
    print(f"✅ 开始播放: {chapter_title} (共{len(segments)}段)")
    return response


def pause_reading(params=None):
    """
    暂停听书
    
    Returns:
        str: 暂停提示
    """
    print("⏸️ 暂停播放...")
    
    if not _audiobook_state['is_playing']:
        return "当前没有在听书"
    
    _audiobook_state['is_playing'] = False
    
    # 保存进度
    save_progress()
    
    chapter_num = _audiobook_state['current_chapter'] + 1
    segment_num = _audiobook_state['current_segment'] + 1
    chapter_title = _audiobook_state['chapters'][_audiobook_state['current_chapter']]['title']
    
    return f"已暂停，当前在{chapter_title}第{segment_num}段。说'继续'可以继续播放"


def resume_reading(params=None):
    """
    继续听书
    
    Returns:
        str: 继续播放的内容
    """
    print("▶️ 继续播放...")
    
    if not _audiobook_state['current_book']:
        return "还没有开始听书。说'我想听书'开始"
    
    # 🔥 检查是否已经播放完当前章节
    chapter_idx = _audiobook_state['current_chapter']
    segment_idx = _audiobook_state['current_segment']
    
    # 如果segments为空，重新分段
    if not _audiobook_state['segments'] and _audiobook_state['chapters']:
        chapter = _audiobook_state['chapters'][chapter_idx]
        _audiobook_state['segments'] = split_to_segments(chapter['content'])
    
    segments = _audiobook_state['segments']
    
    # 如果当前段落索引超出范围，说明章节已播放完
    if segment_idx >= len(segments):
        _audiobook_state['is_playing'] = False
        return "当前章节已播放完毕，说'下一章'继续"
    
    # 🔥 如果标记为正在播放，但实际上可以继续，重置标记
    if _audiobook_state['is_playing']:
        # 检查是否真的在播放（通过检查是否有剩余段落）
        if segment_idx < len(segments):
            # 有剩余段落，可以继续播放
            print("   ℹ️  重置播放状态，继续播放剩余段落")
        else:
            return "已经在播放中了"
    
    _audiobook_state['is_playing'] = True
    
    # 获取当前段落
    chapter = _audiobook_state['chapters'][chapter_idx]
    
    # 🔥 连续播放：返回从当前位置到章节结束的所有段落
    chapter_title = chapter['title']
    remaining_segments = segments[segment_idx:]
    
    prompt = f"继续播放{chapter_title}。"
    all_segments = "[SEGMENT]".join(remaining_segments)
    
    print(f"✅ 继续播放: {chapter_title} (剩余{len(remaining_segments)}段)")
    return f"{prompt}[SPLIT]{all_segments}"


def next_chapter(params=None):
    """
    下一章
    
    Returns:
        str: 下一章内容
    """
    print("⏭️ 跳转到下一章...")
    
    if not _audiobook_state['current_book']:
        return "还没有开始听书"
    
    current_idx = _audiobook_state['current_chapter']
    total = _audiobook_state['total_chapters']
    
    if current_idx >= total - 1:
        return "已经是最后一章了"
    
    # 跳转到下一章
    next_idx = current_idx + 1
    _audiobook_state['current_chapter'] = next_idx
    _audiobook_state['current_segment'] = 0
    _audiobook_state['is_playing'] = True
    
    # 🔥 懒加载：检查是否需要加载更多章节
    if next_idx >= len(_audiobook_state['chapters']):
        print(f"📚 需要加载更多章节（当前到第{len(_audiobook_state['chapters'])}章，需要第{next_idx+1}章）...")
        book_path = os.path.join(BOOKS_DIR, _audiobook_state['current_book'])
        encoding = detect_encoding(book_path)
        
        # 加载到目标章节+3章
        chapters, total_chapters = parse_chapters(book_path, encoding, max_chapters=next_idx + 4)
        _audiobook_state['chapters'] = chapters
        _audiobook_state['total_chapters'] = total_chapters
    
    # 获取新章节
    chapter = _audiobook_state['chapters'][next_idx]
    segments = split_to_segments(chapter['content'])
    _audiobook_state['segments'] = segments
    
    # 保存进度
    save_progress()
    
    if not segments:
        return f"跳转到{chapter['title']}，但内容为空"
    
    # 🔥 连续播放：返回整章所有段落
    chapter_title = chapter['title']
    all_segments = "[SEGMENT]".join(segments)
    
    prompt = f"跳转到{chapter_title}。"
    print(f"✅ 跳转到下一章: {chapter_title} (共{len(segments)}段)")
    return f"{prompt}[SPLIT]{all_segments}"


def previous_chapter(params=None):
    """
    上一章
    
    Returns:
        str: 上一章内容
    """
    print("⏮️ 跳转到上一章...")
    
    if not _audiobook_state['current_book']:
        return "还没有开始听书"
    
    current_idx = _audiobook_state['current_chapter']
    
    if current_idx <= 0:
        return "已经是第一章了"
    
    # 跳转到上一章
    _audiobook_state['current_chapter'] = current_idx - 1
    _audiobook_state['current_segment'] = 0
    _audiobook_state['is_playing'] = True
    
    # 获取新章节
    chapter = _audiobook_state['chapters'][_audiobook_state['current_chapter']]
    segments = split_to_segments(chapter['content'])
    _audiobook_state['segments'] = segments
    
    # 保存进度
    save_progress()
    
    if not segments:
        return f"跳转到{chapter['title']}，但内容为空"
    
    # 🔥 连续播放：返回整章所有段落
    chapter_title = chapter['title']
    all_segments = "[SEGMENT]".join(segments)
    
    prompt = f"跳转到{chapter_title}。"
    print(f"✅ 跳转到上一章: {chapter_title} (共{len(segments)}段)")
    return f"{prompt}[SPLIT]{all_segments}"


def jump_to_chapter(params):
    """
    跳转到指定章节
    
    Args:
        params: 章节编号（如 "3" 或 "第三章"）
        
    Returns:
        str: 指定章节内容
    """
    print(f"🎯 跳转到指定章节: {params}")
    
    if not _audiobook_state['current_book']:
        return "还没有开始听书"
    
    # 解析章节编号
    chapter_num = None
    
    # 尝试提取数字
    import re
    
    # 中文数字映射
    chinese_numbers = {
        '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
        '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
        '零': 0
    }
    
    # 处理"第X章"格式
    match = re.search(r'第?([一二三四五六七八九十\d]+)[章节]?', params)
    if match:
        num_str = match.group(1)
        
        # 尝试转换为数字
        if num_str.isdigit():
            chapter_num = int(num_str)
        elif num_str in chinese_numbers:
            chapter_num = chinese_numbers[num_str]
        elif num_str == '十':
            chapter_num = 10
        elif num_str.startswith('十') and len(num_str) == 2:
            # 十一、十二等
            chapter_num = 10 + chinese_numbers.get(num_str[1], 0)
        elif num_str.endswith('十') and len(num_str) == 2:
            # 二十、三十等
            chapter_num = chinese_numbers.get(num_str[0], 0) * 10
        elif len(num_str) == 2 and num_str[0] in chinese_numbers and num_str[1] in chinese_numbers:
            # 二十一、三十五等
            if num_str[1] == '十':
                chapter_num = chinese_numbers[num_str[0]] * 10
            else:
                tens = chinese_numbers.get(num_str[0], 0)
                ones = chinese_numbers.get(num_str[1], 0)
                chapter_num = tens * 10 + ones
    
    # 如果还是没找到，尝试直接提取数字
    if chapter_num is None:
        match = re.search(r'\d+', params)
        if match:
            chapter_num = int(match.group())
    
    if chapter_num is None:
        return "无法识别章节编号，请说'第几章'或直接说数字"
    
    # 转换为索引（从0开始）
    target_idx = chapter_num - 1
    
    # 检查范围
    total_chapters = _audiobook_state['total_chapters']
    if target_idx < 0:
        return "章节编号不能小于1"
    
    if target_idx >= total_chapters:
        return f"这本书只有{total_chapters}章，无法跳转到第{chapter_num}章"
    
    # 🔥 懒加载：检查是否需要加载更多章节
    if target_idx >= len(_audiobook_state['chapters']):
        print(f"📚 需要加载更多章节（当前到第{len(_audiobook_state['chapters'])}章，需要第{chapter_num}章）...")
        book_path = os.path.join(BOOKS_DIR, _audiobook_state['current_book'])
        encoding = detect_encoding(book_path)
        
        # 加载到目标章节+3章
        chapters, total_chapters = parse_chapters(book_path, encoding, max_chapters=target_idx + 4)
        _audiobook_state['chapters'] = chapters
        _audiobook_state['total_chapters'] = total_chapters
    
    # 跳转到指定章节
    _audiobook_state['current_chapter'] = target_idx
    _audiobook_state['current_segment'] = 0
    _audiobook_state['is_playing'] = True
    
    # 获取新章节
    chapter = _audiobook_state['chapters'][target_idx]
    segments = split_to_segments(chapter['content'])
    _audiobook_state['segments'] = segments
    
    # 保存进度
    save_progress()
    
    if not segments:
        return f"跳转到{chapter['title']}，但内容为空"
    
    # 🔥 连续播放：返回整章所有段落
    chapter_title = chapter['title']
    all_segments = "[SEGMENT]".join(segments)
    
    prompt = f"好的，跳转到第{chapter_num}章：{chapter_title}。"
    print(f"✅ 跳转到第{chapter_num}章: {chapter_title} (共{len(segments)}段)")
    return f"{prompt}[SPLIT]{all_segments}"


def get_reading_status(params=None):
    """
    查询当前阅读状态
    
    Returns:
        str: 状态信息
    """
    print("📊 查询阅读状态...")
    
    if not _audiobook_state['current_book']:
        return "当前没有在听书"
    
    book_title = _audiobook_state['book_title']
    chapter_idx = _audiobook_state['current_chapter']
    total_chapters = _audiobook_state['total_chapters']
    chapter_title = _audiobook_state['chapters'][chapter_idx]['title']
    segment_idx = _audiobook_state['current_segment']
    is_playing = _audiobook_state['is_playing']
    
    status = "播放中" if is_playing else "已暂停"
    
    return f"正在听《{book_title}》，当前{chapter_title}第{segment_idx+1}段，共{total_chapters}章，{status}"


def stop_reading(params=None):
    """
    停止听书
    
    Returns:
        str: 停止提示
    """
    print("⏹️ 停止播放...")
    
    if not _audiobook_state['current_book']:
        return "当前没有在听书"
    
    book_title = _audiobook_state['book_title']
    
    # 保存进度
    save_progress()
    
    # 清除状态
    _audiobook_state['current_book'] = None
    _audiobook_state['book_title'] = None
    _audiobook_state['current_chapter'] = 0
    _audiobook_state['current_segment'] = 0
    _audiobook_state['is_playing'] = False
    _audiobook_state['chapters'] = []
    _audiobook_state['segments'] = []
    _audiobook_state['total_chapters'] = 0
    
    return f"已停止播放《{book_title}》，进度已保存"
