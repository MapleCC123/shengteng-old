"""
菜谱查询工具
提供菜谱查询功能（离线）
"""

import json
import random
import os


# 菜谱数据文件路径
RECIPE_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'recipes', 'common_dishes.json')

# 全局状态管理（记录当前正在做的菜）
_current_recipe_state = {
    'dish_name': None,      # 当前菜名
    'recipe': None,         # 当前菜谱数据
    'current_step': 0,      # 当前步骤索引（0表示还没开始）
    'total_steps': 0        # 总步骤数
}


def load_recipes():
    """
    加载菜谱数据
    
    Returns:
        dict: 菜谱字典
    """
    try:
        with open(RECIPE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ 加载菜谱失败: {e}")
        return {}


def search_recipe_by_name(dish_name):
    """
    按菜名查询菜谱（语音助手调用）
    
    Args:
        dish_name: 菜名
        
    Returns:
        str: 回复文本
    """
    print(f"🍳 正在查询菜谱: {dish_name}")
    
    recipes = load_recipes()
    
    if not recipes:
        return "抱歉，菜谱数据加载失败"
    
    # 精确匹配
    if dish_name in recipes:
        recipe = recipes[dish_name]
        return format_recipe_detail(dish_name, recipe)
    
    # 模糊匹配（去掉"的做法"、"怎么做"等）
    dish_name_clean = dish_name.replace('的做法', '').replace('怎么做', '').replace('如何做', '').strip()
    
    if dish_name_clean in recipes:
        recipe = recipes[dish_name_clean]
        return format_recipe_detail(dish_name_clean, recipe)
    
    # 别名匹配
    for name, recipe in recipes.items():
        if dish_name_clean in recipe.get('别名', []):
            return format_recipe_detail(name, recipe)
    
    # 部分匹配
    matched = []
    for name in recipes.keys():
        if dish_name_clean in name or name in dish_name_clean:
            matched.append(name)
    
    if matched:
        if len(matched) == 1:
            recipe = recipes[matched[0]]
            return format_recipe_detail(matched[0], recipe)
        else:
            return f"找到多道相关菜谱：{'、'.join(matched)}。请说具体的菜名"
    
    return f"抱歉，没有找到'{dish_name}'的菜谱。你可以说'今天吃什么'让我随机推荐"


def search_recipe_by_ingredient(ingredient):
    """
    按食材查询菜谱（语音助手调用）
    
    Args:
        ingredient: 食材名称
        
    Returns:
        str: 回复文本
    """
    print(f"🥬 正在查询包含'{ingredient}'的菜谱...")
    
    recipes = load_recipes()
    
    if not recipes:
        return "抱歉，菜谱数据加载失败"
    
    # 查找包含该食材的菜谱
    matched_dishes = []
    
    for dish_name, recipe in recipes.items():
        materials = recipe.get('材料', [])
        # 检查食材列表中是否包含该食材
        for material in materials:
            if ingredient in material:
                matched_dishes.append(dish_name)
                break
    
    if not matched_dishes:
        return f"抱歉，没有找到包含'{ingredient}'的菜谱"
    
    # 返回结果
    if len(matched_dishes) <= 5:
        dishes_text = '、'.join(matched_dishes)
        return f"{ingredient}可以做：{dishes_text}，一共{len(matched_dishes)}道菜"
    else:
        # 如果太多，只返回前5个
        dishes_text = '、'.join(matched_dishes[:5])
        return f"{ingredient}可以做：{dishes_text}等，一共{len(matched_dishes)}道菜"


def recommend_random_recipe(params=None):
    """
    随机推荐一道菜（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用，实际不使用）
        
    Returns:
        str: 回复文本
    """
    print("🎲 正在随机推荐菜谱...")
    
    recipes = load_recipes()
    
    if not recipes:
        return "抱歉，菜谱数据加载失败"
    
    # 随机选择一道菜
    dish_name = random.choice(list(recipes.keys()))
    recipe = recipes[dish_name]
    
    # 获取基本信息
    difficulty = recipe.get('难度', '未知')
    time = recipe.get('时间', '未知')
    tags = recipe.get('标签', [])
    tags_text = '、'.join(tags) if tags else ''
    
    response = f"推荐你做{dish_name}"
    
    if tags_text:
        response += f"，这是{tags_text}"
    
    response += f"，难度{difficulty}，大约需要{time}"
    
    print(f"✅ {response}")
    return response


def format_recipe_detail(dish_name, recipe):
    """
    格式化菜谱详情（启动逐步播报模式）
    
    Args:
        dish_name: 菜名
        recipe: 菜谱数据
        
    Returns:
        str: 格式化后的文本
    """
    # 保存到全局状态
    _current_recipe_state['dish_name'] = dish_name
    _current_recipe_state['recipe'] = recipe
    _current_recipe_state['current_step'] = 1  # 从第1步开始
    _current_recipe_state['total_steps'] = len(recipe.get('步骤', []))
    
    # 材料
    materials = recipe.get('材料', [])
    materials_text = '、'.join(materials)
    
    # 第一步
    steps = recipe.get('步骤', [])
    first_step = steps[0] if steps else '无步骤信息'
    
    # 基本信息
    time = recipe.get('时间', '未知')
    difficulty = recipe.get('难度', '未知')
    
    # 组合回复（只说材料和第一步）
    response = f"{dish_name}的做法：\n"
    response += f"需要的材料有：{materials_text}。\n"
    response += f"烹饪时间约{time}，难度{difficulty}。\n"
    response += f"第1步：{first_step}。\n"
    response += f"说'下一步'继续，一共{_current_recipe_state['total_steps']}步"
    
    print(f"✅ 找到菜谱: {dish_name}，启动逐步播报模式")
    return response


def get_next_step(params=None):
    """
    获取下一步骤（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用）
        
    Returns:
        str: 回复文本
    """
    print("⏭️ 获取下一步...")
    
    if not _current_recipe_state['dish_name']:
        return "你还没有开始做菜呢。先问我一道菜的做法吧"
    
    current = _current_recipe_state['current_step']
    total = _current_recipe_state['total_steps']
    
    # 检查是否已经是最后一步
    if current >= total:
        dish_name = _current_recipe_state['dish_name']
        # 清除状态
        _current_recipe_state['dish_name'] = None
        _current_recipe_state['recipe'] = None
        _current_recipe_state['current_step'] = 0
        _current_recipe_state['total_steps'] = 0
        return f"{dish_name}已经做完了，可以出锅享用了！"
    
    # 移动到下一步
    _current_recipe_state['current_step'] = current + 1
    next_step_index = _current_recipe_state['current_step'] - 1
    
    steps = _current_recipe_state['recipe'].get('步骤', [])
    next_step = steps[next_step_index]
    
    response = f"第{_current_recipe_state['current_step']}步：{next_step}"
    
    # 如果是最后一步，提示
    if _current_recipe_state['current_step'] == total:
        response += "。这是最后一步了"
    
    print(f"✅ 当前步骤: {_current_recipe_state['current_step']}/{total}")
    return response


def get_previous_step(params=None):
    """
    获取上一步骤（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用）
        
    Returns:
        str: 回复文本
    """
    print("⏮️ 获取上一步...")
    
    if not _current_recipe_state['dish_name']:
        return "你还没有开始做菜呢。先问我一道菜的做法吧"
    
    current = _current_recipe_state['current_step']
    
    # 检查是否已经是第一步
    if current <= 1:
        return "已经是第一步了"
    
    # 移动到上一步
    _current_recipe_state['current_step'] = current - 1
    prev_step_index = _current_recipe_state['current_step'] - 1
    
    steps = _current_recipe_state['recipe'].get('步骤', [])
    prev_step = steps[prev_step_index]
    
    response = f"第{_current_recipe_state['current_step']}步：{prev_step}"
    
    print(f"✅ 当前步骤: {_current_recipe_state['current_step']}/{_current_recipe_state['total_steps']}")
    return response


def repeat_current_step(params=None):
    """
    重复当前步骤（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用）
        
    Returns:
        str: 回复文本
    """
    print("🔁 重复当前步骤...")
    
    if not _current_recipe_state['dish_name']:
        return "你还没有开始做菜呢。先问我一道菜的做法吧"
    
    current = _current_recipe_state['current_step']
    
    if current == 0:
        return "还没有开始呢，说'下一步'开始做菜"
    
    current_step_index = current - 1
    steps = _current_recipe_state['recipe'].get('步骤', [])
    current_step = steps[current_step_index]
    
    response = f"第{current}步：{current_step}"
    
    print(f"✅ 重复步骤: {current}/{_current_recipe_state['total_steps']}")
    return response


def get_recipe_status(params=None):
    """
    查询当前做菜进度（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用）
        
    Returns:
        str: 回复文本
    """
    print("📊 查询做菜进度...")
    
    if not _current_recipe_state['dish_name']:
        return "你现在没有在做菜"
    
    dish_name = _current_recipe_state['dish_name']
    current = _current_recipe_state['current_step']
    total = _current_recipe_state['total_steps']
    
    if current == 0:
        return f"你正在准备做{dish_name}，还没有开始"
    elif current >= total:
        return f"{dish_name}已经做完了"
    else:
        return f"你正在做{dish_name}，当前是第{current}步，还有{total - current}步"


def cancel_recipe(params=None):
    """
    取消当前菜谱（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用）
        
    Returns:
        str: 回复文本
    """
    print("❌ 取消当前菜谱...")
    
    if not _current_recipe_state['dish_name']:
        return "你现在没有在做菜"
    
    dish_name = _current_recipe_state['dish_name']
    
    # 清除状态
    _current_recipe_state['dish_name'] = None
    _current_recipe_state['recipe'] = None
    _current_recipe_state['current_step'] = 0
    _current_recipe_state['total_steps'] = 0
    
    return f"好的，已取消{dish_name}的制作"


def jump_to_step(step_number):
    """
    跳转到指定步骤（语音助手调用）
    只查看，不改变当前进度
    
    Args:
        step_number: 步骤号（可以是数字、中文数字、或特殊关键词）
        
    Returns:
        str: 回复文本
    """
    print(f"⏭️ 跳转到步骤: {step_number}")
    
    if not _current_recipe_state['dish_name']:
        return "你还没有开始做菜呢。先问我一道菜的做法吧"
    
    total = _current_recipe_state['total_steps']
    
    # 解析步骤号
    try:
        # 处理特殊关键词
        if isinstance(step_number, str):
            step_str = step_number.strip()
            
            # 最后一步
            if any(k in step_str for k in ['最后', '最後', '末尾', '结尾']):
                target_step = total
            # 第一步
            elif any(k in step_str for k in ['第一', '开始', '起始', '首']):
                target_step = 1
            else:
                # 处理中文数字
                chinese_numbers = {
                    '一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
                    '六': 6, '七': 7, '八': 8, '九': 9, '十': 10,
                    '1': 1, '2': 2, '3': 3, '4': 4, '5': 5,
                    '6': 6, '7': 7, '8': 8, '9': 9, '10': 10
                }
                
                # 去掉"第"、"步"等字
                step_number_clean = step_str.replace('第', '').replace('步', '').strip()
                
                # 尝试直接查表
                if step_number_clean in chinese_numbers:
                    target_step = chinese_numbers[step_number_clean]
                else:
                    # 尝试转换为整数
                    target_step = int(step_number_clean)
        else:
            target_step = int(step_number)
    except:
        return "请说具体的步骤号，比如'第二步'、'第4步'、'第一步'或'最后一步'"
    
    # 检查步骤号是否有效
    if target_step < 1 or target_step > total:
        return f"步骤号无效，这道菜一共{total}步"
    
    # 获取指定步骤（不改变current_step）
    steps = _current_recipe_state['recipe'].get('步骤', [])
    target_step_content = steps[target_step - 1]
    
    response = f"第{target_step}步：{target_step_content}"
    
    # 特殊提示
    if target_step == total:
        response += "。这是最后一步"
    elif target_step == 1:
        response += "。这是第一步"
    
    # 提示当前进度
    current = _current_recipe_state['current_step']
    if current > 0 and current != target_step:
        response += f"。你当前做到第{current}步"
    
    print(f"✅ 查看步骤: {target_step}/{total}（当前进度: {current}/{total}）")
    return response


def filter_recipes_by_difficulty(difficulty):
    """
    按难度筛选菜谱（语音助手调用）
    
    Args:
        difficulty: 难度（简单、中等、困难）
        
    Returns:
        str: 回复文本
    """
    print(f"🔍 按难度筛选: {difficulty}")
    
    recipes = load_recipes()
    
    if not recipes:
        return "抱歉，菜谱数据加载失败"
    
    # 标准化难度名称（支持繁简体、同义词、拼音错误）
    difficulty_map = {
        # 简单
        '简单': '简单',
        '簡單': '简单',  # 繁体
        '容易': '简单',
        '快手': '简单',
        '简': '简单',
        '易': '简单',
        
        # 中等
        '中等': '中等',
        '一般': '中等',
        '中': '中等',
        '普通': '中等',
        
        # 困难
        '困难': '困难',
        '困難': '困难',  # 繁体
        '难': '困难',
        '難': '困难',  # 繁体
        '复杂': '困难',
        '複雜': '困难',  # 繁体
        '高级': '困难'
    }
    
    target_difficulty = difficulty_map.get(difficulty, difficulty)
    
    # 如果还是没匹配到，尝试模糊匹配
    if target_difficulty not in ['简单', '中等', '困难']:
        for key, value in difficulty_map.items():
            if key in difficulty or difficulty in key:
                target_difficulty = value
                break
    
    # 筛选菜谱
    matched_dishes = []
    for dish_name, recipe in recipes.items():
        if recipe.get('难度') == target_difficulty:
            matched_dishes.append(dish_name)
    
    if not matched_dishes:
        return f"抱歉，没有找到难度为'{difficulty}'的菜谱。可以试试'简单'、'中等'或'困难'"
    
    # 随机推荐一道
    recommended = random.choice(matched_dishes)
    recipe = recipes[recommended]
    time = recipe.get('时间', '未知')
    tags = recipe.get('标签', [])
    tags_text = '、'.join(tags) if tags else ''
    
    response = f"推荐你做{recommended}，难度{target_difficulty}，大约需要{time}"
    if tags_text:
        response += f"，这是{tags_text}"
    
    if len(matched_dishes) > 1:
        response += f"。还有{len(matched_dishes)-1}道{target_difficulty}的菜可以选择"
    
    print(f"✅ 找到{len(matched_dishes)}道{target_difficulty}的菜")
    return response


def filter_recipes_by_tag(tag):
    """
    按标签筛选菜谱（语音助手调用）
    支持按菜系、类型等筛选
    
    Args:
        tag: 标签（川菜、粤菜、汤菜、凉菜等）
        
    Returns:
        str: 回复文本
    """
    print(f"🔍 按标签筛选: {tag}")
    
    recipes = load_recipes()
    
    if not recipes:
        return "抱歉，菜谱数据加载失败"
    
    # 标签映射（支持多种说法）
    tag_map = {
        # 菜系
        '川菜': '川菜',
        '四川菜': '川菜',
        '粤菜': '粤菜',
        '广东菜': '粤菜',
        
        # 类型
        '汤': '汤菜',
        '汤菜': '汤菜',
        '凉菜': '凉菜',
        '素菜': '素菜',
        '面食': '面食',
        '主食': '主食',
        
        # 特点
        '家常菜': '家常菜',
        '快手菜': '快手菜',
        '下饭菜': '下饭菜',
        '硬菜': '硬菜',
        '清淡': '清淡',
        '重口味': '重口味',
        '酸甜': '酸甜',
        '营养': '营养'
    }
    
    target_tag = tag_map.get(tag, tag)
    
    # 筛选菜谱
    matched_dishes = []
    for dish_name, recipe in recipes.items():
        tags = recipe.get('标签', [])
        if target_tag in tags:
            matched_dishes.append(dish_name)
    
    if not matched_dishes:
        return f"抱歉，没有找到'{tag}'类的菜谱"
    
    # 返回结果
    if len(matched_dishes) == 1:
        # 只有一道，直接推荐
        dish_name = matched_dishes[0]
        recipe = recipes[dish_name]
        time = recipe.get('时间', '未知')
        difficulty = recipe.get('难度', '未知')
        return f"推荐你做{dish_name}，难度{difficulty}，大约需要{time}"
    
    elif len(matched_dishes) <= 5:
        # 5道以内，全部列出
        dishes_text = '、'.join(matched_dishes)
        return f"{tag}有：{dishes_text}，一共{len(matched_dishes)}道"
    
    else:
        # 超过5道，随机推荐一道，并说明总数
        recommended = random.choice(matched_dishes)
        recipe = recipes[recommended]
        time = recipe.get('时间', '未知')
        difficulty = recipe.get('难度', '未知')
        
        response = f"推荐你做{recommended}，难度{difficulty}，大约需要{time}"
        response += f"。{tag}一共有{len(matched_dishes)}道菜可以选择"
        
        print(f"✅ 找到{len(matched_dishes)}道{tag}")
        return response


def filter_recipes_by_time(max_time):
    """
    按时间筛选菜谱（语音助手调用）
    
    Args:
        max_time: 最大时间（分钟）
        
    Returns:
        str: 回复文本
    """
    print(f"🔍 按时间筛选: {max_time}分钟以内")
    
    recipes = load_recipes()
    
    if not recipes:
        return "抱歉，菜谱数据加载失败"
    
    # 解析时间参数
    try:
        if isinstance(max_time, str):
            # 提取数字
            import re
            numbers = re.findall(r'\d+', max_time)
            if numbers:
                max_time = int(numbers[0])
            else:
                return "请说具体的时间，比如'10分钟'或'半小时'"
        else:
            max_time = int(max_time)
    except:
        return "请说具体的时间，比如'10分钟'或'半小时'"
    
    # 筛选菜谱
    matched_dishes = []
    for dish_name, recipe in recipes.items():
        time_str = recipe.get('时间', '')
        # 提取时间数字
        import re
        numbers = re.findall(r'\d+', time_str)
        if numbers:
            recipe_time = int(numbers[0])
            if recipe_time <= max_time:
                matched_dishes.append((dish_name, recipe_time))
    
    if not matched_dishes:
        return f"抱歉，没有找到{max_time}分钟以内能做好的菜"
    
    # 按时间排序
    matched_dishes.sort(key=lambda x: x[1])
    
    # 随机推荐一道
    dish_name, recipe_time = random.choice(matched_dishes)
    recipe = recipes[dish_name]
    difficulty = recipe.get('难度', '未知')
    tags = recipe.get('标签', [])
    tags_text = '、'.join(tags) if tags else ''
    
    response = f"推荐你做{dish_name}，只需要{recipe_time}分钟，难度{difficulty}"
    if tags_text:
        response += f"，这是{tags_text}"
    
    if len(matched_dishes) > 1:
        response += f"。{max_time}分钟内还有{len(matched_dishes)-1}道菜可以选择"
    
    print(f"✅ 找到{len(matched_dishes)}道{max_time}分钟内的菜")
    return response
