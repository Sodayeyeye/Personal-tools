"""
皮肤/主题配置模块
"""

THEMES = {
    '默认蓝': {
        'name': '默认蓝',
        'bg': '#f0f4f8',
        'fg': '#2c3e50',
        'primary': '#3498db',
        'secondary': '#2980b9',
        'accent': '#e74c3c',
        'card_bg': '#ffffff',
        'card_border': '#95a5a6',  # 加深边框
        'hover': '#dbe2ef',        # 加深悬停
        'completed': '#7f8c8d',    # 加深完成态文字
        'today_bg': '#3498db',
        'today_fg': '#ffffff',
        'weekend': '#c0392b',      # 加深周末红
        'festival': '#8e44ad',     # 加深节日紫
        'term': '#27ae60',
        'btn_bg': '#3498db',
        'btn_fg': '#ffffff',
        'btn_hover': '#2980b9',
        'input_bg': '#ffffff',
        'input_border': '#bdc3c7',
        'scrollbar': '#bdc3c7',
        'header_bg': '#2c3e50',
        'header_fg': '#ffffff'
    },
    '暗夜黑': {
        'name': '暗夜黑',
        'bg': '#121220',           # 更深的背景
        'fg': '#f0f0f0',           # 更亮的文字
        'primary': '#304ffe',      # 提亮主色
        'secondary': '#1a237e',
        'accent': '#ff1744',       # 提亮强调色
        'card_bg': '#1f2940',      # 提亮卡片背景，拉开对比
        'card_border': '#3949ab',  # 提亮边框
        'hover': '#2c3e50',        # 提亮悬停
        'completed': '#a0a0a0',    # 提亮完成态文字
        'today_bg': '#304ffe',
        'today_fg': '#ffffff',
        'weekend': '#ff5252',
        'festival': '#ba68c8',
        'term': '#69f0ae',
        'btn_bg': '#304ffe',
        'btn_fg': '#ffffff',
        'btn_hover': '#3d5afe',
        'input_bg': '#1f2940',
        'input_border': '#3949ab',
        'scrollbar': '#3949ab',
        'header_bg': '#0a0a14',    # 更深的顶部栏
        'header_fg': '#ffffff'
    },
    '清新绿': {
        'name': '清新绿',
        'bg': '#e8f5e9',
        'fg': '#1b5e20',
        'primary': '#43a047',      # 稍微加深主色
        'secondary': '#2e7d32',
        'accent': '#f4511e',
        'card_bg': '#ffffff',
        'card_border': '#81c784',  # 加深边框
        'hover': '#c8e6c9',
        'completed': '#757575',    # 加深完成态
        'today_bg': '#43a047',
        'today_fg': '#ffffff',
        'weekend': '#e64a19',
        'festival': '#8e24aa',
        'term': '#00897b',
        'btn_bg': '#43a047',
        'btn_fg': '#ffffff',
        'btn_hover': '#2e7d32',
        'input_bg': '#ffffff',
        'input_border': '#a5d6a7',
        'scrollbar': '#a5d6a7',
        'header_bg': '#2e7d32',
        'header_fg': '#ffffff'
    },
    '温暖橙': {
        'name': '温暖橙',
        'bg': '#fff3e0',
        'fg': '#bf360c',           # 加深文字颜色
        'primary': '#fb8c00',      # 调整主色
        'secondary': '#ef6c00',
        'accent': '#c62828',
        'card_bg': '#ffffff',
        'card_border': '#ffb74d',  # 加深边框
        'hover': '#ffe0b2',
        'completed': '#8d6e63',    # 加深完成态
        'today_bg': '#fb8c00',
        'today_fg': '#ffffff',
        'weekend': '#c62828',
        'festival': '#6a1b9a',
        'term': '#2e7d32',
        'btn_bg': '#fb8c00',
        'btn_fg': '#ffffff',
        'btn_hover': '#ef6c00',
        'input_bg': '#ffffff',
        'input_border': '#ffcc80',
        'scrollbar': '#ffcc80',
        'header_bg': '#e65100',
        'header_fg': '#ffffff'
    },
    '浪漫粉': {
        'name': '浪漫粉',
        'bg': '#fce4ec',
        'fg': '#880e4f',
        'primary': '#d81b60',      # 调整主色
        'secondary': '#ad1457',
        'accent': '#6a1b9a',
        'card_bg': '#ffffff',
        'card_border': '#f48fb1',  # 加深边框
        'hover': '#f8bbd9',
        'completed': '#880e4f',    # 使用深粉色作为完成态，稍微浅一点
        'today_bg': '#d81b60',
        'today_fg': '#ffffff',
        'weekend': '#6a1b9a',
        'festival': '#4527a0',
        'term': '#00695c',
        'btn_bg': '#d81b60',
        'btn_fg': '#ffffff',
        'btn_hover': '#ad1457',
        'input_bg': '#ffffff',
        'input_border': '#f48fb1',
        'scrollbar': '#f48fb1',
        'header_bg': '#880e4f',
        'header_fg': '#ffffff'
    },
    '典雅紫': {
        'name': '典雅紫',
        'bg': '#f3e5f5',           # 稍微调亮背景
        'fg': '#311b92',           # 加深文字
        'primary': '#5e35b1',      # 调整主色
        'secondary': '#4527a0',
        'accent': '#d84315',
        'card_bg': '#ffffff',
        'card_border': '#9575cd',  # 加深边框
        'hover': '#d1c4e9',
        'completed': '#7e57c2',    # 加深完成态
        'today_bg': '#5e35b1',
        'today_fg': '#ffffff',
        'weekend': '#d84315',
        'festival': '#ad1457',
        'term': '#00695c',
        'btn_bg': '#5e35b1',
        'btn_fg': '#ffffff',
        'btn_hover': '#4527a0',
        'input_bg': '#ffffff',
        'input_border': '#b39ddb',
        'scrollbar': '#b39ddb',
        'header_bg': '#311b92',
        'header_fg': '#ffffff'
    }
}

def get_theme_names():
    """获取所有主题名称"""
    return list(THEMES.keys())

def get_theme(name):
    """获取指定主题"""
    return THEMES.get(name, THEMES['默认蓝'])
