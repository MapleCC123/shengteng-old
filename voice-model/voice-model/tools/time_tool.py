"""
时间工具
提供系统时间查询和日期计算功能（离线）
"""

from datetime import datetime, timedelta
import calendar


# 中国节日（2025年）- 包含法定节假日、传统节日和24节气
HOLIDAYS_2025 = {
    # 法定节假日
    "元旦": "2025-01-01",
    "春节": "2025-01-29",
    "除夕": "2025-01-28",
    "清明节": "2025-04-04",
    "劳动节": "2025-05-01",
    "端午节": "2025-05-31",
    "中秋节": "2025-10-06",
    "国庆节": "2025-10-01",
    
    # 传统节日
    "元宵节": "2025-02-12",  # 正月十五
    "龙抬头": "2025-03-03",  # 二月初二
    "上巳节": "2025-04-02",  # 三月初三
    "寒食节": "2025-04-03",  # 清明前一天
    "七夕节": "2025-08-29",  # 七月初七
    "中元节": "2025-08-28",  # 七月十五
    "重阳节": "2025-10-29",  # 九月初九
    "寒衣节": "2025-11-22",  # 十月初一
    "下元节": "2025-12-15",  # 十月十五
    "腊八节": "2026-01-07",  # 腊月初八
    "小年": "2026-01-21",    # 腊月二十三/二十四
    
    # 24节气
    "小寒": "2025-01-05",
    "大寒": "2025-01-20",
    "立春": "2025-02-03",
    "雨水": "2025-02-18",
    "惊蛰": "2025-03-05",
    "春分": "2025-03-20",
    "清明": "2025-04-04",
    "谷雨": "2025-04-19",
    "立夏": "2025-05-05",
    "小满": "2025-05-20",
    "芒种": "2025-06-05",
    "夏至": "2025-06-21",
    "小暑": "2025-07-07",
    "大暑": "2025-07-22",
    "立秋": "2025-08-07",
    "处暑": "2025-08-23",
    "白露": "2025-09-07",
    "秋分": "2025-09-23",
    "寒露": "2025-10-08",
    "霜降": "2025-10-23",
    "立冬": "2025-11-07",
    "小雪": "2025-11-22",
    "大雪": "2025-12-07",
    "冬至": "2025-12-21",
    
    # 西方节日
    "情人节": "2025-02-14",
    "妇女节": "2025-03-08",
    "愚人节": "2025-04-01",
    "儿童节": "2025-06-01",
    "建党节": "2025-07-01",
    "建军节": "2025-08-01",
    "教师节": "2025-09-10",
    "万圣节": "2025-10-31",
    "平安夜": "2025-12-24",
    "圣诞节": "2025-12-25",
}

# 2026年节日
HOLIDAYS_2026 = {
    # 法定节假日
    "元旦": "2026-01-01",
    "春节": "2026-02-17",
    "除夕": "2026-02-16",
    "清明节": "2026-04-05",
    "劳动节": "2026-05-01",
    "端午节": "2026-06-19",
    "中秋节": "2026-09-25",
    "国庆节": "2026-10-01",
    
    # 传统节日
    "元宵节": "2026-03-03",  # 正月十五
    "龙抬头": "2026-03-21",  # 二月初二
    "上巳节": "2026-04-20",  # 三月初三
    "寒食节": "2026-04-04",  # 清明前一天
    "七夕节": "2026-08-16",  # 七月初七
    "中元节": "2026-08-15",  # 七月十五
    "重阳节": "2026-10-16",  # 九月初九
    "寒衣节": "2026-11-08",  # 十月初一
    "下元节": "2026-12-01",  # 十月十五
    "腊八节": "2026-12-26",  # 腊月初八
    "小年": "2027-02-05",    # 腊月二十三/二十四
    
    # 24节气
    "小寒": "2026-01-05",
    "大寒": "2026-01-20",
    "立春": "2026-02-04",
    "雨水": "2026-02-19",
    "惊蛰": "2026-03-05",
    "春分": "2026-03-20",
    "清明": "2026-04-04",
    "谷雨": "2026-04-20",
    "立夏": "2026-05-05",
    "小满": "2026-05-21",
    "芒种": "2026-06-05",
    "夏至": "2026-06-21",
    "小暑": "2026-07-07",
    "大暑": "2026-07-22",
    "立秋": "2026-08-07",
    "处暑": "2026-08-23",
    "白露": "2026-09-07",
    "秋分": "2026-09-22",
    "寒露": "2026-10-08",
    "霜降": "2026-10-23",
    "立冬": "2026-11-07",
    "小雪": "2026-11-22",
    "大雪": "2026-12-07",
    "冬至": "2026-12-21",
    
    # 西方节日
    "情人节": "2026-02-14",
    "妇女节": "2026-03-08",
    "愚人节": "2026-04-01",
    "儿童节": "2026-06-01",
    "建党节": "2026-07-01",
    "建军节": "2026-08-01",
    "教师节": "2026-09-10",
    "万圣节": "2026-10-31",
    "平安夜": "2026-12-24",
    "圣诞节": "2026-12-25",
}


def get_current_time_info():
    """
    获取当前时间的详细信息
    
    Returns:
        dict: 时间信息字典
    """
    now = datetime.now()
    return {
        'datetime': now,
        'year': now.year,
        'month': now.month,
        'day': now.day,
        'hour': now.hour,
        'minute': now.minute,
        'second': now.second,
        'weekday': now.weekday(),  # 0=周一, 6=周日
        'weekday_name': ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][now.weekday()],
        'formatted': now.strftime('%Y年%m月%d日 %H:%M:%S'),
        'date': now.strftime('%Y年%m月%d日'),
        'time': now.strftime('%H:%M:%S'),
    }


def calculate_next_weekday(target_weekday_name):
    """
    计算下一个指定星期几的日期
    
    Args:
        target_weekday_name: 星期名称，如"星期三"、"周三"
        
    Returns:
        dict: 包含日期信息的字典
    """
    # 标准化星期名称
    weekday_map = {
        '星期一': 0, '周一': 0, '星期天': 0,
        '星期二': 1, '周二': 1,
        '星期三': 2, '周三': 2,
        '星期四': 3, '周四': 3,
        '星期五': 4, '周五': 4,
        '星期六': 5, '周六': 5,
        '星期日': 6, '周日': 6, '星期天': 6,
    }
    
    target_weekday = weekday_map.get(target_weekday_name)
    if target_weekday is None:
        return None
    
    now = datetime.now()
    current_weekday = now.weekday()
    
    # 计算天数差
    days_ahead = target_weekday - current_weekday
    if days_ahead <= 0:  # 如果是今天或已过，则计算下周
        days_ahead += 7
    
    target_date = now + timedelta(days=days_ahead)
    
    return {
        'date': target_date,
        'formatted': target_date.strftime('%Y年%m月%d日'),
        'month': target_date.month,
        'day': target_date.day,
        'weekday_name': ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][target_date.weekday()],
        'days_from_now': days_ahead
    }


def get_holidays_info(year=None):
    """
    获取指定年份的节假日信息
    
    Args:
        year: 年份，默认为当前年份
        
    Returns:
        dict: 节假日信息
    """
    if year is None:
        year = datetime.now().year
    
    # 选择对应年份的节假日数据
    if year == 2025:
        holidays = HOLIDAYS_2025
    elif year == 2026:
        holidays = HOLIDAYS_2026
    else:
        return None
    
    now = datetime.now()
    result = {}
    
    for name, date_str in holidays.items():
        holiday_date = datetime.strptime(date_str, '%Y-%m-%d')
        days_diff = (holiday_date - now).days
        
        result[name] = {
            'date': holiday_date,
            'formatted': holiday_date.strftime('%Y年%m月%d日'),
            'weekday': ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][holiday_date.weekday()],
            'days_from_now': days_diff,
            'is_past': days_diff < 0,
            'is_today': days_diff == 0,
        }
    
    return result


def find_next_holiday():
    """
    查找最近的下一个节假日
    
    Returns:
        tuple: (节日名称, 节日信息字典)
    """
    year = datetime.now().year
    holidays = get_holidays_info(year)
    
    if not holidays:
        return None, None
    
    # 找到最近的未来节日
    upcoming = [(name, info) for name, info in holidays.items() if info['days_from_now'] >= 0]
    
    if not upcoming:
        # 如果今年没有了，查找明年的
        holidays = get_holidays_info(year + 1)
        if holidays:
            upcoming = [(name, info) for name, info in holidays.items() if info['days_from_now'] >= 0]
    
    if not upcoming:
        return None, None
    
    # 按天数排序，返回最近的
    upcoming.sort(key=lambda x: x[1]['days_from_now'])
    return upcoming[0]


def query_beijing_time(params=None):
    """
    查询当前系统时间（语音助手调用）
    
    Args:
        params: 参数（兼容工具调用，实际不使用）
    
    Returns:
        str: 回复文本
    """
    print("⏰ 正在查询时间...")
    
    info = get_current_time_info()
    response = f"现在是{info['formatted']}，{info['weekday_name']}"
    print(f"✅ {response}")
    return response


def query_date_info(query_text):
    """
    智能日期查询（语音助手调用）
    支持：下周三是几号、今年什么时候过节等
    
    Args:
        query_text: 查询文本
        
    Returns:
        str: 回复文本
    """
    print(f"📅 正在查询日期信息: {query_text}")
    
    query_text = query_text.strip()
    
    # 1. 查询下周某天
    weekday_keywords = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日',
                       '周一', '周二', '周三', '周四', '周五', '周六', '周日']
    
    for keyword in weekday_keywords:
        if keyword in query_text and ('下周' in query_text or '下个' in query_text):
            result = calculate_next_weekday(keyword)
            if result:
                response = f"下{keyword}是{result['formatted']}，还有{result['days_from_now']}天"
                print(f"✅ {response}")
                return response
    
    # 2. 查询节假日和节气
    if '节' in query_text or '假' in query_text or '过年' in query_text or '元宵' in query_text or '七夕' in query_text or '重阳' in query_text or '气' in query_text or '春分' in query_text or '夏至' in query_text or '秋分' in query_text or '冬至' in query_text:
        now = datetime.now()
        
        # 查询具体节日（支持模糊匹配）
        holidays = get_holidays_info(now.year)
        if holidays:
            # 精确匹配
            for name, info in holidays.items():
                if name in query_text or (name == '春节' and '过年' in query_text):
                    if info['is_past']:
                        response = f"{name}已经过了，是{info['formatted']}，{info['weekday']}"
                    elif info['is_today']:
                        response = f"今天就是{name}！{info['formatted']}"
                    else:
                        response = f"{name}是{info['formatted']}，{info['weekday']}，还有{info['days_from_now']}天"
                    print(f"✅ {response}")
                    return response
            
            # 模糊匹配（去掉"节"字再匹配）
            query_clean = query_text.replace('节', '').replace('是', '').replace('几号', '').replace('什么时候', '').replace('气', '').strip()
            for name, info in holidays.items():
                name_clean = name.replace('节', '')
                if query_clean in name_clean or name_clean in query_clean:
                    if info['is_past']:
                        response = f"{name}已经过了，是{info['formatted']}，{info['weekday']}"
                    elif info['is_today']:
                        response = f"今天就是{name}！{info['formatted']}"
                    else:
                        response = f"{name}是{info['formatted']}，{info['weekday']}，还有{info['days_from_now']}天"
                    print(f"✅ {response}")
                    return response
        
        # 查询最近的节日/节气
        if '最近' in query_text or '下一个' in query_text or ('什么时候' in query_text and '节' not in query_text):
            name, info = find_next_holiday()
            if name and info:
                response = f"最近的节日是{name}，{info['formatted']}，{info['weekday']}，还有{info['days_from_now']}天"
                print(f"✅ {response}")
                return response
    
    # 3. 查询今天日期
    if '今天' in query_text or '今日' in query_text:
        info = get_current_time_info()
        response = f"今天是{info['date']}，{info['weekday_name']}"
        print(f"✅ {response}")
        return response
    
    # 4. 查询明天
    if '明天' in query_text:
        tomorrow = datetime.now() + timedelta(days=1)
        weekday = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][tomorrow.weekday()]
        response = f"明天是{tomorrow.strftime('%Y年%m月%d日')}，{weekday}"
        print(f"✅ {response}")
        return response
    
    # 5. 查询后天
    if '后天' in query_text:
        day_after = datetime.now() + timedelta(days=2)
        weekday = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日'][day_after.weekday()]
        response = f"后天是{day_after.strftime('%Y年%m月%d日')}，{weekday}"
        print(f"✅ {response}")
        return response
    
    # 默认返回当前时间
    info = get_current_time_info()
    response = f"现在是{info['formatted']}，{info['weekday_name']}"
    print(f"✅ {response}")
    return response


# ============ 测试代码 ============

if __name__ == "__main__":
    print("=" * 50)
    print("测试1: 查询当前时间")
    print("=" * 50)
    print(query_beijing_time())
    
    print("\n" + "=" * 50)
    print("测试2: 查询下周三")
    print("=" * 50)
    print(query_date_info("下周三是几号"))
    
    print("\n" + "=" * 50)
    print("测试3: 查询节假日")
    print("=" * 50)
    print(query_date_info("今年什么时候过节"))
    
    print("\n" + "=" * 50)
    print("测试4: 查询春节")
    print("=" * 50)
    print(query_date_info("春节是几号"))
    
    print("\n" + "=" * 50)
    print("测试5: 查询明天")
    print("=" * 50)
    print(query_date_info("明天是几号"))
