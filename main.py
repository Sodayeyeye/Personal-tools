"""
日程管理软件 - 主程序 (PyQt5版本)
功能：
1. 每天00:00自动更新到新的一天
2. 历史清单记录查看
3. 皮肤切换 + 自定义背景图片
4. 日历功能（日期、节日、二十四节气）
5. 提前记录工作，到当天显示
"""
import sys
import os
import math
import random
import time
from datetime import datetime, date, timedelta
import calendar

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QScrollArea, QCheckBox, QLineEdit,
    QTextEdit, QComboBox, QListWidget, QListWidgetItem, QGridLayout,
    QDialog, QMessageBox, QSplitter, QGroupBox, QSizePolicy, QFileDialog,
    QSlider
)
from PyQt5.QtCore import Qt, QTimer, QDate, QRectF, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor, QPixmap, QPainter, QBrush, QPainterPath, QRadialGradient, QPen

from database import (
    init_database, add_task, get_tasks_by_date, get_all_task_dates,
    update_task_status, delete_task, update_task, get_setting, set_setting,
    get_tasks_count_by_month
)
from lunar_calendar import get_day_info, get_solar_term, get_festival, get_mother_father_day
from themes import get_theme_names, get_theme


class TaskDialog(QDialog):
    """任务编辑对话框"""
    def __init__(self, parent, theme, default_date, task=None):
        super().__init__(parent)
        self.theme = theme
        self.result = None
        self.task = task
        
        self.setWindowTitle("编辑任务" if task else "添加任务")
        self.setFixedSize(450, 350)
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {theme['bg']};
            }}
            QLabel {{
                color: {theme['fg']};
                font-size: 15px;
            }}
            QLineEdit, QTextEdit {{
                background-color: {theme['input_bg']};
                color: {theme['fg']};
                border: 1px solid {theme['input_border']};
                border-radius: 4px;
                padding: 10px;
                font-size: 15px;
            }}
            QPushButton {{
                background-color: {theme['btn_bg']};
                color: {theme['btn_fg']};
                border: none;
                border-radius: 4px;
                padding: 10px 20px;
                font-size: 15px;
            }}
            QPushButton:hover {{
                background-color: {theme['btn_hover']};
            }}
            QPushButton#cancelBtn {{
                background-color: {theme['card_bg']};
                color: {theme['fg']};
                border: 1px solid {theme['card_border']};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # 标题
        layout.addWidget(QLabel("任务标题："))
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("请输入任务标题")
        if task:
            self.title_edit.setText(task['title'])
        layout.addWidget(self.title_edit)
        
        # 描述
        layout.addWidget(QLabel("任务描述（可选）："))
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("请输入任务描述")
        self.desc_edit.setMaximumHeight(100)
        if task and task['description']:
            self.desc_edit.setText(task['description'])
        layout.addWidget(self.desc_edit)
        
        # 日期
        if not task:
            date_layout = QHBoxLayout()
            date_layout.addWidget(QLabel("目标日期："))
            self.date_edit = QLineEdit()
            self.date_edit.setText(default_date.strftime('%Y-%m-%d'))
            self.date_edit.setMaximumWidth(140)
            date_layout.addWidget(self.date_edit)
            date_layout.addWidget(QLabel("(格式: YYYY-MM-DD)"))
            date_layout.addStretch()
            layout.addLayout(date_layout)
        else:
            self.date_edit = None
        
        layout.addStretch()
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.save)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def save(self):
        title = self.title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "提示", "请输入任务标题")
            return
        
        description = self.desc_edit.toPlainText().strip()
        
        if self.date_edit:
            target_date = self.date_edit.text().strip()
            try:
                datetime.strptime(target_date, '%Y-%m-%d')
            except ValueError:
                QMessageBox.warning(self, "提示", "日期格式不正确，请使用 YYYY-MM-DD 格式")
                return
        else:
            target_date = self.task['target_date']
        
        self.result = {
            'title': title,
            'description': description,
            'date': target_date
        }
        self.accept()


class TaskCard(QFrame):
    """任务卡片"""
    def __init__(self, task, theme, parent_app, bg_opacity=0.85):
        super().__init__()
        self.task = task
        self.theme = theme
        self.parent_app = parent_app
        
        # 半透明背景
        bg_color = QColor(theme['card_bg'])
        bg_rgba = f"rgba({bg_color.red()}, {bg_color.green()}, {bg_color.blue()}, {bg_opacity})"
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_rgba};
                border: 1px solid {theme['card_border']};
                border-radius: 8px;
            }}
            QCheckBox {{
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 22px;
                height: 22px;
            }}
            QPushButton {{
                background: transparent;
                border: none;
                padding: 5px 10px;
                font-size: 14px;
            }}
            QPushButton#editBtn {{
                color: {theme['primary']};
            }}
            QPushButton#deleteBtn {{
                color: {theme['accent']};
            }}
            QPushButton:hover {{
                background-color: {theme['hover']};
                border-radius: 4px;
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        
        # 复选框
        self.checkbox = QCheckBox()
        self.checkbox.setChecked(bool(task['completed']))
        self.checkbox.stateChanged.connect(self.toggle_status)
        layout.addWidget(self.checkbox)
        
        # 内容
        content_layout = QVBoxLayout()
        content_layout.setSpacing(6)
        
        title_color = theme['completed'] if task['completed'] else theme['fg']
        title_style = "text-decoration: line-through;" if task['completed'] else ""
        
        self.title_label = QLabel(task['title'])
        self.title_label.setStyleSheet(f"color: {title_color}; font-size: 16px; {title_style} background: transparent; border: none; font-weight: bold;")
        content_layout.addWidget(self.title_label)
        
        if task['description']:
            desc_label = QLabel(task['description'])
            desc_label.setStyleSheet(f"color: {theme['completed']}; font-size: 14px; background: transparent; border: none;")
            desc_label.setWordWrap(True)
            content_layout.addWidget(desc_label)
        
        layout.addLayout(content_layout, 1)
        
        # 按钮
        edit_btn = QPushButton("编辑")
        edit_btn.setObjectName("editBtn")
        edit_btn.clicked.connect(self.edit_task)
        layout.addWidget(edit_btn)
        
        delete_btn = QPushButton("删除")
        delete_btn.setObjectName("deleteBtn")
        delete_btn.clicked.connect(self.delete_task)
        layout.addWidget(delete_btn)
    
    def toggle_status(self, state):
        update_task_status(self.task['id'], state == Qt.Checked)
        self.parent_app.refresh_tasks()
        self.parent_app.refresh_calendar()
    
    def edit_task(self):
        dialog = TaskDialog(self, self.theme, date.today(), self.task)
        if dialog.exec_() == QDialog.Accepted and dialog.result:
            update_task(self.task['id'], dialog.result['title'], dialog.result['description'])
            self.parent_app.refresh_tasks()
    
    def delete_task(self):
        reply = QMessageBox.question(self, "确认", "确定要删除这个任务吗？",
                                    QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            delete_task(self.task['id'])
            self.parent_app.refresh_tasks()
            self.parent_app.refresh_calendar()
            self.parent_app.refresh_history()

    def paintEvent(self, event):
        super().paintEvent(event)
        
        # 绘制半透明 Hello Kitty 蝴蝶结水印
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        rect = self.rect()
        # 大小取决于卡片高度
        size = min(rect.width(), rect.height()) * 0.8
        
        painter.save()
        # 放在右下角
        painter.translate(rect.width() - size/2 - 20, rect.height()/2)
        painter.rotate(-15)
        painter.setOpacity(0.06) # 非常淡的水印
        
        painter.setBrush(QColor('#FF4081'))
        painter.setPen(Qt.NoPen)
        
        # 蝴蝶结左边
        path_bow_l = QPainterPath()
        path_bow_l.addEllipse(QRectF(-size/2, -size/4, size/2, size/2))
        painter.drawPath(path_bow_l)
        
        # 蝴蝶结右边
        path_bow_r = QPainterPath()
        path_bow_r.addEllipse(QRectF(0, -size/4, size/2, size/2))
        painter.drawPath(path_bow_r)
        
        # 蝴蝶结中间
        painter.drawEllipse(QRectF(-size/6, -size/6, size/3, size/3))
        
        painter.restore()


class DayButton(QPushButton):
    """日历日期按钮"""
    def __init__(self, parent_app):
        super().__init__()
        self.parent_app = parent_app
        self.date_obj = None
        self.setFixedSize(56, 56)
        self.clicked.connect(self.on_click)
        
        # 状态属性
        self.is_today = False
        self.is_selected = False
        self.has_task = False
        self.is_weekend = False
        self.festival = ""
        self.term = ""
        self.theme = {}
        
    def on_click(self):
        if self.date_obj:
            self.parent_app.select_date(self.date_obj)
    
    def set_status(self, date_obj, is_today, is_selected, has_task, is_weekend, festival, term, theme):
        self.date_obj = date_obj
        self.is_today = is_today
        self.is_selected = is_selected
        self.has_task = has_task
        self.is_weekend = is_weekend
        self.festival = festival
        self.term = term
        self.theme = theme
        self.update()
        
        # 设置提示
        tooltip = ""
        if festival:
            tooltip = f"🎉 {festival}"
        elif term:
            tooltip = f"🌿 {term}"
        self.setToolTip(tooltip)

    def paintEvent(self, event):
        if not self.date_obj:
            return
            
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 基础颜色
        bg_color = QColor(self.theme.get('card_bg', '#ffffff'))
        bg_color.setAlpha(200) # 稍微透明
        fg_color = QColor(self.theme.get('fg', '#2c3e50'))
        
        if self.is_weekend:
            fg_color = QColor(self.theme.get('weekend', '#e74c3c'))
            
        # 绘制背景
        rect = self.rect()
        painter.setPen(Qt.NoPen)
        
        if self.is_today:
            # 今天：粉色背景 + 蝴蝶结
            painter.setBrush(QColor('#FFB7B2')) # 樱花粉
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 8, 8)
            fg_color = QColor('#ffffff')
            
            # 画一个小蝴蝶结在左上角
            painter.save()
            painter.translate(rect.left() + 12, rect.top() + 12)
            painter.scale(0.4, 0.4)
            painter.setBrush(QColor('#FF4081')) # 深粉色
            path_bow = QPainterPath()
            path_bow.addEllipse(QRectF(-15, -10, 15, 10)) # 左
            path_bow.addEllipse(QRectF(0, -10, 15, 10))   # 右
            path_bow.addEllipse(QRectF(-5, -8, 10, 10))   # 中
            painter.drawPath(path_bow)
            painter.restore()
            
        elif self.is_selected:
            # 选中：深粉色描边 + 猫头轮廓
            painter.setBrush(bg_color)
            painter.setPen(QPen(QColor('#FF4081'), 2))
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 8, 8)
            
            # 画一个淡淡的猫头水印
            painter.save()
            painter.translate(rect.center())
            painter.setOpacity(0.1)
            painter.setBrush(QColor('#000000'))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QRectF(-20, -15, 40, 30)) # 脸
            painter.drawEllipse(QRectF(-18, -22, 10, 15)) # 左耳
            painter.drawEllipse(QRectF(8, -22, 10, 15))   # 右耳
            painter.restore()
            
        else:
            # 普通：默认背景
            painter.setBrush(bg_color)
            painter.drawRoundedRect(rect.adjusted(2, 2, -2, -2), 8, 8)

        # 绘制任务标记（爱心）
        if self.has_task:
            painter.save()
            painter.translate(rect.center().x(), rect.bottom() - 10)
            painter.setBrush(QColor('#FF4081'))
            painter.setPen(Qt.NoPen)
            
            # 绘制心形
            heart = QPainterPath()
            heart.moveTo(0, 2)
            heart.cubicTo(2, -3, 6, -2, 0, 4)
            heart.moveTo(0, 2)
            heart.cubicTo(-2, -3, -6, -2, 0, 4)
            painter.drawPath(heart)
            painter.restore()

        # 绘制文字
        painter.setPen(fg_color)
        font = self.font()
        font.setPointSize(12)
        font.setBold(self.is_today or self.is_selected)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, str(self.date_obj.day))


class BackgroundWidget(QWidget):
    """支持背景图片的窗口部件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bg_pixmap = None
        self.bg_opacity = 0.3
    
    def set_background(self, image_path, opacity=0.3):
        """设置背景图片"""
        if image_path and os.path.exists(image_path):
            self.bg_pixmap = QPixmap(image_path)
            self.bg_opacity = opacity
        else:
            self.bg_pixmap = None
        self.update()
    
    def clear_background(self):
        """清除背景图片"""
        self.bg_pixmap = None
        self.update()
    
    def paintEvent(self, event):
        super().paintEvent(event)
        if self.bg_pixmap:
            painter = QPainter(self)
            painter.setOpacity(self.bg_opacity)
            # 缩放图片以填充窗口
            scaled_pixmap = self.bg_pixmap.scaled(
                self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
            )
            # 居中绘制
            x = (self.width() - scaled_pixmap.width()) // 2
            y = (self.height() - scaled_pixmap.height()) // 2
            painter.drawPixmap(x, y, scaled_pixmap)


class WheelWidget(QWidget):
    spinFinished = pyqtSignal(str)

    def __init__(self, theme, parent=None):
        super().__init__(parent)
        self._theme = theme
        self._items = []
        self._angle = 0.0
        self._spinning = False
        self._rng = random.SystemRandom()

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._on_tick)

        self._anim_start_time = None
        self._anim_duration_ms = 0
        self._anim_start_angle = 0.0
        self._anim_target_angle = 0.0
        self._pending_result = ""

        self.setMinimumSize(400, 400)

    def set_theme(self, theme):
        self._theme = theme
        self.update()

    def set_items(self, items):
        self._items = list(items or [])
        self.update()

    def is_spinning(self):
        return self._spinning

    def spin(self):
        items = [s for s in self._items if str(s).strip()]
        if not items or self._spinning:
            return

        self._items = items

        n = len(items)
        index = self._rng.randrange(n)
        span = 360.0 / n
        jitter = self._rng.uniform(-span * 0.45, span * 0.45) if n > 1 else 0.0
        desired_mod = ((index + 0.5) * span - 90.0 + jitter) % 360.0

        current_mod = self._angle % 360.0
        delta = (desired_mod - current_mod + 360.0) % 360.0
        spins = self._rng.randint(6, 9)

        self._anim_start_angle = self._angle
        self._anim_target_angle = self._angle + spins * 360.0 + delta
        self._anim_duration_ms = self._rng.randint(3200, 4600)
        self._anim_start_time = time.monotonic()
        self._pending_result = items[index]

        self._spinning = True
        self._timer.start(16)

    def _ease_out_cubic(self, p):
        p = max(0.0, min(1.0, p))
        return 1.0 - (1.0 - p) ** 3

    def _on_tick(self):
        if not self._spinning or self._anim_start_time is None:
            return

        elapsed_ms = (time.monotonic() - self._anim_start_time) * 1000.0
        p = elapsed_ms / float(self._anim_duration_ms or 1)
        if p >= 1.0:
            self._angle = self._anim_target_angle
            self._spinning = False
            self._timer.stop()
            self.update()
            if self._pending_result:
                self.spinFinished.emit(self._pending_result)
            return

        eased = self._ease_out_cubic(p)
        self._angle = self._anim_start_angle + (self._anim_target_angle - self._anim_start_angle) * eased
        self.update()

    def _slice_colors(self, count):
        # 少女系配色：马卡龙色系
        base = [
            QColor('#FFB7B2'),  # 樱花粉
            QColor('#FFDAC1'),  # 蜜桃橘
            QColor('#E2F0CB'),  # 薄荷绿
            QColor('#B5EAD7'),  # 抹茶绿
            QColor('#C7CEEA'),  # 薰衣草紫
            QColor('#F8BBD0'),  # 糖果粉
            QColor('#FFCCBC'),  # 杏子黄
            QColor('#DCEDC8'),  # 青柠绿
            QColor('#B2DFDB'),  # 浅海蓝
            QColor('#F0F4C3'),  # 柠檬黄
        ]
        colors = []
        for i in range(count):
            colors.append(base[i % len(base)])
        return colors

    def paintEvent(self, event):
        super().paintEvent(event)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()
        size = min(w, h)
        radius = size * 0.4  # 稍微缩小，留出装饰空间
        cx = w / 2.0
        cy = h / 2.0

        # 外圈蕾丝装饰
        lace_radius = radius + 15
        lace_count = 24
        painter.setBrush(QColor(255, 255, 255, 200))  # 半透明白
        painter.setPen(Qt.NoPen)
        for i in range(lace_count):
            angle = i * (360 / lace_count)
            painter.save()
            painter.translate(cx, cy)
            painter.rotate(angle)
            painter.drawEllipse(QRectF(lace_radius - 10, -8, 16, 16))
            painter.restore()

        # 外圈柔光晕
        outer_radius = radius + 5
        painter.setBrush(QColor(255, 255, 255))
        painter.setPen(QColor('#FFB7B2'))  # 粉色描边
        painter.drawEllipse(QRectF(cx - outer_radius, cy - outer_radius, outer_radius * 2, outer_radius * 2))

        wheel_rect = QRectF(cx - radius, cy - radius, radius * 2, radius * 2)

        items = [s for s in self._items if str(s).strip()]
        if not items:
            painter.setPen(QColor('#888888'))
            painter.setFont(QFont("PingFang SC", 14, QFont.Bold))
            painter.drawText(self.rect(), Qt.AlignCenter, "✨ 输入选项 ✨\n点击开始")
            return

        n = len(items)
        span = 360.0 / n
        colors = self._slice_colors(n)

        painter.save()
        painter.translate(cx, cy)
        painter.rotate(self._angle)
        painter.translate(-cx, -cy)

        for i, text in enumerate(items):
            start_angle = i * span
            
            # 扇形背景
            painter.setBrush(colors[i])
            painter.setPen(QColor(255, 255, 255, 150))  # 白色分割线
            painter.drawPie(wheel_rect, int(start_angle * 16), int(span * 16))

            # 文字
            mid = math.radians(start_angle + span / 2.0)
            tx = cx + math.cos(mid) * radius * 0.65
            ty = cy - math.sin(mid) * radius * 0.65

            painter.save()
            painter.translate(tx, ty)
            painter.rotate(-(start_angle + span / 2.0))
            
            # 文字描边效果
            path = QPainterPath()
            font = QFont("PingFang SC", 12, QFont.Bold)
            path.addText(0, 0, font, str(text)[:10])
            brect = path.boundingRect()
            path.translate(-brect.width()/2, brect.height()/2)
            
            painter.setPen(QColor(255, 255, 255, 200)) # 白边
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(path)
            
            painter.setPen(QColor('#555555')) # 深灰字
            painter.setBrush(QColor('#555555'))
            painter.drawPath(path)
            
            painter.restore()

        painter.restore()

        # 中心装饰：Hello Kitty 风格
        center_r = radius * 0.22  # 稍微大一点，放猫头
        painter.setBrush(QColor(255, 255, 255))
        painter.setPen(QColor('#FFB7B2'))
        painter.drawEllipse(QRectF(cx - center_r, cy - center_r, center_r * 2, center_r * 2))
        
        # 简单的猫头绘制（代替外部图片，保证兼容性）
        painter.save()
        painter.translate(cx, cy)
        scale = center_r / 50.0
        painter.scale(scale, scale)
        
        # 猫耳朵
        painter.setBrush(QColor(255, 255, 255))
        painter.setPen(QColor('#555555')) # 灰色描边更柔和
        
        # 左耳
        path_l = QPainterPath()
        path_l.moveTo(-35, -20)
        path_l.lineTo(-45, -45)
        path_l.lineTo(-15, -35)
        painter.drawPath(path_l)
        
        # 右耳
        path_r = QPainterPath()
        path_r.moveTo(35, -20)
        path_r.lineTo(45, -45)
        path_r.lineTo(15, -35)
        painter.drawPath(path_r)
        
        # 脸
        painter.drawEllipse(QRectF(-40, -30, 80, 60))
        
        # 眼睛
        painter.setBrush(QColor('#333333'))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QRectF(-25, -10, 8, 12))
        painter.drawEllipse(QRectF(17, -10, 8, 12))
        
        # 鼻子
        painter.setBrush(QColor('#FFD700')) # 金色鼻子
        painter.drawEllipse(QRectF(-4, 0, 8, 5))
        
        # 胡须
        painter.setPen(QColor('#333333'))
        # 左胡须
        painter.drawLine(-45, -5, -28, 0)
        painter.drawLine(-48, 5, -30, 5)
        painter.drawLine(-45, 15, -28, 10)
        # 右胡须
        painter.drawLine(45, -5, 28, 0)
        painter.drawLine(48, 5, 30, 5)
        painter.drawLine(45, 15, 28, 10)
        
        # 蝴蝶结（重点！）
        painter.setBrush(QColor('#FF4081')) # 深粉色
        painter.setPen(QColor('#333333'))
        
        # 蝴蝶结左边
        path_bow_l = QPainterPath()
        path_bow_l.addEllipse(QRectF(-45, -35, 20, 15))
        painter.drawPath(path_bow_l)
        
        # 蝴蝶结右边
        path_bow_r = QPainterPath()
        path_bow_r.addEllipse(QRectF(-25, -35, 20, 15))
        painter.drawPath(path_bow_r)
        
        # 蝴蝶结中间
        painter.drawEllipse(QRectF(-35, -32, 12, 12))
        
        painter.restore()

        # 指针：更可爱的箭头
        pointer_color = QColor('#FF4081')
        pointer_path = QPainterPath()
        tip_y = cy - radius + 5
        pointer_path.moveTo(cx, tip_y)
        pointer_path.lineTo(cx - 12, tip_y - 35)
        pointer_path.lineTo(cx + 12, tip_y - 35)
        pointer_path.closeSubpath()
        
        # 指针投影
        painter.save()
        painter.translate(2, 2)
        painter.setBrush(QColor(0, 0, 0, 30))
        painter.setPen(Qt.NoPen)
        painter.drawPath(pointer_path)
        painter.restore()
        
        painter.setBrush(pointer_color)
        painter.setPen(Qt.NoPen)
        painter.drawPath(pointer_path)


class DecisionWheelDialog(QDialog):
    def __init__(self, parent, theme):
        super().__init__(parent)
        self._theme = theme
        self._no_repeat_mode = False
        self._original_items_text = ""
        self._remaining_items = []
        self._resetting = False

        self.setWindowTitle("🎯 轮盘抽取")
        self.setMinimumSize(950, 600)
        self.resize(950, 600)

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {theme['bg']};
            }}
            QLabel {{
                color: {theme['fg']};
                font-size: 15px;
            }}
            QTextEdit {{
                background-color: {theme['input_bg']};
                color: {theme['fg']};
                border: 2px solid #FFB7B2;
                border-radius: 12px;
                padding: 12px;
                font-size: 15px;
                line-height: 1.5;
            }}
            QPushButton {{
                background-color: #FFB7B2;
                color: #ffffff;
                border: none;
                border-radius: 20px;
                padding: 12px 24px;
                font-size: 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #FF8A80;
            }}
            QPushButton#secondaryBtn {{
                background-color: transparent;
                color: {theme['fg']};
                border: 2px solid #FFB7B2;
            }}
            QPushButton#secondaryBtn:hover {{
                background-color: #FFF3E0;
            }}
        """)

        root = QHBoxLayout(self)
        root.setContentsMargins(30, 30, 30, 30)
        root.setSpacing(30)

        left = QVBoxLayout()
        left.setSpacing(20)
        self.wheel = WheelWidget(theme)
        self.wheel.spinFinished.connect(self._on_spin_finished)
        left.addWidget(self.wheel, 1)

        self.result_label = QLabel("结果：—")
        self.result_label.setFont(QFont("PingFang SC", 22, QFont.Bold))
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet(f"color: {theme['primary']};")
        left.addWidget(self.result_label)

        right = QVBoxLayout()
        right.setSpacing(15)

        title = QLabel("候选项（每行一个，或用逗号分隔）")
        title.setFont(QFont("PingFang SC", 14, QFont.Bold))
        right.addWidget(title)

        self.items_edit = QTextEdit()
        self.items_edit.setPlaceholderText("例如：\n奶茶\n咖啡\n可乐\n果汁\n白开水")
        saved = get_setting('wheel_items', '')
        if saved:
            self.items_edit.setPlainText(saved)
        self.items_edit.textChanged.connect(self._sync_items)
        right.addWidget(self.items_edit, 1)

        hint = QLabel("抽取为等概率随机，每个候选项概率一致")
        hint.setStyleSheet(f"color: {theme['completed']}; font-size: 13px;")
        right.addWidget(hint)

        self.no_repeat_checkbox = QCheckBox("不放回抽取（抽中即移除）")
        self.no_repeat_checkbox.stateChanged.connect(self._on_mode_toggle)
        right.addWidget(self.no_repeat_checkbox)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(15)
        self.spin_btn = QPushButton("开始抽取")
        self.spin_btn.clicked.connect(self._on_spin_click)
        self.spin_btn.setMinimumHeight(50)
        btn_row.addWidget(self.spin_btn, 2)

        clear_btn = QPushButton("清空")
        clear_btn.setObjectName("secondaryBtn")
        clear_btn.clicked.connect(self._on_clear)
        clear_btn.setMinimumHeight(50)
        btn_row.addWidget(clear_btn, 1)

        self.reset_btn = QPushButton("重置")
        self.reset_btn.setObjectName("secondaryBtn")
        self.reset_btn.clicked.connect(self._on_reset)
        self.reset_btn.setMinimumHeight(50)
        btn_row.addWidget(self.reset_btn, 1)

        right.addLayout(btn_row)

        root.addLayout(left, 6)  # 轮盘占多一点
        root.addLayout(right, 4)

        self._sync_items()

    def _parse_items(self, text):
        raw = text.replace('，', ',').replace('；', ';').replace(';', '\n').replace(',', '\n')
        items = []
        for line in raw.splitlines():
            s = line.strip()
            if s:
                items.append(s)
        return items

    def _sync_items(self):
        if self._resetting:
            return
        text = self.items_edit.toPlainText()
        set_setting('wheel_items', text)
        items = self._parse_items(text)
        if self._no_repeat_mode:
            if not self._remaining_items:
                self._original_items_text = text
                self._remaining_items = items
            self.wheel.set_items(self._remaining_items)
            self.spin_btn.setEnabled(bool(self._remaining_items) and not self.wheel.is_spinning())
        else:
            self._original_items_text = text
            self._remaining_items = []
            self.wheel.set_items(items)
            self.spin_btn.setEnabled(bool(items) and not self.wheel.is_spinning())
        self.reset_btn.setEnabled(self._no_repeat_mode)

    def _on_mode_toggle(self, state):
        self._no_repeat_mode = state == Qt.Checked
        text = self.items_edit.toPlainText()
        items = self._parse_items(text)
        if self._no_repeat_mode:
            self._original_items_text = text
            self._remaining_items = list(items)
            self.wheel.set_items(self._remaining_items)
            self.spin_btn.setEnabled(bool(self._remaining_items) and not self.wheel.is_spinning())
        else:
            self._remaining_items = []
            self.wheel.set_items(items)
            self.spin_btn.setEnabled(bool(items) and not self.wheel.is_spinning())
        self.reset_btn.setEnabled(self._no_repeat_mode)

    def _on_spin_click(self):
        if self._no_repeat_mode:
            if not self._remaining_items:
                self._original_items_text = self.items_edit.toPlainText()
                self._remaining_items = self._parse_items(self._original_items_text)
            items = list(self._remaining_items)
        else:
            items = self._parse_items(self.items_edit.toPlainText())
        if not items:
            if self._no_repeat_mode:
                QMessageBox.information(self, "提示", "候选项已抽完，请点击重置")
                return
            QMessageBox.information(self, "提示", "请先输入至少一个候选项")
            return
        self.wheel.set_items(items)
        self.spin_btn.setEnabled(False)
        self.result_label.setText("结果：抽取中…")
        self.wheel.spin()

    def _on_clear(self):
        if self.wheel.is_spinning():
            return
        self.items_edit.clear()
        self._remaining_items = []
        self.result_label.setText("结果：—")

    def _on_reset(self):
        if self.wheel.is_spinning():
            return
        if not self._no_repeat_mode:
            return
        text = self._original_items_text or self.items_edit.toPlainText()
        self._resetting = True
        self.items_edit.setPlainText(text)
        self._resetting = False
        self._remaining_items = self._parse_items(text)
        self.wheel.set_items(self._remaining_items)
        self.spin_btn.setEnabled(bool(self._remaining_items) and not self.wheel.is_spinning())
        self.result_label.setText("结果：—")

    def _on_spin_finished(self, result):
        self.result_label.setText(f"结果：{result}")
        if self._no_repeat_mode:
            if result in self._remaining_items:
                self._remaining_items.remove(result)
            self.wheel.set_items(self._remaining_items)
            self.spin_btn.setEnabled(bool(self._remaining_items))
        else:
            self.spin_btn.setEnabled(True)


class NotebookApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("☁️ 云边记事")
        self.setMinimumSize(1200, 800)
        self.resize(1200, 800)
        
        # 初始化数据库
        init_database()
        
        # 当前显示的日期
        self.current_date = date.today()
        self.selected_date = date.today()
        self.calendar_year = date.today().year
        self.calendar_month = date.today().month
        
        # 加载主题
        self.theme_name = get_setting('theme', '默认蓝')
        self.theme = get_theme(self.theme_name)
        
        # 加载背景图片设置
        self.bg_image_path = get_setting('bg_image', '')
        self.bg_opacity = float(get_setting('bg_opacity', '0.3'))
        
        # 创建界面
        self.create_ui()
        
        # 刷新数据
        self.refresh_calendar()
        self.refresh_tasks()
        self.refresh_history()
        self.update_date_info()
        
        # 应用背景
        self.apply_background()
        
        # 启动定时器
        self.start_timers()
    
    def create_ui(self):
        """创建用户界面"""
        # 使用支持背景的容器
        self.central_widget = BackgroundWidget()
        self.setCentralWidget(self.central_widget)
        
        main_layout = QVBoxLayout(self.central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # 顶部标题栏
        self.create_header(main_layout)
        
        # 内容区域
        self.content_widget = QWidget()
        self.content_widget.setObjectName("contentWidget")
        content_layout = QHBoxLayout(self.content_widget)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(20)
        
        # 左侧日历区
        self.create_calendar_panel(content_layout)
        
        # 右侧任务区
        self.create_task_panel(content_layout)
        
        main_layout.addWidget(self.content_widget, 1)
        
        self.apply_theme()
    
    def create_header(self, parent_layout):
        """创建顶部标题栏"""
        self.header_frame = QFrame()
        self.header_frame.setFixedHeight(70)
        header_layout = QHBoxLayout(self.header_frame)
        header_layout.setContentsMargins(25, 0, 25, 0)
        
        # 标题
        self.title_label = QLabel("☁️ 云边记事")
        self.title_label.setFont(QFont("PingFang SC", 24, QFont.Bold))
        header_layout.addWidget(self.title_label)
        
        # 当前日期时间
        self.datetime_label = QLabel()
        self.datetime_label.setFont(QFont("PingFang SC", 16))
        header_layout.addWidget(self.datetime_label)
        
        header_layout.addStretch()

        self.wheel_btn = QPushButton("🐱 幸运轮盘")
        self.wheel_btn.setFont(QFont("PingFang SC", 12))
        self.wheel_btn.clicked.connect(self.open_wheel_dialog)
        self.wheel_btn.setFixedWidth(80)
        self.wheel_btn.setFixedHeight(32)
        header_layout.addWidget(self.wheel_btn)
        
        # 背景图片按钮
        self.bg_btn = QPushButton("🖼 背景")
        self.bg_btn.setFont(QFont("PingFang SC", 12))
        self.bg_btn.clicked.connect(self.select_background)
        self.bg_btn.setFixedWidth(80)
        self.bg_btn.setFixedHeight(32)
        header_layout.addWidget(self.bg_btn)
        
        # 清除背景按钮
        self.clear_bg_btn = QPushButton("✕")
        self.clear_bg_btn.setFont(QFont("PingFang SC", 12))
        self.clear_bg_btn.clicked.connect(self.clear_background)
        self.clear_bg_btn.setFixedWidth(32)
        self.clear_bg_btn.setFixedHeight(32)
        self.clear_bg_btn.setToolTip("清除背景图片")
        header_layout.addWidget(self.clear_bg_btn)
        
        # 透明度滑块
        self.opacity_label = QLabel("透明度:")
        self.opacity_label.setFont(QFont("PingFang SC", 12))
        header_layout.addWidget(self.opacity_label)
        
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(10, 80)
        self.opacity_slider.setValue(int(self.bg_opacity * 100))
        self.opacity_slider.setFixedWidth(100)
        self.opacity_slider.valueChanged.connect(self.change_opacity)
        self.opacity_slider.setToolTip("调整背景图片透明度")
        header_layout.addWidget(self.opacity_slider)
        
        # 分隔
        separator = QLabel("|")
        separator.setStyleSheet("color: rgba(255,255,255,0.3); font-size: 16px;")
        header_layout.addWidget(separator)
        
        # 皮肤选择
        theme_label = QLabel("皮肤：")
        theme_label.setFont(QFont("PingFang SC", 12))
        header_layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(get_theme_names())
        self.theme_combo.setCurrentText(self.theme_name)
        self.theme_combo.currentTextChanged.connect(self.change_theme)
        self.theme_combo.setFixedWidth(110)
        self.theme_combo.setFixedHeight(32)
        header_layout.addWidget(self.theme_combo)
        
        parent_layout.addWidget(self.header_frame)
    
    def create_calendar_panel(self, parent_layout):
        """创建日历面板"""
        self.calendar_widget = QWidget()
        self.calendar_widget.setObjectName("calendarWidget")
        self.calendar_widget.setFixedWidth(460)
        calendar_layout = QVBoxLayout(self.calendar_widget)
        calendar_layout.setSpacing(15)
        calendar_layout.setContentsMargins(15, 15, 15, 15)
        
        # 日历导航
        nav_layout = QHBoxLayout()
        
        self.prev_btn = QPushButton("◀")
        self.prev_btn.setFixedSize(45, 40)
        self.prev_btn.clicked.connect(self.prev_month)
        nav_layout.addWidget(self.prev_btn)
        
        self.month_label = QLabel()
        self.month_label.setFont(QFont("PingFang SC", 18, QFont.Bold))
        self.month_label.setAlignment(Qt.AlignCenter)
        nav_layout.addWidget(self.month_label, 1)
        
        self.today_btn = QPushButton("今天")
        self.today_btn.setFixedSize(60, 40)
        self.today_btn.clicked.connect(self.go_today)
        nav_layout.addWidget(self.today_btn)
        
        self.next_btn = QPushButton("▶")
        self.next_btn.setFixedSize(45, 40)
        self.next_btn.clicked.connect(self.next_month)
        nav_layout.addWidget(self.next_btn)
        
        calendar_layout.addLayout(nav_layout)
        
        # 星期标题
        week_layout = QHBoxLayout()
        week_layout.setSpacing(4)
        self.week_labels = []
        weekdays = ['一', '二', '三', '四', '五', '六', '日']
        for i, day in enumerate(weekdays):
            lbl = QLabel(day)
            lbl.setFixedSize(56, 35)
            lbl.setAlignment(Qt.AlignCenter)
            lbl.setFont(QFont("PingFang SC", 13, QFont.Bold))
            week_layout.addWidget(lbl)
            self.week_labels.append(lbl)
        calendar_layout.addLayout(week_layout)
        
        # 日历网格
        self.calendar_grid = QGridLayout()
        self.calendar_grid.setSpacing(4)
        
        self.day_buttons = []
        for row in range(6):
            row_buttons = []
            for col in range(7):
                btn = DayButton(self)
                self.calendar_grid.addWidget(btn, row, col)
                row_buttons.append(btn)
            self.day_buttons.append(row_buttons)
        
        calendar_layout.addLayout(self.calendar_grid)
        
        # 选中日期信息
        self.date_info_label = QLabel()
        self.date_info_label.setFont(QFont("PingFang SC", 14))
        self.date_info_label.setWordWrap(True)
        self.date_info_label.setMinimumHeight(100)
        calendar_layout.addWidget(self.date_info_label)
        
        # 历史记录
        history_group = QGroupBox("历史记录")
        history_group.setFont(QFont("PingFang SC", 12))
        history_layout = QVBoxLayout(history_group)
        
        self.history_list = QListWidget()
        self.history_list.setFont(QFont("PingFang SC", 12))
        self.history_list.itemClicked.connect(self.on_history_select)
        history_layout.addWidget(self.history_list)
        
        calendar_layout.addWidget(history_group, 1)
        
        parent_layout.addWidget(self.calendar_widget)
    
    def create_task_panel(self, parent_layout):
        """创建任务面板"""
        self.task_widget = QWidget()
        self.task_widget.setObjectName("taskWidget")
        task_layout = QVBoxLayout(self.task_widget)
        task_layout.setSpacing(15)
        task_layout.setContentsMargins(15, 15, 15, 15)
        
        # 标题栏
        title_layout = QHBoxLayout()
        
        self.task_title_label = QLabel("今日任务")
        self.task_title_label.setFont(QFont("PingFang SC", 20, QFont.Bold))
        title_layout.addWidget(self.task_title_label)
        
        self.task_count_label = QLabel()
        self.task_count_label.setFont(QFont("PingFang SC", 14))
        title_layout.addWidget(self.task_count_label)
        
        title_layout.addStretch()
        
        self.add_btn = QPushButton("+ 添加任务")
        self.add_btn.setFont(QFont("PingFang SC", 12))
        self.add_btn.setMinimumHeight(36)
        self.add_btn.clicked.connect(self.add_new_task)
        title_layout.addWidget(self.add_btn)
        
        task_layout.addLayout(title_layout)
        
        # 任务列表滚动区域
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        
        self.task_list_widget = QWidget()
        self.task_list_layout = QVBoxLayout(self.task_list_widget)
        self.task_list_layout.setSpacing(15)
        self.task_list_layout.setContentsMargins(0, 0, 15, 0)
        self.task_list_layout.addStretch()
        
        self.scroll_area.setWidget(self.task_list_widget)
        task_layout.addWidget(self.scroll_area, 1)
        
        parent_layout.addWidget(self.task_widget, 1)
    
    def apply_theme(self):
        """应用主题"""
        theme = self.theme
        
        # 计算半透明颜色
        bg_color = QColor(theme['bg'])
        card_bg_color = QColor(theme['card_bg'])
        
        # 如果有背景图片，使用半透明
        if self.bg_image_path and os.path.exists(self.bg_image_path):
            bg_rgba = f"rgba({bg_color.red()}, {bg_color.green()}, {bg_color.blue()}, 0.85)"
            card_rgba = f"rgba({card_bg_color.red()}, {card_bg_color.green()}, {card_bg_color.blue()}, 0.9)"
        else:
            bg_rgba = theme['bg']
            card_rgba = theme['card_bg']
        
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {theme['bg']};
            }}
            QWidget#contentWidget {{
                background: transparent;
            }}
            QWidget#calendarWidget {{
                background-color: {bg_rgba};
                border-radius: 12px;
            }}
            QWidget#taskWidget {{
                background-color: {bg_rgba};
                border-radius: 12px;
            }}
            QLabel {{
                color: {theme['fg']};
                background: transparent;
            }}
            QPushButton {{
                background-color: {theme['btn_bg']};
                color: {theme['btn_fg']};
                border: none;
                border-radius: 6px;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {theme['btn_hover']};
            }}
            QComboBox {{
                background-color: {theme['input_bg']};
                color: {theme['fg']};
                border: 1px solid {theme['input_border']};
                border-radius: 6px;
                padding: 5px;
                font-size: 14px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background-color: {theme['input_bg']};
                color: {theme['fg']};
                selection-background-color: {theme['primary']};
            }}
            QListWidget {{
                background-color: {card_rgba};
                color: {theme['fg']};
                border: 1px solid {theme['input_border']};
                border-radius: 6px;
            }}
            QListWidget::item:selected {{
                background-color: {theme['primary']};
                color: {theme['btn_fg']};
            }}
            QGroupBox {{
                color: {theme['fg']};
                border: 1px solid {theme['card_border']};
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 12px;
                background-color: transparent;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
            QScrollArea {{
                background: transparent;
                border: none;
            }}
            QScrollArea > QWidget > QWidget {{
                background: transparent;
            }}
            QScrollBar:vertical {{
                background: {theme['bg']};
                width: 10px;
                border-radius: 5px;
            }}
            QScrollBar::handle:vertical {{
                background: {theme['scrollbar']};
                border-radius: 5px;
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QSlider::groove:horizontal {{
                height: 6px;
                background: {theme['card_border']};
                border-radius: 3px;
            }}
            QSlider::handle:horizontal {{
                background: {theme['btn_bg']};
                width: 18px;
                height: 18px;
                margin: -6px 0;
                border-radius: 9px;
            }}
        """)
        
        # 头部样式
        header_bg = QColor(theme['header_bg'])
        header_rgba = f"rgba({header_bg.red()}, {header_bg.green()}, {header_bg.blue()}, 0.95)"
        
        self.header_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {header_rgba};
            }}
            QLabel {{
                color: {theme['header_fg']};
            }}
        """)
        
        # 周末标签颜色
        for i, lbl in enumerate(self.week_labels):
            color = theme['weekend'] if i >= 5 else theme['fg']
            lbl.setStyleSheet(f"color: {color}; background: transparent;")

    def open_wheel_dialog(self):
        dialog = DecisionWheelDialog(self, self.theme)
        dialog.exec_()
    
    def select_background(self):
        """选择背景图片"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择背景图片", "",
            "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif);;所有文件 (*)"
        )
        if file_path:
            self.bg_image_path = file_path
            set_setting('bg_image', file_path)
            self.apply_background()
            self.apply_theme()
            self.refresh_tasks()
    
    def clear_background(self):
        """清除背景图片"""
        self.bg_image_path = ''
        set_setting('bg_image', '')
        self.central_widget.clear_background()
        self.apply_theme()
        self.refresh_tasks()
    
    def change_opacity(self, value):
        """改变背景透明度"""
        self.bg_opacity = value / 100.0
        set_setting('bg_opacity', str(self.bg_opacity))
        self.apply_background()
    
    def apply_background(self):
        """应用背景图片"""
        if self.bg_image_path and os.path.exists(self.bg_image_path):
            self.central_widget.set_background(self.bg_image_path, self.bg_opacity)
        else:
            self.central_widget.clear_background()
    
    def refresh_calendar(self):
        """刷新日历显示"""
        self.month_label.setText(f"{self.calendar_year}年{self.calendar_month}月")
        
        # 获取当月任务统计
        task_counts = get_tasks_count_by_month(self.calendar_year, self.calendar_month)
        
        # 获取当月第一天是周几和总天数
        first_weekday, month_days = calendar.monthrange(self.calendar_year, self.calendar_month)
        
        today = date.today()
        theme = self.theme
        
        # 填充日期
        day = 1
        for row in range(6):
            for col in range(7):
                btn = self.day_buttons[row][col]
                idx = row * 7 + col
                
                if idx >= first_weekday and day <= month_days:
                    current_date = date(self.calendar_year, self.calendar_month, day)
                    btn.setEnabled(True)
                    
                    # 检查是否有任务
                    date_str = current_date.strftime('%Y-%m-%d')
                    has_task = date_str in task_counts
                    
                    # 获取节气或节日
                    term = get_solar_term(self.calendar_year, self.calendar_month, day)
                    festival = get_festival(self.calendar_year, self.calendar_month, day) or \
                              get_mother_father_day(self.calendar_year, self.calendar_month, day)
                    
                    is_today = (current_date == today)
                    is_selected = (current_date == self.selected_date)
                    is_weekend = (col >= 5)
                    
                    btn.set_status(current_date, is_today, is_selected, has_task, is_weekend, festival, term, theme)
                    
                    day += 1
                else:
                    btn.set_status(None, False, False, False, False, "", "", theme)
                    btn.setEnabled(False)
    
    def select_date(self, date_obj):
        """选择日期"""
        self.selected_date = date_obj
        self.refresh_calendar()
        self.refresh_tasks()
        self.update_date_info()
    
    def update_date_info(self):
        """更新选中日期的详细信息"""
        info = get_day_info(self.selected_date.year, self.selected_date.month, self.selected_date.day)
        
        text = f"📅 {info['solar_date']} {info['weekday']}\n"
        text += f"🌙 农历 {info['lunar_date']}\n"
        text += f"🐲 {info['gan_zhi']}"
        
        if info['solar_term']:
            text += f"\n🌿 节气：{info['solar_term']}"
        if info['festival']:
            text += f"\n🎉 节日：{info['festival']}"
        
        self.date_info_label.setText(text)
    
    def prev_month(self):
        """上一月"""
        if self.calendar_month == 1:
            self.calendar_month = 12
            self.calendar_year -= 1
        else:
            self.calendar_month -= 1
        self.refresh_calendar()
    
    def next_month(self):
        """下一月"""
        if self.calendar_month == 12:
            self.calendar_month = 1
            self.calendar_year += 1
        else:
            self.calendar_month += 1
        self.refresh_calendar()
    
    def go_today(self):
        """跳转到今天"""
        today = date.today()
        self.calendar_year = today.year
        self.calendar_month = today.month
        self.selected_date = today
        self.refresh_calendar()
        self.refresh_tasks()
        self.update_date_info()
    
    def refresh_tasks(self):
        """刷新任务列表"""
        # 清空现有任务
        while self.task_list_layout.count() > 1:
            item = self.task_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 更新标题
        if self.selected_date == date.today():
            self.task_title_label.setText("今日任务")
        else:
            self.task_title_label.setText(f"{self.selected_date.strftime('%Y-%m-%d')} 任务")
        
        # 获取任务
        date_str = self.selected_date.strftime('%Y-%m-%d')
        tasks = get_tasks_by_date(date_str)
        
        # 统计
        total = len(tasks)
        completed = sum(1 for t in tasks if t['completed'])
        self.task_count_label.setText(f"({completed}/{total} 已完成)")
        self.task_count_label.setStyleSheet(f"color: {self.theme['completed']}; background: transparent;")
        
        # 计算卡片透明度
        card_opacity = 0.9 if self.bg_image_path else 1.0
        
        if not tasks:
            empty_label = QLabel("暂无任务，点击上方按钮添加")
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet(f"color: {self.theme['completed']}; padding: 50px; background: transparent; font-size: 14px;")
            self.task_list_layout.insertWidget(0, empty_label)
            return
        
        # 显示任务
        for i, task in enumerate(tasks):
            card = TaskCard(dict(task), self.theme, self, card_opacity)
            self.task_list_layout.insertWidget(i, card)
    
    def add_new_task(self):
        """添加新任务"""
        dialog = TaskDialog(self, self.theme, self.selected_date)
        if dialog.exec_() == QDialog.Accepted and dialog.result:
            add_task(dialog.result['title'], dialog.result['description'], dialog.result['date'])
            self.refresh_tasks()
            self.refresh_calendar()
            self.refresh_history()
    
    def refresh_history(self):
        """刷新历史记录"""
        self.history_list.clear()
        
        dates = get_all_task_dates()
        for d in dates[:50]:
            tasks = get_tasks_by_date(d)
            completed = sum(1 for t in tasks if t['completed'])
            total = len(tasks)
            self.history_list.addItem(f"{d}  ({completed}/{total}完成)")
    
    def on_history_select(self, item):
        """历史记录选择"""
        text = item.text()
        date_str = text.split()[0]
        year, month, day = map(int, date_str.split('-'))
        self.selected_date = date(year, month, day)
        self.calendar_year = year
        self.calendar_month = month
        self.refresh_calendar()
        self.refresh_tasks()
        self.update_date_info()
    
    def change_theme(self, theme_name):
        """切换主题"""
        self.theme_name = theme_name
        self.theme = get_theme(theme_name)
        set_setting('theme', theme_name)
        self.apply_theme()
        self.refresh_calendar()
        self.refresh_tasks()
    
    def update_datetime(self):
        """更新日期时间显示"""
        now = datetime.now()
        weekday = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][now.weekday()]
        self.datetime_label.setText(f"{now.strftime('%Y-%m-%d')} {weekday} {now.strftime('%H:%M:%S')}")
        
        # 检查是否跨天
        if self.current_date != date.today():
            self.current_date = date.today()
            if self.selected_date == self.current_date - timedelta(days=1):
                self.selected_date = self.current_date
            self.calendar_year = self.current_date.year
            self.calendar_month = self.current_date.month
            self.refresh_calendar()
            self.refresh_tasks()
            self.refresh_history()
            self.update_date_info()
    
    def start_timers(self):
        """启动定时器"""
        # 每秒更新时间
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_datetime)
        self.timer.start(1000)
        self.update_datetime()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 全局字体调整（防止漏网之鱼）
    font = app.font()
    font.setPointSize(11)
    app.setFont(font)
    
    window = NotebookApp()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
