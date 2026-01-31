"""
农历、节日、二十四节气计算模块
"""
from datetime import datetime, date, timedelta

# 农历数据表 (1900-2100)
LUNAR_INFO = [
    0x04bd8, 0x04ae0, 0x0a570, 0x054d5, 0x0d260, 0x0d950, 0x16554, 0x056a0, 0x09ad0, 0x055d2,
    0x04ae0, 0x0a5b6, 0x0a4d0, 0x0d250, 0x1d255, 0x0b540, 0x0d6a0, 0x0ada2, 0x095b0, 0x14977,
    0x04970, 0x0a4b0, 0x0b4b5, 0x06a50, 0x06d40, 0x1ab54, 0x02b60, 0x09570, 0x052f2, 0x04970,
    0x06566, 0x0d4a0, 0x0ea50, 0x06e95, 0x05ad0, 0x02b60, 0x186e3, 0x092e0, 0x1c8d7, 0x0c950,
    0x0d4a0, 0x1d8a6, 0x0b550, 0x056a0, 0x1a5b4, 0x025d0, 0x092d0, 0x0d2b2, 0x0a950, 0x0b557,
    0x06ca0, 0x0b550, 0x15355, 0x04da0, 0x0a5d0, 0x14573, 0x052d0, 0x0a9a8, 0x0e950, 0x06aa0,
    0x0aea6, 0x0ab50, 0x04b60, 0x0aae4, 0x0a570, 0x05260, 0x0f263, 0x0d950, 0x05b57, 0x056a0,
    0x096d0, 0x04dd5, 0x04ad0, 0x0a4d0, 0x0d4d4, 0x0d250, 0x0d558, 0x0b540, 0x0b5a0, 0x195a6,
    0x095b0, 0x049b0, 0x0a974, 0x0a4b0, 0x0b27a, 0x06a50, 0x06d40, 0x0af46, 0x0ab60, 0x09570,
    0x04af5, 0x04970, 0x064b0, 0x074a3, 0x0ea50, 0x06b58, 0x055c0, 0x0ab60, 0x096d5, 0x092e0,
    0x0c960, 0x0d954, 0x0d4a0, 0x0da50, 0x07552, 0x056a0, 0x0abb7, 0x025d0, 0x092d0, 0x0cab5,
    0x0a950, 0x0b4a0, 0x0baa4, 0x0ad50, 0x055d9, 0x04ba0, 0x0a5b0, 0x15176, 0x052b0, 0x0a930,
    0x07954, 0x06aa0, 0x0ad50, 0x05b52, 0x04b60, 0x0a6e6, 0x0a4e0, 0x0d260, 0x0ea65, 0x0d530,
    0x05aa0, 0x076a3, 0x096d0, 0x04afb, 0x04ad0, 0x0a4d0, 0x1d0b6, 0x0d250, 0x0d520, 0x0dd45,
    0x0b5a0, 0x056d0, 0x055b2, 0x049b0, 0x0a577, 0x0a4b0, 0x0aa50, 0x1b255, 0x06d20, 0x0ada0,
    0x14b63, 0x09370, 0x049f8, 0x04970, 0x064b0, 0x168a6, 0x0ea50, 0x06b20, 0x1a6c4, 0x0aae0,
    0x0a2e0, 0x0d2e3, 0x0c960, 0x0d557, 0x0d4a0, 0x0da50, 0x05d55, 0x056a0, 0x0a6d0, 0x055d4,
    0x052d0, 0x0a9b8, 0x0a950, 0x0b4a0, 0x0b6a6, 0x0ad50, 0x055a0, 0x0aba4, 0x0a5b0, 0x052b0,
    0x0b273, 0x06930, 0x07337, 0x06aa0, 0x0ad50, 0x14b55, 0x04b60, 0x0a570, 0x054e4, 0x0d160,
    0x0e968, 0x0d520, 0x0daa0, 0x16aa6, 0x056d0, 0x04ae0, 0x0a9d4, 0x0a2d0, 0x0d150, 0x0f252,
    0x0d520
]

# 天干
TIAN_GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
# 地支
DI_ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
# 生肖
SHENG_XIAO = ['鼠', '牛', '虎', '兔', '龙', '蛇', '马', '羊', '猴', '鸡', '狗', '猪']
# 农历月份
LUNAR_MONTH = ['正', '二', '三', '四', '五', '六', '七', '八', '九', '十', '冬', '腊']
# 农历日期
LUNAR_DAY = [
    '初一', '初二', '初三', '初四', '初五', '初六', '初七', '初八', '初九', '初十',
    '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十',
    '廿一', '廿二', '廿三', '廿四', '廿五', '廿六', '廿七', '廿八', '廿九', '三十'
]

# 二十四节气
SOLAR_TERMS = [
    '小寒', '大寒', '立春', '雨水', '惊蛰', '春分',
    '清明', '谷雨', '立夏', '小满', '芒种', '夏至',
    '小暑', '大暑', '立秋', '处暑', '白露', '秋分',
    '寒露', '霜降', '立冬', '小雪', '大雪', '冬至'
]

# 节气数据 (每年每个节气的日期偏移基准)
SOLAR_TERM_BASE = [
    [6, 20], [4, 19], [4, 18], [5, 20], [6, 21], [5, 20],
    [5, 20], [6, 21], [6, 21], [6, 22], [6, 21], [7, 22],
    [7, 23], [7, 23], [7, 23], [8, 23], [8, 23], [8, 23],
    [8, 23], [8, 23], [7, 22], [7, 22], [7, 21], [6, 21]
]

# 公历节日
SOLAR_FESTIVALS = {
    '01-01': '元旦',
    '02-14': '情人节',
    '03-08': '妇女节',
    '03-12': '植树节',
    '04-01': '愚人节',
    '05-01': '劳动节',
    '05-04': '青年节',
    '06-01': '儿童节',
    '07-01': '建党节',
    '08-01': '建军节',
    '09-10': '教师节',
    '10-01': '国庆节',
    '12-24': '平安夜',
    '12-25': '圣诞节'
}

# 农历节日
LUNAR_FESTIVALS = {
    '01-01': '春节',
    '01-15': '元宵节',
    '05-05': '端午节',
    '07-07': '七夕',
    '07-15': '中元节',
    '08-15': '中秋节',
    '09-09': '重阳节',
    '12-08': '腊八节',
    '12-30': '除夕'
}


def get_lunar_year_days(year):
    """获取农历年的总天数"""
    sum_days = 348
    for i in range(0x8000, 0x8, -1):
        if LUNAR_INFO[year - 1900] & i:
            sum_days += 1
    return sum_days + get_leap_month_days(year)


def get_leap_month(year):
    """获取农历年的闰月，0表示无闰月"""
    return LUNAR_INFO[year - 1900] & 0xf


def get_leap_month_days(year):
    """获取农历年闰月的天数"""
    if get_leap_month(year):
        return 30 if LUNAR_INFO[year - 1900] & 0x10000 else 29
    return 0


def get_lunar_month_days(year, month):
    """获取农历某月的天数"""
    return 30 if LUNAR_INFO[year - 1900] & (0x10000 >> month) else 29


def solar_to_lunar(year, month, day):
    """公历转农历"""
    try:
        # 检查年份是否在支持范围内
        if year < 1900 or year > 2100:
            return year, month, day, False
        
        base_date = date(1900, 1, 31)
        target_date = date(year, month, day)
        offset = (target_date - base_date).days
        
        if offset < 0:
            return year, month, day, False
        
        # 计算农历年
        lunar_year = 1900
        temp = 0
        while lunar_year < 2101:
            year_days = get_lunar_year_days(lunar_year)
            if temp + year_days > offset:
                break
            temp += year_days
            lunar_year += 1
        
        offset -= temp
        
        # 计算农历月
        lunar_month = 1
        leap_month = get_leap_month(lunar_year)
        is_leap = False
        
        for i in range(1, 13):
            days = get_lunar_month_days(lunar_year, i)
            if offset < days:
                lunar_month = i
                break
            offset -= days
            
            if i == leap_month and leap_month > 0:
                leap_days = get_leap_month_days(lunar_year)
                if offset < leap_days:
                    lunar_month = i
                    is_leap = True
                    break
                offset -= leap_days
        
        lunar_day = offset + 1
        
        # 确保日期在有效范围内
        if lunar_day < 1:
            lunar_day = 1
        if lunar_day > 30:
            lunar_day = 30
        if lunar_month < 1:
            lunar_month = 1
        if lunar_month > 12:
            lunar_month = 12
            
        return lunar_year, lunar_month, lunar_day, is_leap
    except Exception:
        # 出错时返回默认值
        return year, 1, 1, False


def get_gan_zhi_year(year):
    """获取天干地支年"""
    gan = TIAN_GAN[(year - 4) % 10]
    zhi = DI_ZHI[(year - 4) % 12]
    shengxiao = SHENG_XIAO[(year - 4) % 12]
    return f"{gan}{zhi}年 ({shengxiao}年)"


def get_lunar_date_str(year, month, day):
    """获取农历日期字符串"""
    try:
        lunar_year, lunar_month, lunar_day, is_leap = solar_to_lunar(year, month, day)
        # 确保索引在有效范围内
        month_idx = max(0, min(lunar_month - 1, len(LUNAR_MONTH) - 1))
        day_idx = max(0, min(lunar_day - 1, len(LUNAR_DAY) - 1))
        month_str = ('闰' if is_leap else '') + LUNAR_MONTH[month_idx] + '月'
        day_str = LUNAR_DAY[day_idx]
        return f"{month_str}{day_str}"
    except Exception:
        return "农历"


def get_solar_term(year, month, day):
    """获取节气，如果当天是节气则返回节气名，否则返回None"""
    # 简化的节气计算
    term_index = (month - 1) * 2
    
    # 计算当月两个节气的大致日期
    c1 = SOLAR_TERM_BASE[term_index][0]
    c2 = SOLAR_TERM_BASE[term_index][1]
    
    # 年份偏移调整
    y = year % 100
    offset = (y * 0.2422 + c1) - ((y - 1) // 4)
    term1_day = int(offset)
    
    offset = (y * 0.2422 + c2) - ((y - 1) // 4)
    term2_day = int(offset)
    
    if day == term1_day:
        return SOLAR_TERMS[term_index]
    elif day == term2_day:
        return SOLAR_TERMS[term_index + 1]
    
    return None


def get_festival(year, month, day):
    """获取节日"""
    # 公历节日
    date_key = f"{month:02d}-{day:02d}"
    if date_key in SOLAR_FESTIVALS:
        return SOLAR_FESTIVALS[date_key]
    
    # 农历节日
    lunar_year, lunar_month, lunar_day, is_leap = solar_to_lunar(year, month, day)
    if not is_leap:
        lunar_key = f"{lunar_month:02d}-{lunar_day:02d}"
        if lunar_key in LUNAR_FESTIVALS:
            return LUNAR_FESTIVALS[lunar_key]
        
        # 除夕特殊处理（腊月最后一天）
        if lunar_month == 12:
            next_day = date(year, month, day) + timedelta(days=1)
            next_lunar = solar_to_lunar(next_day.year, next_day.month, next_day.day)
            if next_lunar[1] == 1 and next_lunar[2] == 1:
                return '除夕'
    
    return None


def get_mother_father_day(year, month, day):
    """获取母亲节和父亲节（特殊计算的节日）"""
    # 母亲节：5月第二个周日
    if month == 5:
        first_day = date(year, 5, 1)
        first_sunday = 7 - first_day.weekday() if first_day.weekday() != 6 else 7
        mother_day = first_sunday + 7
        if day == mother_day:
            return '母亲节'
    
    # 父亲节：6月第三个周日
    if month == 6:
        first_day = date(year, 6, 1)
        first_sunday = 7 - first_day.weekday() if first_day.weekday() != 6 else 7
        father_day = first_sunday + 14
        if day == father_day:
            return '父亲节'
    
    # 感恩节：11月第四个周四
    if month == 11:
        first_day = date(year, 11, 1)
        first_thursday = (3 - first_day.weekday() + 7) % 7 + 1
        thanksgiving = first_thursday + 21
        if day == thanksgiving:
            return '感恩节'
    
    return None


def get_day_info(year, month, day):
    """获取某天的完整信息"""
    info = {
        'solar_date': f"{year}年{month}月{day}日",
        'lunar_date': get_lunar_date_str(year, month, day),
        'gan_zhi': get_gan_zhi_year(year),
        'solar_term': get_solar_term(year, month, day),
        'festival': get_festival(year, month, day) or get_mother_father_day(year, month, day),
        'weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date(year, month, day).weekday()]
    }
    return info
