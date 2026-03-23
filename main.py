"""
نظام أرشفة وإدارة المراسلات
الإصدار 1.0
"""
import os
import sys

# إضافة مسار المشروع
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kivy.config import Config
Config.set('graphics', 'width', '400')
Config.set('graphics', 'height', '800')
Config.set('kivy', 'default_font', [
    'Cairo',
    'fonts/Cairo.ttf',
    'fonts/Cairo.ttf',
    'fonts/Cairo.ttf',
    'fonts/Cairo.ttf'
])

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.metrics import dp, sp
from kivy.graphics import Color, Rectangle, RoundedRectangle, Line
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, BooleanProperty, NumericProperty
from kivy.core.text import LabelBase

from utils.database import Database
from utils.theme import COLORS, STATUS_COLORS_OUTGOING, STATUS_COLORS_INCOMING
from utils.theme import OUTGOING_STATUSES, INCOMING_STATUSES
from utils.helpers import format_date_arabic, get_today, get_current_year, get_current_month
from datetime import datetime

# تسجيل الخط العربي
try:
    LabelBase.register(
        name='Cairo',
        fn_regular='fonts/Cairo.ttf',
        fn_bold='fonts/Cairo.ttf',
    )
    DEFAULT_FONT = 'Cairo'
except Exception:
    DEFAULT_FONT = 'Roboto'


def hex_to_kivy(hex_color):
    """تحويل لون hex إلى Kivy RGBA"""
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0
    return (r, g, b, 1)


# قاعدة البيانات العامة
db = Database()


# ==================== مكونات UI مخصصة ====================

class RoundedButton(Button):
    """زر مستدير الحواف"""
    def __init__(self, bg_color=None, text_color=None, radius=10, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color or COLORS['primary']
        self.text_color = text_color or COLORS['white']
        self.radius = radius
        self.font_name = DEFAULT_FONT
        self.color = hex_to_kivy(self.text_color)
        self.background_normal = ''
        self.background_color = (0, 0, 0, 0)
        self.bind(pos=self._update_canvas, size=self._update_canvas)
        Clock.schedule_once(self._update_canvas)

    def _update_canvas(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*hex_to_kivy(self.bg_color))
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(self.radius)]
            )


class CardWidget(BoxLayout):
    """بطاقة مع ظل وحواف مستديرة"""
    def __init__(self, bg_color=None, radius=12, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = bg_color or COLORS['card_bg']
        self.radius = radius
        self.bind(pos=self._update_canvas, size=self._update_canvas)
        Clock.schedule_once(self._update_canvas)

    def _update_canvas(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*hex_to_kivy(self.bg_color))
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(self.radius)]
            )


class HeaderBar(BoxLayout):
    """شريط العنوان العلوي"""
    def __init__(self, title='', bg_color=None, show_back=False, back_callback=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(56)
        self.padding = [dp(8), dp(4), dp(8), dp(4)]
        self.spacing = dp(8)
        self.bg_color = bg_color or COLORS['header_bg']
        self.bind(pos=self._update_canvas, size=self._update_canvas)

        if show_back and back_callback:
            back_btn = Button(
                text='→',
                size_hint_x=None,
                width=dp(40),
                font_size=sp(20),
                background_normal='',
                background_color=(0, 0, 0, 0),
                color=(1, 1, 1, 1),
                on_press=back_callback,
                font_name=DEFAULT_FONT,
            )
            self.add_widget(back_btn)

        title_label = Label(
            text=title,
            font_name=DEFAULT_FONT,
            font_size=sp(18),
            color=(1, 1, 1, 1),
            halign='center',
            valign='middle',
        )
        title_label.bind(size=lambda *a: setattr(title_label, 'text_size', title_label.size))
        self.add_widget(title_label)

        Clock.schedule_once(self._update_canvas)

    def _update_canvas(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*hex_to_kivy(self.bg_color))
            Rectangle(pos=self.pos, size=self.size)


class ArabicLabel(Label):
    """تسمية عربية مع ضبط الاتجاه"""
    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', DEFAULT_FONT)
        kwargs.setdefault('halign', 'right')
        kwargs.setdefault('valign', 'middle')
        super().__init__(**kwargs)
        self.bind(size=lambda *a: setattr(self, 'text_size', self.size))


class ArabicInput(TextInput):
    """حقل إدخال عربي"""
    def __init__(self, **kwargs):
        kwargs.setdefault('font_name', DEFAULT_FONT)
        kwargs.setdefault('halign', 'right')
        kwargs.setdefault('multiline', False)
        kwargs.setdefault('padding', [dp(10), dp(8), dp(10), dp(8)])
        kwargs.setdefault('background_color', (1, 1, 1, 1))
        kwargs.setdefault('foreground_color', hex_to_kivy(COLORS['text_primary']))
        kwargs.setdefault('cursor_color', hex_to_kivy(COLORS['primary']))
        kwargs.setdefault('font_size', sp(14))
        super().__init__(**kwargs)


class StatusBadge(Label):
    """شارة الحالة"""
    def __init__(self, status='', status_type='outgoing', **kwargs):
        super().__init__(**kwargs)
        self.font_name = DEFAULT_FONT
        self.font_size = sp(11)
        self.halign = 'center'
        self.valign = 'middle'
        self.size_hint_y = None
        self.height = dp(24)
        self.size_hint_x = None
        self.width = dp(100)

        if status_type == 'outgoing':
            color = STATUS_COLORS_OUTGOING.get(status, COLORS['text_secondary'])
        else:
            color = STATUS_COLORS_INCOMING.get(status, COLORS['text_secondary'])

        self.text = status
        self.color = hex_to_kivy(color)
        self.bind(pos=self._update_canvas, size=self._update_canvas)
        self._status_color = color
        Clock.schedule_once(self._update_canvas)

    def _update_canvas(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*hex_to_kivy(self._status_color + '33'))
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(8)])


# ==================== شاشة القفل ====================

class LockScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'lock'
        self._build_ui()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        # خلفية
        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['primary']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        layout.add_widget(Widget(size_hint_y=0.15))

        # أيقونة القفل
        lock_label = Label(
            text='🔒',
            font_size=sp(60),
            size_hint_y=None,
            height=dp(80),
        )
        layout.add_widget(lock_label)

        # عنوان
        title = ArabicLabel(
            text='نظام المراسلات',
            font_size=sp(24),
            color=(1, 1, 1, 1),
            size_hint_y=None,
            height=dp(50),
            bold=True,
        )
        layout.add_widget(title)

        subtitle = ArabicLabel(
            text='أدخل رمز الدخول',
            font_size=sp(14),
            color=(0.8, 0.8, 0.8, 1),
            size_hint_y=None,
            height=dp(30),
        )
        layout.add_widget(subtitle)

        layout.add_widget(Widget(size_hint_y=0.05))

        # حقل الرمز
        pin_box = BoxLayout(
            size_hint_x=0.6,
            pos_hint={'center_x': 0.5},
            size_hint_y=None,
            height=dp(50),
        )
        self.pin_input = TextInput(
            hint_text='● ● ● ●',
            password=True,
            font_name=DEFAULT_FONT,
            font_size=sp(20),
            halign='center',
            multiline=False,
            background_color=(1, 1, 1, 0.15),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.7, 0.7, 0.7, 1),
            cursor_color=(1, 1, 1, 1),
            padding=[dp(10), dp(10)],
        )
        pin_box.add_widget(self.pin_input)
        layout.add_widget(pin_box)

        layout.add_widget(Widget(size_hint_y=0.03))

        # خطأ
        self.error_label = ArabicLabel(
            text='',
            font_size=sp(13),
            color=hex_to_kivy(COLORS['error']),
            size_hint_y=None,
            height=dp(25),
        )
        layout.add_widget(self.error_label)

        layout.add_widget(Widget(size_hint_y=0.03))

        # زر الدخول
        btn_box = BoxLayout(
            size_hint_x=0.5,
            pos_hint={'center_x': 0.5},
            size_hint_y=None,
            height=dp(48),
        )
        enter_btn = RoundedButton(
            text='دخول',
            bg_color=COLORS['white'],
            text_color=COLORS['primary'],
            font_size=sp(16),
            bold=True,
            on_press=self.check_pin,
        )
        btn_box.add_widget(enter_btn)
        layout.add_widget(btn_box)

        layout.add_widget(Widget())

        self.add_widget(layout)

    def check_pin(self, *args):
        entered = self.pin_input.text.strip()
        saved_pin = db.get_setting('pin_code', '')
        if not saved_pin or entered == saved_pin:
            self.manager.current = 'home'
        else:
            self.error_label.text = 'رمز الدخول غير صحيح'
            self.pin_input.text = ''


# ==================== الشاشة الرئيسية ====================

class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'home'
        self._build_ui()

    def on_enter(self):
        self._refresh_stats()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        # الهيدر
        header = HeaderBar(title='نظام أرشفة المراسلات')
        layout.add_widget(header)

        # المحتوى
        scroll = ScrollView()
        content = BoxLayout(
            orientation='vertical',
            padding=[dp(16), dp(12), dp(16), dp(12)],
            spacing=dp(12),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter('height'))

        # بطاقات الإحصائيات
        stats_title = ArabicLabel(
            text='الإحصائيات العامة',
            font_size=sp(16),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(35),
        )
        content.add_widget(stats_title)

        # صف الإحصائيات
        stats_row = GridLayout(
            cols=2,
            spacing=dp(10),
            size_hint_y=None,
            height=dp(110),
        )

        self.stat_out_total = self._make_stat_card('الصادر الكلي', '0', COLORS['outgoing_primary'])
        self.stat_in_total = self._make_stat_card('الوارد الكلي', '0', COLORS['incoming_primary'])
        self.stat_out_pending = self._make_stat_card('قيد المتابعة', '0', COLORS['warning'])
        self.stat_in_pending = self._make_stat_card('قيد المعالجة', '0', COLORS['warning'])

        stats_row.add_widget(self.stat_out_total)
        stats_row.add_widget(self.stat_in_total)
        stats_row.add_widget(self.stat_out_pending)
        stats_row.add_widget(self.stat_in_pending)
        content.add_widget(stats_row)

        # الأزرار الرئيسية
        nav_title = ArabicLabel(
            text='القوائم الرئيسية',
            font_size=sp(16),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(35),
        )
        content.add_widget(nav_title)

        # زر الصادر
        out_btn = self._make_nav_button(
            'المراسلات الصادرة',
            'إدارة وأرشفة الرسائل الصادرة',
            COLORS['outgoing_primary'],
            COLORS['outgoing_bg'],
            lambda x: self._go_to('outgoing_list'),
        )
        content.add_widget(out_btn)

        # زر الوارد
        in_btn = self._make_nav_button(
            'المراسلات الواردة',
            'إدارة وأرشفة الرسائل الواردة',
            COLORS['incoming_primary'],
            COLORS['incoming_bg'],
            lambda x: self._go_to('incoming_list'),
        )
        content.add_widget(in_btn)

        # زر التقارير
        rep_btn = self._make_nav_button(
            'التقارير والإحصائيات',
            'تقارير يومية وشهرية وسنوية',
            '#7B1FA2',
            '#F3E5F5',
            lambda x: self._go_to('reports'),
        )
        content.add_widget(rep_btn)

        # زر الإعدادات
        set_btn = self._make_nav_button(
            'الإعدادات',
            'إعدادات النظام والأمان والنسخ الاحتياطي',
            '#455A64',
            '#ECEFF1',
            lambda x: self._go_to('settings'),
        )
        content.add_widget(set_btn)

        content.add_widget(Widget(size_hint_y=None, height=dp(20)))

        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def _make_stat_card(self, title, value, color):
        card = CardWidget(
            orientation='vertical',
            padding=[dp(8), dp(8)],
            spacing=dp(4),
        )
        with card.canvas.before:
            Color(*hex_to_kivy(color))
            card._rect = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(10)])
        card.bind(pos=lambda *a: setattr(card._rect, 'pos', card.pos))
        card.bind(size=lambda *a: setattr(card._rect, 'size', card.size))

        val_lbl = Label(
            text=value,
            font_name=DEFAULT_FONT,
            font_size=sp(28),
            bold=True,
            color=(1, 1, 1, 1),
            halign='center',
        )
        val_lbl.bind(size=lambda *a: setattr(val_lbl, 'text_size', val_lbl.size))
        card.add_widget(val_lbl)

        title_lbl = Label(
            text=title,
            font_name=DEFAULT_FONT,
            font_size=sp(12),
            color=(1, 1, 1, 0.9),
            halign='center',
        )
        title_lbl.bind(size=lambda *a: setattr(title_lbl, 'text_size', title_lbl.size))
        card.add_widget(title_lbl)

        card._value_label = val_lbl
        return card

    def _make_nav_button(self, title, subtitle, color, bg_color, callback):
        card = CardWidget(
            orientation='horizontal',
            padding=[dp(16), dp(12)],
            spacing=dp(12),
            size_hint_y=None,
            height=dp(72),
        )

        # أيقونة ملونة
        icon_box = BoxLayout(
            size_hint_x=None,
            width=dp(48),
        )
        with icon_box.canvas.before:
            Color(*hex_to_kivy(bg_color))
            icon_box._rect = RoundedRectangle(pos=icon_box.pos, size=icon_box.size, radius=[dp(10)])
        icon_box.bind(pos=lambda *a: setattr(icon_box._rect, 'pos', icon_box.pos))
        icon_box.bind(size=lambda *a: setattr(icon_box._rect, 'size', icon_box.size))

        icon_lbl = Label(
            text='●',
            font_size=sp(20),
            color=hex_to_kivy(color),
            halign='center',
            valign='middle',
        )
        icon_lbl.bind(size=lambda *a: setattr(icon_lbl, 'text_size', icon_lbl.size))
        icon_box.add_widget(icon_lbl)
        card.add_widget(icon_box)

        # النصوص
        text_box = BoxLayout(orientation='vertical', spacing=dp(2))
        title_lbl = ArabicLabel(
            text=title,
            font_size=sp(15),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(28),
        )
        sub_lbl = ArabicLabel(
            text=subtitle,
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        text_box.add_widget(title_lbl)
        text_box.add_widget(sub_lbl)
        card.add_widget(text_box)

        # سهم
        arrow = Label(
            text='←',
            font_size=sp(18),
            color=hex_to_kivy(color),
            size_hint_x=None,
            width=dp(30),
        )
        card.add_widget(arrow)

        # جعل البطاقة قابلة للضغط
        btn = Button(
            background_normal='',
            background_color=(0, 0, 0, 0),
            on_press=callback,
        )
        card.add_widget(btn)

        # تغطية البطاقة بالزر
        outer = FloatLayout(size_hint_y=None, height=dp(72))
        outer.add_widget(card)
        btn2 = Button(
            background_normal='',
            background_color=(0, 0, 0, 0),
            on_press=callback,
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
        )
        outer.add_widget(btn2)
        return outer

    def _refresh_stats(self):
        stats = db.get_statistics()
        self.stat_out_total._value_label.text = str(stats.get('outgoing_total', 0))
        self.stat_in_total._value_label.text = str(stats.get('incoming_total', 0))
        self.stat_out_pending._value_label.text = str(stats.get('outgoing_pending', 0))
        self.stat_in_pending._value_label.text = str(stats.get('incoming_pending', 0))

    def _go_to(self, screen_name):
        self.manager.current = screen_name


# ==================== قائمة الصادر ====================

class OutgoingListScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'outgoing_list'
        self.search_text = ''
        self.filter_status = ''
        self._build_ui()

    def on_enter(self):
        self._load_data()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        # الهيدر
        header = HeaderBar(
            title='المراسلات الصادرة',
            bg_color=COLORS['outgoing_primary'],
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'home'),
        )
        layout.add_widget(header)

        # شريط البحث والفلتر
        search_bar = BoxLayout(
            size_hint_y=None,
            height=dp(50),
            padding=[dp(8), dp(6)],
            spacing=dp(8),
        )
        with search_bar.canvas.before:
            Color(*hex_to_kivy(COLORS['outgoing_primary']))
            search_bar._rect = Rectangle(pos=search_bar.pos, size=search_bar.size)
        search_bar.bind(pos=lambda *a: setattr(search_bar._rect, 'pos', search_bar.pos))
        search_bar.bind(size=lambda *a: setattr(search_bar._rect, 'size', search_bar.size))

        self.search_input = TextInput(
            hint_text='بحث...',
            font_name=DEFAULT_FONT,
            halign='right',
            multiline=False,
            size_hint_x=0.65,
            background_color=(1, 1, 1, 0.15),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.8, 0.8, 0.8, 1),
            cursor_color=(1, 1, 1, 1),
            padding=[dp(8), dp(6)],
            font_size=sp(13),
        )
        self.search_input.bind(text=self._on_search)
        search_bar.add_widget(self.search_input)

        self.status_filter = Spinner(
            text='الكل',
            values=['الكل'] + OUTGOING_STATUSES,
            font_name=DEFAULT_FONT,
            font_size=sp(12),
            size_hint_x=0.35,
            background_color=hex_to_kivy(COLORS['outgoing_light']),
            color=(1, 1, 1, 1),
            background_normal='',
        )
        self.status_filter.bind(text=self._on_filter)
        search_bar.add_widget(self.status_filter)
        layout.add_widget(search_bar)

        # قائمة السجلات
        self.scroll = ScrollView()
        self.records_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(8),
            padding=[dp(10), dp(8), dp(10), dp(8)],
            size_hint_y=None,
        )
        self.records_layout.bind(minimum_height=self.records_layout.setter('height'))
        self.scroll.add_widget(self.records_layout)
        layout.add_widget(self.scroll)

        # زر الإضافة
        add_btn = RoundedButton(
            text='+ إضافة صادر جديد',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(15),
            bold=True,
            size_hint_y=None,
            height=dp(52),
            on_press=lambda x: self._open_add(),
        )
        layout.add_widget(add_btn)

        self.add_widget(layout)

    def _on_search(self, instance, value):
        self.search_text = value
        self._load_data()

    def _on_filter(self, instance, value):
        self.filter_status = '' if value == 'الكل' else value
        self._load_data()

    def _load_data(self):
        self.records_layout.clear_widgets()
        records = db.get_outgoing(
            search=self.search_text,
            status=self.filter_status,
        )

        if not records:
            empty = ArabicLabel(
                text='لا توجد سجلات',
                font_size=sp(16),
                color=hex_to_kivy(COLORS['text_secondary']),
                size_hint_y=None,
                height=dp(80),
            )
            self.records_layout.add_widget(empty)
            return

        for rec in records:
            card = self._make_record_card(rec)
            self.records_layout.add_widget(card)

    def _make_record_card(self, rec):
        outer = FloatLayout(size_hint_y=None, height=dp(100))

        card = CardWidget(
            orientation='vertical',
            padding=[dp(12), dp(8)],
            spacing=dp(4),
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
        )

        # الصف الأول: الرقم والتاريخ والحالة
        row1 = BoxLayout(size_hint_y=None, height=dp(28), spacing=dp(8))

        num_lbl = ArabicLabel(
            text=f'رقم: {rec.get("number", "")}',
            font_size=sp(13),
            bold=True,
            color=hex_to_kivy(COLORS['outgoing_primary']),
            size_hint_x=0.35,
        )
        date_lbl = ArabicLabel(
            text=rec.get('date', ''),
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
            size_hint_x=0.35,
        )
        status_color = STATUS_COLORS_OUTGOING.get(rec.get('status', ''), COLORS['text_secondary'])
        status_lbl = Label(
            text=rec.get('status', ''),
            font_name=DEFAULT_FONT,
            font_size=sp(11),
            color=hex_to_kivy(status_color),
            size_hint_x=0.3,
            halign='center',
            bold=True,
        )
        status_lbl.bind(size=lambda *a: setattr(status_lbl, 'text_size', status_lbl.size))

        row1.add_widget(status_lbl)
        row1.add_widget(date_lbl)
        row1.add_widget(num_lbl)
        card.add_widget(row1)

        # الصف الثاني: الموضوع
        subj_lbl = ArabicLabel(
            text=rec.get('subject', ''),
            font_size=sp(14),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(28),
        )
        card.add_widget(subj_lbl)

        # الصف الثالث: الجهة والمعني
        row3 = BoxLayout(size_hint_y=None, height=dp(24), spacing=dp(8))
        entity_lbl = ArabicLabel(
            text=f'الجهة: {rec.get("entity_name", "")}',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        handler_lbl = ArabicLabel(
            text=f'المعني: {rec.get("handler_name", "")}',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        row3.add_widget(handler_lbl)
        row3.add_widget(entity_lbl)
        card.add_widget(row3)

        outer.add_widget(card)

        # زر الضغط
        btn = Button(
            background_normal='',
            background_color=(0, 0, 0, 0),
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
            on_press=lambda x, r=rec: self._open_detail(r),
        )
        outer.add_widget(btn)
        return outer

    def _open_add(self):
        self.manager.get_screen('outgoing_form').set_mode('add')
        self.manager.current = 'outgoing_form'

    def _open_detail(self, rec):
        self.manager.get_screen('outgoing_form').set_mode('edit', rec)
        self.manager.current = 'outgoing_form'


# ==================== نموذج الصادر ====================

class OutgoingFormScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'outgoing_form'
        self.mode = 'add'
        self.record_id = None
        self._build_ui()

    def set_mode(self, mode, record=None):
        self.mode = mode
        self.record_id = record.get('id') if record else None
        self.header.children[-1].text = 'تعديل صادر' if mode == 'edit' else 'إضافة صادر جديد'

        if mode == 'add':
            self.num_input.text = db.get_next_outgoing_number()
            self.date_input.text = get_today()
            self.subject_input.text = ''
            self.entity_spinner.text = 'اختر الجهة'
            self.handler_spinner.text = 'اختر المعني'
            self.notes_input.text = ''
            self.status_spinner.text = 'قيد المتابعة'
            self.attachment_label.text = 'لا يوجد مرفق'
            self._attachment_path = ''
        else:
            self.num_input.text = record.get('number', '')
            self.date_input.text = record.get('date', '')
            self.subject_input.text = record.get('subject', '')
            self.entity_spinner.text = record.get('entity_name', '') or 'اختر الجهة'
            self.handler_spinner.text = record.get('handler_name', '') or 'اختر المعني'
            self.notes_input.text = record.get('notes', '')
            self.status_spinner.text = record.get('status', 'قيد المتابعة')
            att = record.get('attachment_path', '')
            self.attachment_label.text = os.path.basename(att) if att else 'لا يوجد مرفق'
            self._attachment_path = att or ''

        self._refresh_spinners()

    def _refresh_spinners(self):
        entities = db.get_entities()
        self.entity_spinner.values = [e['name'] for e in entities]
        handlers = db.get_handlers()
        self.handler_spinner.values = [h['name'] for h in handlers]

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        self.header = HeaderBar(
            title='إضافة صادر جديد',
            bg_color=COLORS['outgoing_primary'],
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'outgoing_list'),
        )
        layout.add_widget(self.header)

        scroll = ScrollView()
        form = BoxLayout(
            orientation='vertical',
            padding=[dp(16), dp(12)],
            spacing=dp(10),
            size_hint_y=None,
        )
        form.bind(minimum_height=form.setter('height'))

        self._attachment_path = ''

        # رقم الصادر
        form.add_widget(self._field_label('رقم الصادر *'))
        self.num_input = ArabicInput(
            hint_text='مثال: 1/2024',
            size_hint_y=None, height=dp(44),
        )
        form.add_widget(self.num_input)

        # التاريخ
        form.add_widget(self._field_label('التاريخ *'))
        self.date_input = ArabicInput(
            hint_text='YYYY-MM-DD',
            size_hint_y=None, height=dp(44),
        )
        form.add_widget(self.date_input)

        # الموضوع
        form.add_widget(self._field_label('الموضوع *'))
        self.subject_input = ArabicInput(
            hint_text='موضوع المراسلة',
            size_hint_y=None, height=dp(44),
        )
        form.add_widget(self.subject_input)

        # الجهة
        ent_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        form.add_widget(self._field_label('الجهة'))
        self.entity_spinner = Spinner(
            text='اختر الجهة',
            values=[],
            font_name=DEFAULT_FONT,
            font_size=sp(13),
            background_normal='',
            background_color=hex_to_kivy(COLORS['outgoing_bg']),
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(44),
        )
        add_entity_btn = RoundedButton(
            text='+',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(18),
            size_hint_x=None,
            width=dp(44),
            size_hint_y=None,
            height=dp(44),
            on_press=self._add_entity_popup,
        )
        ent_row.add_widget(self.entity_spinner)
        ent_row.add_widget(add_entity_btn)
        form.add_widget(ent_row)

        # المعني
        han_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        form.add_widget(self._field_label('المعني بالتعامل'))
        self.handler_spinner = Spinner(
            text='اختر المعني',
            values=[],
            font_name=DEFAULT_FONT,
            font_size=sp(13),
            background_normal='',
            background_color=hex_to_kivy(COLORS['outgoing_bg']),
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(44),
        )
        add_handler_btn = RoundedButton(
            text='+',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(18),
            size_hint_x=None,
            width=dp(44),
            size_hint_y=None,
            height=dp(44),
            on_press=self._add_handler_popup,
        )
        han_row.add_widget(self.handler_spinner)
        han_row.add_widget(add_handler_btn)
        form.add_widget(han_row)

        # الحالة
        form.add_widget(self._field_label('حالة الإنجاز'))
        self.status_spinner = Spinner(
            text='قيد المتابعة',
            values=OUTGOING_STATUSES,
            font_name=DEFAULT_FONT,
            font_size=sp(13),
            background_normal='',
            background_color=hex_to_kivy(COLORS['outgoing_bg']),
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(44),
        )
        form.add_widget(self.status_spinner)

        # الملاحظات
        form.add_widget(self._field_label('الملاحظات / التوجيه'))
        self.notes_input = TextInput(
            hint_text='أدخل الملاحظات هنا...',
            font_name=DEFAULT_FONT,
            halign='right',
            multiline=True,
            size_hint_y=None,
            height=dp(80),
            padding=[dp(10), dp(8)],
            font_size=sp(13),
        )
        form.add_widget(self.notes_input)

        # المرفق
        form.add_widget(self._field_label('المرفق'))
        att_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.attachment_label = ArabicLabel(
            text='لا يوجد مرفق',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        att_btn = RoundedButton(
            text='اختر ملف',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(13),
            size_hint_x=None,
            width=dp(90),
            size_hint_y=None,
            height=dp(44),
            on_press=self._pick_file,
        )
        att_row.add_widget(self.attachment_label)
        att_row.add_widget(att_btn)
        form.add_widget(att_row)

        form.add_widget(Widget(size_hint_y=None, height=dp(10)))

        # أزرار الحفظ والحذف
        btn_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        save_btn = RoundedButton(
            text='حفظ',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(15),
            bold=True,
            on_press=self._save,
        )
        btn_row.add_widget(save_btn)

        self.delete_btn = RoundedButton(
            text='حذف',
            bg_color=COLORS['error'],
            font_size=sp(15),
            bold=True,
            on_press=self._delete,
        )
        btn_row.add_widget(self.delete_btn)
        form.add_widget(btn_row)

        form.add_widget(Widget(size_hint_y=None, height=dp(20)))

        scroll.add_widget(form)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def _field_label(self, text):
        return ArabicLabel(
            text=text,
            font_size=sp(13),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(24),
        )

    def _pick_file(self, *args):
        try:
            from plyer import filechooser
            filechooser.open_file(
                on_selection=self._on_file_selected,
                filters=[['PDF Files', '*.pdf'], ['Images', '*.jpg', '*.jpeg', '*.png']],
            )
        except Exception:
            self._show_message('تنبيه', 'اختيار الملفات يتطلب تشغيل التطبيق على جهاز Android')

    def _on_file_selected(self, selection):
        if selection:
            self._attachment_path = selection[0]
            self.attachment_label.text = os.path.basename(selection[0])

    def _add_entity_popup(self, *args):
        self._show_add_popup('إضافة جهة جديدة', 'اسم الجهة', self._save_entity)

    def _add_handler_popup(self, *args):
        self._show_add_popup('إضافة معني جديد', 'اسم المعني', self._save_handler)

    def _show_add_popup(self, title, hint, callback):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        inp = ArabicInput(hint_text=hint, size_hint_y=None, height=dp(44))
        content.add_widget(inp)
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.85, None),
            height=dp(200),
            title_font=DEFAULT_FONT,
        )
        save_btn = RoundedButton(
            text='حفظ',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(14),
            on_press=lambda x: callback(inp.text, popup),
        )
        cancel_btn = RoundedButton(
            text='إلغاء',
            bg_color=COLORS['text_secondary'],
            font_size=sp(14),
            on_press=lambda x: popup.dismiss(),
        )
        btn_row.add_widget(save_btn)
        btn_row.add_widget(cancel_btn)
        content.add_widget(btn_row)
        popup.open()

    def _save_entity(self, name, popup):
        if name.strip():
            db.add_entity(name.strip())
            self._refresh_spinners()
            self.entity_spinner.text = name.strip()
        popup.dismiss()

    def _save_handler(self, name, popup):
        if name.strip():
            db.add_handler(name.strip())
            self._refresh_spinners()
            self.handler_spinner.text = name.strip()
        popup.dismiss()

    def _save(self, *args):
        if not self.num_input.text.strip():
            self._show_message('خطأ', 'يرجى إدخال رقم الصادر')
            return
        if not self.subject_input.text.strip():
            self._show_message('خطأ', 'يرجى إدخال موضوع المراسلة')
            return

        data = {
            'number': self.num_input.text.strip(),
            'date': self.date_input.text.strip() or get_today(),
            'subject': self.subject_input.text.strip(),
            'entity_name': self.entity_spinner.text if self.entity_spinner.text != 'اختر الجهة' else '',
            'handler_name': self.handler_spinner.text if self.handler_spinner.text != 'اختر المعني' else '',
            'notes': self.notes_input.text.strip(),
            'status': self.status_spinner.text,
            'attachment_path': self._attachment_path,
        }

        if self.mode == 'add':
            db.add_outgoing(data)
            self._show_message('نجاح', 'تم حفظ المراسلة الصادرة بنجاح', lambda: setattr(self.manager, 'current', 'outgoing_list'))
        else:
            db.update_outgoing(self.record_id, data)
            self._show_message('نجاح', 'تم تحديث المراسلة بنجاح', lambda: setattr(self.manager, 'current', 'outgoing_list'))

    def _delete(self, *args):
        if self.mode != 'edit':
            return
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        content.add_widget(ArabicLabel(
            text='هل أنت متأكد من حذف هذه المراسلة؟',
            font_size=sp(14),
            color=hex_to_kivy(COLORS['text_primary']),
        ))
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        popup = Popup(
            title='تأكيد الحذف',
            content=content,
            size_hint=(0.85, None),
            height=dp(180),
            title_font=DEFAULT_FONT,
        )
        confirm_btn = RoundedButton(
            text='حذف',
            bg_color=COLORS['error'],
            font_size=sp(14),
            on_press=lambda x: self._confirm_delete(popup),
        )
        cancel_btn = RoundedButton(
            text='إلغاء',
            bg_color=COLORS['text_secondary'],
            font_size=sp(14),
            on_press=lambda x: popup.dismiss(),
        )
        btn_row.add_widget(confirm_btn)
        btn_row.add_widget(cancel_btn)
        content.add_widget(btn_row)
        popup.open()

    def _confirm_delete(self, popup):
        db.delete_outgoing(self.record_id)
        popup.dismiss()
        self.manager.current = 'outgoing_list'

    def _show_message(self, title, msg, callback=None):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        content.add_widget(ArabicLabel(
            text=msg,
            font_size=sp(14),
            color=hex_to_kivy(COLORS['text_primary']),
        ))
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.8, None),
            height=dp(160),
            title_font=DEFAULT_FONT,
        )
        btn = RoundedButton(
            text='موافق',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(14),
            size_hint_y=None,
            height=dp(44),
            on_press=lambda x: (popup.dismiss(), callback() if callback else None),
        )
        content.add_widget(btn)
        popup.open()


# ==================== قائمة الوارد ====================

class IncomingListScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'incoming_list'
        self.search_text = ''
        self.filter_status = ''
        self._build_ui()

    def on_enter(self):
        self._load_data()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        header = HeaderBar(
            title='المراسلات الواردة',
            bg_color=COLORS['incoming_primary'],
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'home'),
        )
        layout.add_widget(header)

        search_bar = BoxLayout(
            size_hint_y=None,
            height=dp(50),
            padding=[dp(8), dp(6)],
            spacing=dp(8),
        )
        with search_bar.canvas.before:
            Color(*hex_to_kivy(COLORS['incoming_primary']))
            search_bar._rect = Rectangle(pos=search_bar.pos, size=search_bar.size)
        search_bar.bind(pos=lambda *a: setattr(search_bar._rect, 'pos', search_bar.pos))
        search_bar.bind(size=lambda *a: setattr(search_bar._rect, 'size', search_bar.size))

        self.search_input = TextInput(
            hint_text='بحث...',
            font_name=DEFAULT_FONT,
            halign='right',
            multiline=False,
            size_hint_x=0.65,
            background_color=(1, 1, 1, 0.15),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.8, 0.8, 0.8, 1),
            cursor_color=(1, 1, 1, 1),
            padding=[dp(8), dp(6)],
            font_size=sp(13),
        )
        self.search_input.bind(text=self._on_search)
        search_bar.add_widget(self.search_input)

        self.status_filter = Spinner(
            text='الكل',
            values=['الكل'] + INCOMING_STATUSES,
            font_name=DEFAULT_FONT,
            font_size=sp(12),
            size_hint_x=0.35,
            background_color=hex_to_kivy(COLORS['incoming_light']),
            color=(1, 1, 1, 1),
            background_normal='',
        )
        self.status_filter.bind(text=self._on_filter)
        search_bar.add_widget(self.status_filter)
        layout.add_widget(search_bar)

        self.scroll = ScrollView()
        self.records_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(8),
            padding=[dp(10), dp(8), dp(10), dp(8)],
            size_hint_y=None,
        )
        self.records_layout.bind(minimum_height=self.records_layout.setter('height'))
        self.scroll.add_widget(self.records_layout)
        layout.add_widget(self.scroll)

        add_btn = RoundedButton(
            text='+ إضافة وارد جديد',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(15),
            bold=True,
            size_hint_y=None,
            height=dp(52),
            on_press=lambda x: self._open_add(),
        )
        layout.add_widget(add_btn)

        self.add_widget(layout)

    def _on_search(self, instance, value):
        self.search_text = value
        self._load_data()

    def _on_filter(self, instance, value):
        self.filter_status = '' if value == 'الكل' else value
        self._load_data()

    def _load_data(self):
        self.records_layout.clear_widgets()
        records = db.get_incoming(
            search=self.search_text,
            status=self.filter_status,
        )

        if not records:
            empty = ArabicLabel(
                text='لا توجد سجلات',
                font_size=sp(16),
                color=hex_to_kivy(COLORS['text_secondary']),
                size_hint_y=None,
                height=dp(80),
            )
            self.records_layout.add_widget(empty)
            return

        for rec in records:
            card = self._make_record_card(rec)
            self.records_layout.add_widget(card)

    def _make_record_card(self, rec):
        outer = FloatLayout(size_hint_y=None, height=dp(100))

        card = CardWidget(
            orientation='vertical',
            padding=[dp(12), dp(8)],
            spacing=dp(4),
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
        )

        row1 = BoxLayout(size_hint_y=None, height=dp(28), spacing=dp(8))
        num_lbl = ArabicLabel(
            text=f'رقم: {rec.get("number", "")}',
            font_size=sp(13),
            bold=True,
            color=hex_to_kivy(COLORS['incoming_primary']),
            size_hint_x=0.35,
        )
        date_lbl = ArabicLabel(
            text=rec.get('receive_date', ''),
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
            size_hint_x=0.35,
        )
        status_color = STATUS_COLORS_INCOMING.get(rec.get('status', ''), COLORS['text_secondary'])
        status_lbl = Label(
            text=rec.get('status', ''),
            font_name=DEFAULT_FONT,
            font_size=sp(11),
            color=hex_to_kivy(status_color),
            size_hint_x=0.3,
            halign='center',
            bold=True,
        )
        status_lbl.bind(size=lambda *a: setattr(status_lbl, 'text_size', status_lbl.size))

        row1.add_widget(status_lbl)
        row1.add_widget(date_lbl)
        row1.add_widget(num_lbl)
        card.add_widget(row1)

        subj_lbl = ArabicLabel(
            text=rec.get('subject', ''),
            font_size=sp(14),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(28),
        )
        card.add_widget(subj_lbl)

        row3 = BoxLayout(size_hint_y=None, height=dp(24), spacing=dp(8))
        entity_lbl = ArabicLabel(
            text=f'الجهة: {rec.get("entity_name", "")}',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        handler_lbl = ArabicLabel(
            text=f'المعني: {rec.get("handler_name", "")}',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        row3.add_widget(handler_lbl)
        row3.add_widget(entity_lbl)
        card.add_widget(row3)

        outer.add_widget(card)

        btn = Button(
            background_normal='',
            background_color=(0, 0, 0, 0),
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
            on_press=lambda x, r=rec: self._open_detail(r),
        )
        outer.add_widget(btn)
        return outer

    def _open_add(self):
        self.manager.get_screen('incoming_form').set_mode('add')
        self.manager.current = 'incoming_form'

    def _open_detail(self, rec):
        self.manager.get_screen('incoming_form').set_mode('edit', rec)
        self.manager.current = 'incoming_form'


# ==================== نموذج الوارد ====================

class IncomingFormScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'incoming_form'
        self.mode = 'add'
        self.record_id = None
        self._attachment_path = ''
        self._build_ui()

    def set_mode(self, mode, record=None):
        self.mode = mode
        self.record_id = record.get('id') if record else None
        self.header.children[-1].text = 'تعديل وارد' if mode == 'edit' else 'إضافة وارد جديد'

        if mode == 'add':
            self.num_input.text = db.get_next_incoming_number()
            self.date_input.text = get_today()
            self.subject_input.text = ''
            self.entity_spinner.text = 'اختر الجهة'
            self.handler_spinner.text = 'اختر المعني'
            self.export_date_input.text = ''
            self.notes_input.text = ''
            self.status_spinner.text = 'قيد المعالجة'
            self.attachment_label.text = 'لا يوجد مرفق'
            self._attachment_path = ''
        else:
            self.num_input.text = record.get('number', '')
            self.date_input.text = record.get('receive_date', '')
            self.subject_input.text = record.get('subject', '')
            self.entity_spinner.text = record.get('entity_name', '') or 'اختر الجهة'
            self.handler_spinner.text = record.get('handler_name', '') or 'اختر المعني'
            self.export_date_input.text = record.get('export_date', '') or ''
            self.notes_input.text = record.get('notes', '') or ''
            self.status_spinner.text = record.get('status', 'قيد المعالجة')
            att = record.get('attachment_path', '')
            self.attachment_label.text = os.path.basename(att) if att else 'لا يوجد مرفق'
            self._attachment_path = att or ''

        self._refresh_spinners()

    def _refresh_spinners(self):
        entities = db.get_entities()
        self.entity_spinner.values = [e['name'] for e in entities]
        handlers = db.get_handlers()
        self.handler_spinner.values = [h['name'] for h in handlers]

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        self.header = HeaderBar(
            title='إضافة وارد جديد',
            bg_color=COLORS['incoming_primary'],
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'incoming_list'),
        )
        layout.add_widget(self.header)

        scroll = ScrollView()
        form = BoxLayout(
            orientation='vertical',
            padding=[dp(16), dp(12)],
            spacing=dp(10),
            size_hint_y=None,
        )
        form.bind(minimum_height=form.setter('height'))

        form.add_widget(self._field_label('رقم الوارد *'))
        self.num_input = ArabicInput(hint_text='مثال: 1/2024', size_hint_y=None, height=dp(44))
        form.add_widget(self.num_input)

        form.add_widget(self._field_label('تاريخ الاستلام *'))
        self.date_input = ArabicInput(hint_text='YYYY-MM-DD', size_hint_y=None, height=dp(44))
        form.add_widget(self.date_input)

        form.add_widget(self._field_label('الموضوع *'))
        self.subject_input = ArabicInput(hint_text='موضوع المراسلة', size_hint_y=None, height=dp(44))
        form.add_widget(self.subject_input)

        ent_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        form.add_widget(self._field_label('الجهة المرسلة'))
        self.entity_spinner = Spinner(
            text='اختر الجهة',
            values=[],
            font_name=DEFAULT_FONT,
            font_size=sp(13),
            background_normal='',
            background_color=hex_to_kivy(COLORS['incoming_bg']),
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(44),
        )
        add_entity_btn = RoundedButton(
            text='+',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(18),
            size_hint_x=None,
            width=dp(44),
            size_hint_y=None,
            height=dp(44),
            on_press=self._add_entity_popup,
        )
        ent_row.add_widget(self.entity_spinner)
        ent_row.add_widget(add_entity_btn)
        form.add_widget(ent_row)

        han_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        form.add_widget(self._field_label('المعني بالتعامل'))
        self.handler_spinner = Spinner(
            text='اختر المعني',
            values=[],
            font_name=DEFAULT_FONT,
            font_size=sp(13),
            background_normal='',
            background_color=hex_to_kivy(COLORS['incoming_bg']),
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(44),
        )
        add_handler_btn = RoundedButton(
            text='+',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(18),
            size_hint_x=None,
            width=dp(44),
            size_hint_y=None,
            height=dp(44),
            on_press=self._add_handler_popup,
        )
        han_row.add_widget(self.handler_spinner)
        han_row.add_widget(add_handler_btn)
        form.add_widget(han_row)

        form.add_widget(self._field_label('تاريخ التصدير'))
        self.export_date_input = ArabicInput(hint_text='YYYY-MM-DD', size_hint_y=None, height=dp(44))
        form.add_widget(self.export_date_input)

        form.add_widget(self._field_label('حالة المعالجة'))
        self.status_spinner = Spinner(
            text='قيد المعالجة',
            values=INCOMING_STATUSES,
            font_name=DEFAULT_FONT,
            font_size=sp(13),
            background_normal='',
            background_color=hex_to_kivy(COLORS['incoming_bg']),
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(44),
        )
        form.add_widget(self.status_spinner)

        form.add_widget(self._field_label('الملاحظات'))
        self.notes_input = TextInput(
            hint_text='أدخل الملاحظات هنا...',
            font_name=DEFAULT_FONT,
            halign='right',
            multiline=True,
            size_hint_y=None,
            height=dp(80),
            padding=[dp(10), dp(8)],
            font_size=sp(13),
        )
        form.add_widget(self.notes_input)

        form.add_widget(self._field_label('المرفق'))
        att_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.attachment_label = ArabicLabel(
            text='لا يوجد مرفق',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        att_btn = RoundedButton(
            text='اختر ملف',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(13),
            size_hint_x=None,
            width=dp(90),
            size_hint_y=None,
            height=dp(44),
            on_press=self._pick_file,
        )
        att_row.add_widget(self.attachment_label)
        att_row.add_widget(att_btn)
        form.add_widget(att_row)

        form.add_widget(Widget(size_hint_y=None, height=dp(10)))

        btn_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        save_btn = RoundedButton(
            text='حفظ',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(15),
            bold=True,
            on_press=self._save,
        )
        btn_row.add_widget(save_btn)

        self.delete_btn = RoundedButton(
            text='حذف',
            bg_color=COLORS['error'],
            font_size=sp(15),
            bold=True,
            on_press=self._delete,
        )
        btn_row.add_widget(self.delete_btn)
        form.add_widget(btn_row)

        form.add_widget(Widget(size_hint_y=None, height=dp(20)))

        scroll.add_widget(form)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def _field_label(self, text):
        return ArabicLabel(
            text=text,
            font_size=sp(13),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(24),
        )

    def _pick_file(self, *args):
        try:
            from plyer import filechooser
            filechooser.open_file(
                on_selection=self._on_file_selected,
                filters=[['PDF Files', '*.pdf'], ['Images', '*.jpg', '*.jpeg', '*.png']],
            )
        except Exception:
            self._show_message('تنبيه', 'اختيار الملفات يتطلب تشغيل التطبيق على جهاز Android')

    def _on_file_selected(self, selection):
        if selection:
            self._attachment_path = selection[0]
            self.attachment_label.text = os.path.basename(selection[0])

    def _add_entity_popup(self, *args):
        self._show_add_popup('إضافة جهة جديدة', 'اسم الجهة', self._save_entity)

    def _add_handler_popup(self, *args):
        self._show_add_popup('إضافة معني جديد', 'اسم المعني', self._save_handler)

    def _show_add_popup(self, title, hint, callback):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        inp = ArabicInput(hint_text=hint, size_hint_y=None, height=dp(44))
        content.add_widget(inp)
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.85, None),
            height=dp(200),
            title_font=DEFAULT_FONT,
        )
        save_btn = RoundedButton(
            text='حفظ',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(14),
            on_press=lambda x: callback(inp.text, popup),
        )
        cancel_btn = RoundedButton(
            text='إلغاء',
            bg_color=COLORS['text_secondary'],
            font_size=sp(14),
            on_press=lambda x: popup.dismiss(),
        )
        btn_row.add_widget(save_btn)
        btn_row.add_widget(cancel_btn)
        content.add_widget(btn_row)
        popup.open()

    def _save_entity(self, name, popup):
        if name.strip():
            db.add_entity(name.strip())
            self._refresh_spinners()
            self.entity_spinner.text = name.strip()
        popup.dismiss()

    def _save_handler(self, name, popup):
        if name.strip():
            db.add_handler(name.strip())
            self._refresh_spinners()
            self.handler_spinner.text = name.strip()
        popup.dismiss()

    def _save(self, *args):
        if not self.num_input.text.strip():
            self._show_message('خطأ', 'يرجى إدخال رقم الوارد')
            return
        if not self.subject_input.text.strip():
            self._show_message('خطأ', 'يرجى إدخال موضوع المراسلة')
            return

        data = {
            'number': self.num_input.text.strip(),
            'receive_date': self.date_input.text.strip() or get_today(),
            'subject': self.subject_input.text.strip(),
            'entity_name': self.entity_spinner.text if self.entity_spinner.text != 'اختر الجهة' else '',
            'handler_name': self.handler_spinner.text if self.handler_spinner.text != 'اختر المعني' else '',
            'export_date': self.export_date_input.text.strip(),
            'notes': self.notes_input.text.strip(),
            'status': self.status_spinner.text,
            'attachment_path': self._attachment_path,
        }

        if self.mode == 'add':
            db.add_incoming(data)
            self._show_message('نجاح', 'تم حفظ المراسلة الواردة بنجاح', lambda: setattr(self.manager, 'current', 'incoming_list'))
        else:
            db.update_incoming(self.record_id, data)
            self._show_message('نجاح', 'تم تحديث المراسلة بنجاح', lambda: setattr(self.manager, 'current', 'incoming_list'))

    def _delete(self, *args):
        if self.mode != 'edit':
            return
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        content.add_widget(ArabicLabel(
            text='هل أنت متأكد من حذف هذه المراسلة؟',
            font_size=sp(14),
            color=hex_to_kivy(COLORS['text_primary']),
        ))
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        popup = Popup(
            title='تأكيد الحذف',
            content=content,
            size_hint=(0.85, None),
            height=dp(180),
            title_font=DEFAULT_FONT,
        )
        confirm_btn = RoundedButton(
            text='حذف',
            bg_color=COLORS['error'],
            font_size=sp(14),
            on_press=lambda x: self._confirm_delete(popup),
        )
        cancel_btn = RoundedButton(
            text='إلغاء',
            bg_color=COLORS['text_secondary'],
            font_size=sp(14),
            on_press=lambda x: popup.dismiss(),
        )
        btn_row.add_widget(confirm_btn)
        btn_row.add_widget(cancel_btn)
        content.add_widget(btn_row)
        popup.open()

    def _confirm_delete(self, popup):
        db.delete_incoming(self.record_id)
        popup.dismiss()
        self.manager.current = 'incoming_list'

    def _show_message(self, title, msg, callback=None):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        content.add_widget(ArabicLabel(
            text=msg,
            font_size=sp(14),
            color=hex_to_kivy(COLORS['text_primary']),
        ))
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.8, None),
            height=dp(160),
            title_font=DEFAULT_FONT,
        )
        btn = RoundedButton(
            text='موافق',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(14),
            size_hint_y=None,
            height=dp(44),
            on_press=lambda x: (popup.dismiss(), callback() if callback else None),
        )
        content.add_widget(btn)
        popup.open()


# ==================== شاشة التقارير ====================

class ReportsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'reports'
        self._build_ui()

    def on_enter(self):
        self._refresh()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        header = HeaderBar(
            title='التقارير والإحصائيات',
            bg_color='#7B1FA2',
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'home'),
        )
        layout.add_widget(header)

        scroll = ScrollView()
        content = BoxLayout(
            orientation='vertical',
            padding=[dp(16), dp(12)],
            spacing=dp(12),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter('height'))

        # إحصائيات سريعة
        quick_title = ArabicLabel(
            text='الإحصائيات الكلية',
            font_size=sp(16),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(35),
        )
        content.add_widget(quick_title)

        self.stats_grid = GridLayout(
            cols=2,
            spacing=dp(10),
            size_hint_y=None,
            height=dp(220),
        )
        content.add_widget(self.stats_grid)

        # تقرير شهري
        month_title = ArabicLabel(
            text='التقرير الشهري',
            font_size=sp(16),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(35),
        )
        content.add_widget(month_title)

        month_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        self.month_spinner = Spinner(
            text=str(get_current_month()),
            values=[str(i) for i in range(1, 13)],
            font_name=DEFAULT_FONT,
            font_size=sp(14),
            background_normal='',
            background_color=hex_to_kivy('#7B1FA2'),
            color=(1, 1, 1, 1),
        )
        self.year_spinner = Spinner(
            text=str(get_current_year()),
            values=[str(y) for y in range(2020, get_current_year() + 2)],
            font_name=DEFAULT_FONT,
            font_size=sp(14),
            background_normal='',
            background_color=hex_to_kivy('#7B1FA2'),
            color=(1, 1, 1, 1),
        )
        export_month_btn = RoundedButton(
            text='تصدير PDF',
            bg_color='#7B1FA2',
            font_size=sp(13),
            on_press=self._export_monthly,
        )
        month_row.add_widget(self.year_spinner)
        month_row.add_widget(self.month_spinner)
        month_row.add_widget(export_month_btn)
        content.add_widget(month_row)

        # تقرير سنوي
        year_title = ArabicLabel(
            text='التقرير السنوي',
            font_size=sp(16),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(35),
        )
        content.add_widget(year_title)

        year_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        self.year_spinner2 = Spinner(
            text=str(get_current_year()),
            values=[str(y) for y in range(2020, get_current_year() + 2)],
            font_name=DEFAULT_FONT,
            font_size=sp(14),
            background_normal='',
            background_color=hex_to_kivy('#7B1FA2'),
            color=(1, 1, 1, 1),
        )
        export_year_btn = RoundedButton(
            text='تصدير PDF',
            bg_color='#7B1FA2',
            font_size=sp(13),
            on_press=self._export_yearly,
        )
        year_row.add_widget(self.year_spinner2)
        year_row.add_widget(export_year_btn)
        content.add_widget(year_row)

        # المراسلات المتأخرة
        overdue_title = ArabicLabel(
            text='المراسلات المتأخرة (قيد المتابعة)',
            font_size=sp(16),
            bold=True,
            color=hex_to_kivy(COLORS['error']),
            size_hint_y=None,
            height=dp(35),
        )
        content.add_widget(overdue_title)

        self.overdue_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(6),
            size_hint_y=None,
        )
        self.overdue_layout.bind(minimum_height=self.overdue_layout.setter('height'))
        content.add_widget(self.overdue_layout)

        content.add_widget(Widget(size_hint_y=None, height=dp(20)))

        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def _refresh(self):
        stats = db.get_statistics()
        self.stats_grid.clear_widgets()

        stat_items = [
            ('إجمالي الصادر', stats.get('outgoing_total', 0), COLORS['outgoing_primary']),
            ('إجمالي الوارد', stats.get('incoming_total', 0), COLORS['incoming_primary']),
            ('صادر منجز', stats.get('outgoing_done', 0), COLORS['success']),
            ('وارد منجز', stats.get('incoming_done', 0), COLORS['success']),
            ('صادر هذا الشهر', stats.get('outgoing_this_month', 0), COLORS['outgoing_light']),
            ('وارد هذا الشهر', stats.get('incoming_this_month', 0), COLORS['incoming_light']),
        ]

        for title, value, color in stat_items:
            card = self._make_stat_card(title, str(value), color)
            self.stats_grid.add_widget(card)

        self.stats_grid.height = dp(len(stat_items) // 2 * 55 + 10)

        # المتأخرة
        self.overdue_layout.clear_widgets()
        days = int(db.get_setting('notification_days', '3'))
        overdue = db.get_overdue_pending(days)

        total_overdue = len(overdue.get('outgoing', [])) + len(overdue.get('incoming', []))
        if total_overdue == 0:
            self.overdue_layout.add_widget(ArabicLabel(
                text='لا توجد مراسلات متأخرة',
                font_size=sp(14),
                color=hex_to_kivy(COLORS['success']),
                size_hint_y=None,
                height=dp(40),
            ))
        else:
            for rec in overdue.get('outgoing', []):
                lbl = ArabicLabel(
                    text=f'[صادر] {rec["number"]} - {rec["subject"][:30]}',
                    font_size=sp(13),
                    color=hex_to_kivy(COLORS['error']),
                    size_hint_y=None,
                    height=dp(32),
                )
                self.overdue_layout.add_widget(lbl)
            for rec in overdue.get('incoming', []):
                lbl = ArabicLabel(
                    text=f'[وارد] {rec["number"]} - {rec["subject"][:30]}',
                    font_size=sp(13),
                    color=hex_to_kivy(COLORS['warning']),
                    size_hint_y=None,
                    height=dp(32),
                )
                self.overdue_layout.add_widget(lbl)

    def _make_stat_card(self, title, value, color):
        card = BoxLayout(
            orientation='vertical',
            padding=[dp(8), dp(6)],
            spacing=dp(2),
            size_hint_y=None,
            height=dp(55),
        )
        with card.canvas.before:
            Color(*hex_to_kivy(color))
            card._rect = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(8)])
        card.bind(pos=lambda *a: setattr(card._rect, 'pos', card.pos))
        card.bind(size=lambda *a: setattr(card._rect, 'size', card.size))

        val_lbl = Label(
            text=value,
            font_name=DEFAULT_FONT,
            font_size=sp(22),
            bold=True,
            color=(1, 1, 1, 1),
            halign='center',
        )
        val_lbl.bind(size=lambda *a: setattr(val_lbl, 'text_size', val_lbl.size))
        card.add_widget(val_lbl)

        title_lbl = Label(
            text=title,
            font_name=DEFAULT_FONT,
            font_size=sp(11),
            color=(1, 1, 1, 0.9),
            halign='center',
        )
        title_lbl.bind(size=lambda *a: setattr(title_lbl, 'text_size', title_lbl.size))
        card.add_widget(title_lbl)

        return card

    def _export_monthly(self, *args):
        try:
            year = int(self.year_spinner.text)
            month = int(self.month_spinner.text)
            data = db.get_monthly_report(year, month)
            institution = db.get_setting('institution_name', 'المؤسسة')
            logo = db.get_setting('institution_logo', '')

            output_path = os.path.join(
                os.path.expanduser("~"),
                f'monthly_report_{year}_{month:02d}.pdf'
            )
            from utils.report_generator import generate_report_pdf
            result = generate_report_pdf(
                data,
                f'التقرير الشهري - {month}/{year}',
                institution,
                logo if os.path.exists(logo) else None,
                output_path,
            )
            if result:
                self._show_message('نجاح', f'تم تصدير التقرير:\n{result}')
            else:
                self._show_message('خطأ', 'فشل في توليد التقرير')
        except Exception as e:
            self._show_message('خطأ', f'حدث خطأ: {str(e)}')

    def _export_yearly(self, *args):
        try:
            year = int(self.year_spinner2.text)
            data = db.get_yearly_report(year)
            institution = db.get_setting('institution_name', 'المؤسسة')
            logo = db.get_setting('institution_logo', '')

            output_path = os.path.join(
                os.path.expanduser("~"),
                f'yearly_report_{year}.pdf'
            )
            from utils.report_generator import generate_report_pdf
            result = generate_report_pdf(
                data,
                f'التقرير السنوي - {year}',
                institution,
                logo if os.path.exists(logo) else None,
                output_path,
            )
            if result:
                self._show_message('نجاح', f'تم تصدير التقرير:\n{result}')
            else:
                self._show_message('خطأ', 'فشل في توليد التقرير')
        except Exception as e:
            self._show_message('خطأ', f'حدث خطأ: {str(e)}')

    def _show_message(self, title, msg):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        content.add_widget(ArabicLabel(
            text=msg,
            font_size=sp(13),
            color=hex_to_kivy(COLORS['text_primary']),
        ))
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.85, None),
            height=dp(180),
            title_font=DEFAULT_FONT,
        )
        btn = RoundedButton(
            text='موافق',
            bg_color='#7B1FA2',
            font_size=sp(14),
            size_hint_y=None,
            height=dp(44),
            on_press=lambda x: popup.dismiss(),
        )
        content.add_widget(btn)
        popup.open()


# ==================== شاشة الإعدادات ====================

class SettingsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'settings'
        self._build_ui()

    def on_enter(self):
        self._load_settings()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        header = HeaderBar(
            title='الإعدادات',
            bg_color='#455A64',
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'home'),
        )
        layout.add_widget(header)

        scroll = ScrollView()
        content = BoxLayout(
            orientation='vertical',
            padding=[dp(16), dp(12)],
            spacing=dp(14),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter('height'))

        # ==================== معلومات المؤسسة ====================
        content.add_widget(self._section_title('معلومات المؤسسة'))

        content.add_widget(self._field_label('اسم المؤسسة'))
        self.inst_name_input = ArabicInput(
            hint_text='أدخل اسم المؤسسة',
            size_hint_y=None, height=dp(44),
        )
        content.add_widget(self.inst_name_input)

        content.add_widget(self._field_label('شعار المؤسسة'))
        logo_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.logo_label = ArabicLabel(
            text='لم يتم اختيار شعار',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
        )
        logo_btn = RoundedButton(
            text='اختر صورة',
            bg_color='#455A64',
            font_size=sp(13),
            size_hint_x=None,
            width=dp(100),
            size_hint_y=None,
            height=dp(44),
            on_press=self._pick_logo,
        )
        logo_row.add_widget(self.logo_label)
        logo_row.add_widget(logo_btn)
        content.add_widget(logo_row)

        save_inst_btn = RoundedButton(
            text='حفظ معلومات المؤسسة',
            bg_color='#455A64',
            font_size=sp(14),
            size_hint_y=None,
            height=dp(46),
            on_press=self._save_institution,
        )
        content.add_widget(save_inst_btn)

        # ==================== الأمان ====================
        content.add_widget(self._section_title('الأمان'))

        content.add_widget(self._field_label('رمز PIN (4 أرقام)'))
        pin_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.pin_input = TextInput(
            hint_text='أدخل رمز PIN',
            password=True,
            font_name=DEFAULT_FONT,
            halign='center',
            multiline=False,
            font_size=sp(16),
            padding=[dp(10), dp(8)],
            size_hint_x=0.6,
        )
        save_pin_btn = RoundedButton(
            text='حفظ PIN',
            bg_color='#455A64',
            font_size=sp(13),
            size_hint_x=0.4,
            size_hint_y=None,
            height=dp(44),
            on_press=self._save_pin,
        )
        pin_row.add_widget(self.pin_input)
        pin_row.add_widget(save_pin_btn)
        content.add_widget(pin_row)

        lock_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))
        lock_lbl = ArabicLabel(
            text='تفعيل قفل التطبيق:',
            font_size=sp(14),
            color=hex_to_kivy(COLORS['text_primary']),
        )
        self.lock_btn = RoundedButton(
            text='غير مفعل',
            bg_color=COLORS['error'],
            font_size=sp(13),
            size_hint_x=None,
            width=dp(100),
            size_hint_y=None,
            height=dp(40),
            on_press=self._toggle_lock,
        )
        lock_row.add_widget(self.lock_btn)
        lock_row.add_widget(lock_lbl)
        content.add_widget(lock_row)

        # ==================== الإشعارات ====================
        content.add_widget(self._section_title('الإشعارات'))

        content.add_widget(self._field_label('عدد أيام التنبيه للمراسلات المتأخرة'))
        notif_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        self.notif_days_input = ArabicInput(
            hint_text='3',
            size_hint_x=0.4,
            size_hint_y=None,
            height=dp(44),
        )
        save_notif_btn = RoundedButton(
            text='حفظ',
            bg_color='#455A64',
            font_size=sp(13),
            size_hint_x=0.3,
            size_hint_y=None,
            height=dp(44),
            on_press=self._save_notification_days,
        )
        notif_row.add_widget(self.notif_days_input)
        notif_row.add_widget(save_notif_btn)
        content.add_widget(notif_row)

        # ==================== النسخ الاحتياطي ====================
        content.add_widget(self._section_title('النسخ الاحتياطي'))

        backup_btn = RoundedButton(
            text='نسخ احتياطي (تصدير قاعدة البيانات)',
            bg_color='#1565C0',
            font_size=sp(14),
            size_hint_y=None,
            height=dp(46),
            on_press=self._backup_db,
        )
        content.add_widget(backup_btn)

        # ==================== إدارة الجهات والمعنيين ====================
        content.add_widget(self._section_title('إدارة الجهات والمعنيين'))

        manage_entities_btn = RoundedButton(
            text='إدارة الجهات',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(14),
            size_hint_y=None,
            height=dp(46),
            on_press=lambda x: setattr(self.manager, 'current', 'manage_entities'),
        )
        content.add_widget(manage_entities_btn)

        manage_handlers_btn = RoundedButton(
            text='إدارة المعنيين',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(14),
            size_hint_y=None,
            height=dp(46),
            on_press=lambda x: setattr(self.manager, 'current', 'manage_handlers'),
        )
        content.add_widget(manage_handlers_btn)

        content.add_widget(Widget(size_hint_y=None, height=dp(30)))

        # معلومات التطبيق
        version_lbl = ArabicLabel(
            text='نظام أرشفة المراسلات - الإصدار 1.0\nجميع الحقوق محفوظة',
            font_size=sp(12),
            color=hex_to_kivy(COLORS['text_secondary']),
            size_hint_y=None,
            height=dp(50),
            halign='center',
        )
        content.add_widget(version_lbl)

        content.add_widget(Widget(size_hint_y=None, height=dp(20)))

        scroll.add_widget(content)
        layout.add_widget(scroll)
        self.add_widget(layout)

    def _section_title(self, text):
        lbl = ArabicLabel(
            text=text,
            font_size=sp(15),
            bold=True,
            color=hex_to_kivy(COLORS['primary']),
            size_hint_y=None,
            height=dp(35),
        )
        return lbl

    def _field_label(self, text):
        return ArabicLabel(
            text=text,
            font_size=sp(13),
            bold=True,
            color=hex_to_kivy(COLORS['text_primary']),
            size_hint_y=None,
            height=dp(24),
        )

    def _load_settings(self):
        self.inst_name_input.text = db.get_setting('institution_name', '')
        logo = db.get_setting('institution_logo', '')
        self.logo_label.text = os.path.basename(logo) if logo else 'لم يتم اختيار شعار'
        self._logo_path = logo

        pin = db.get_setting('pin_code', '')
        self.pin_input.text = pin

        lock_enabled = db.get_setting('lock_enabled', '0') == '1'
        self.lock_btn.text = 'مفعل' if lock_enabled else 'غير مفعل'
        self.lock_btn.bg_color = COLORS['success'] if lock_enabled else COLORS['error']

        self.notif_days_input.text = db.get_setting('notification_days', '3')

    def _pick_logo(self, *args):
        try:
            from plyer import filechooser
            filechooser.open_file(
                on_selection=self._on_logo_selected,
                filters=[['Images', '*.jpg', '*.jpeg', '*.png']],
            )
        except Exception:
            self._show_message('تنبيه', 'اختيار الملفات يتطلب تشغيل التطبيق على جهاز Android')

    def _on_logo_selected(self, selection):
        if selection:
            self._logo_path = selection[0]
            self.logo_label.text = os.path.basename(selection[0])

    def _save_institution(self, *args):
        db.set_setting('institution_name', self.inst_name_input.text.strip())
        if hasattr(self, '_logo_path'):
            db.set_setting('institution_logo', self._logo_path)
        self._show_message('نجاح', 'تم حفظ معلومات المؤسسة')

    def _save_pin(self, *args):
        pin = self.pin_input.text.strip()
        if pin and len(pin) < 4:
            self._show_message('خطأ', 'يجب أن يكون رمز PIN 4 أرقام على الأقل')
            return
        db.set_setting('pin_code', pin)
        self._show_message('نجاح', 'تم حفظ رمز PIN')

    def _toggle_lock(self, *args):
        current = db.get_setting('lock_enabled', '0')
        new_val = '0' if current == '1' else '1'
        db.set_setting('lock_enabled', new_val)
        self.lock_btn.text = 'مفعل' if new_val == '1' else 'غير مفعل'
        self.lock_btn.bg_color = COLORS['success'] if new_val == '1' else COLORS['error']

    def _save_notification_days(self, *args):
        days = self.notif_days_input.text.strip()
        if days.isdigit():
            db.set_setting('notification_days', days)
            self._show_message('نجاح', f'سيتم التنبيه للمراسلات المتأخرة أكثر من {days} أيام')
        else:
            self._show_message('خطأ', 'يرجى إدخال رقم صحيح')

    def _backup_db(self, *args):
        try:
            from utils.helpers import backup_database
            from utils.database import get_db_path
            backup_path = backup_database(
                get_db_path(),
                os.path.join(os.path.expanduser("~"), 'correspondence_backups')
            )
            self._show_message('نجاح', f'تم النسخ الاحتياطي:\n{backup_path}')
        except Exception as e:
            self._show_message('خطأ', f'فشل النسخ الاحتياطي: {str(e)}')

    def _show_message(self, title, msg):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(10))
        content.add_widget(ArabicLabel(
            text=msg,
            font_size=sp(13),
            color=hex_to_kivy(COLORS['text_primary']),
        ))
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.85, None),
            height=dp(180),
            title_font=DEFAULT_FONT,
        )
        btn = RoundedButton(
            text='موافق',
            bg_color='#455A64',
            font_size=sp(14),
            size_hint_y=None,
            height=dp(44),
            on_press=lambda x: popup.dismiss(),
        )
        content.add_widget(btn)
        popup.open()


# ==================== إدارة الجهات ====================

class ManageEntitiesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'manage_entities'
        self._build_ui()

    def on_enter(self):
        self._load_data()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        header = HeaderBar(
            title='إدارة الجهات',
            bg_color=COLORS['outgoing_primary'],
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'settings'),
        )
        layout.add_widget(header)

        # إضافة جهة
        add_row = BoxLayout(
            size_hint_y=None,
            height=dp(56),
            padding=[dp(10), dp(6)],
            spacing=dp(8),
        )
        with add_row.canvas.before:
            Color(*hex_to_kivy(COLORS['outgoing_bg']))
            add_row._rect = Rectangle(pos=add_row.pos, size=add_row.size)
        add_row.bind(pos=lambda *a: setattr(add_row._rect, 'pos', add_row.pos))
        add_row.bind(size=lambda *a: setattr(add_row._rect, 'size', add_row.size))

        self.new_entity_input = ArabicInput(
            hint_text='اسم الجهة الجديدة',
            size_hint_y=None,
            height=dp(44),
        )
        add_btn = RoundedButton(
            text='إضافة',
            bg_color=COLORS['outgoing_primary'],
            font_size=sp(14),
            size_hint_x=None,
            width=dp(80),
            size_hint_y=None,
            height=dp(44),
            on_press=self._add_entity,
        )
        add_row.add_widget(self.new_entity_input)
        add_row.add_widget(add_btn)
        layout.add_widget(add_row)

        self.scroll = ScrollView()
        self.list_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(6),
            padding=[dp(10), dp(8)],
            size_hint_y=None,
        )
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        layout.add_widget(self.scroll)
        self.add_widget(layout)

    def _load_data(self):
        self.list_layout.clear_widgets()
        entities = db.get_entities()
        for ent in entities:
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
            with row.canvas.before:
                Color(1, 1, 1, 1)
                row._rect = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(8)])
            row.bind(pos=lambda *a, r=row: setattr(r._rect, 'pos', r.pos))
            row.bind(size=lambda *a, r=row: setattr(r._rect, 'size', r.size))

            name_lbl = ArabicLabel(
                text=ent['name'],
                font_size=sp(14),
                color=hex_to_kivy(COLORS['text_primary']),
            )
            del_btn = RoundedButton(
                text='حذف',
                bg_color=COLORS['error'],
                font_size=sp(12),
                size_hint_x=None,
                width=dp(60),
                size_hint_y=None,
                height=dp(36),
                on_press=lambda x, eid=ent['id']: self._delete_entity(eid),
            )
            row.add_widget(del_btn)
            row.add_widget(name_lbl)
            self.list_layout.add_widget(row)

    def _add_entity(self, *args):
        name = self.new_entity_input.text.strip()
        if name:
            db.add_entity(name)
            self.new_entity_input.text = ''
            self._load_data()

    def _delete_entity(self, entity_id):
        db.delete_entity(entity_id)
        self._load_data()


# ==================== إدارة المعنيين ====================

class ManageHandlersScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'manage_handlers'
        self._build_ui()

    def on_enter(self):
        self._load_data()

    def _build_ui(self):
        layout = BoxLayout(orientation='vertical')

        with layout.canvas.before:
            Color(*hex_to_kivy(COLORS['background']))
            self._bg = Rectangle(pos=layout.pos, size=layout.size)
        layout.bind(pos=lambda *a: setattr(self._bg, 'pos', layout.pos))
        layout.bind(size=lambda *a: setattr(self._bg, 'size', layout.size))

        header = HeaderBar(
            title='إدارة المعنيين',
            bg_color=COLORS['incoming_primary'],
            show_back=True,
            back_callback=lambda x: setattr(self.manager, 'current', 'settings'),
        )
        layout.add_widget(header)

        add_row = BoxLayout(
            size_hint_y=None,
            height=dp(56),
            padding=[dp(10), dp(6)],
            spacing=dp(8),
        )
        with add_row.canvas.before:
            Color(*hex_to_kivy(COLORS['incoming_bg']))
            add_row._rect = Rectangle(pos=add_row.pos, size=add_row.size)
        add_row.bind(pos=lambda *a: setattr(add_row._rect, 'pos', add_row.pos))
        add_row.bind(size=lambda *a: setattr(add_row._rect, 'size', add_row.size))

        self.new_handler_input = ArabicInput(
            hint_text='اسم المعني الجديد',
            size_hint_y=None,
            height=dp(44),
        )
        add_btn = RoundedButton(
            text='إضافة',
            bg_color=COLORS['incoming_primary'],
            font_size=sp(14),
            size_hint_x=None,
            width=dp(80),
            size_hint_y=None,
            height=dp(44),
            on_press=self._add_handler,
        )
        add_row.add_widget(self.new_handler_input)
        add_row.add_widget(add_btn)
        layout.add_widget(add_row)

        self.scroll = ScrollView()
        self.list_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(6),
            padding=[dp(10), dp(8)],
            size_hint_y=None,
        )
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        layout.add_widget(self.scroll)
        self.add_widget(layout)

    def _load_data(self):
        self.list_layout.clear_widgets()
        handlers = db.get_handlers()
        for h in handlers:
            row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
            with row.canvas.before:
                Color(1, 1, 1, 1)
                row._rect = RoundedRectangle(pos=row.pos, size=row.size, radius=[dp(8)])
            row.bind(pos=lambda *a, r=row: setattr(r._rect, 'pos', r.pos))
            row.bind(size=lambda *a, r=row: setattr(r._rect, 'size', r.size))

            name_lbl = ArabicLabel(
                text=h['name'],
                font_size=sp(14),
                color=hex_to_kivy(COLORS['text_primary']),
            )
            del_btn = RoundedButton(
                text='حذف',
                bg_color=COLORS['error'],
                font_size=sp(12),
                size_hint_x=None,
                width=dp(60),
                size_hint_y=None,
                height=dp(36),
                on_press=lambda x, hid=h['id']: self._delete_handler(hid),
            )
            row.add_widget(del_btn)
            row.add_widget(name_lbl)
            self.list_layout.add_widget(row)

    def _add_handler(self, *args):
        name = self.new_handler_input.text.strip()
        if name:
            db.add_handler(name)
            self.new_handler_input.text = ''
            self._load_data()

    def _delete_handler(self, handler_id):
        db.delete_handler(handler_id)
        self._load_data()


# ==================== التطبيق الرئيسي ====================

class CorrespondenceApp(App):
    def build(self):
        Window.clearcolor = hex_to_kivy(COLORS['background'])

        sm = ScreenManager(transition=SlideTransition())

        sm.add_widget(LockScreen())
        sm.add_widget(HomeScreen())
        sm.add_widget(OutgoingListScreen())
        sm.add_widget(OutgoingFormScreen())
        sm.add_widget(IncomingListScreen())
        sm.add_widget(IncomingFormScreen())
        sm.add_widget(ReportsScreen())
        sm.add_widget(SettingsScreen())
        sm.add_widget(ManageEntitiesScreen())
        sm.add_widget(ManageHandlersScreen())

        # التحقق من القفل
        lock_enabled = db.get_setting('lock_enabled', '0') == '1'
        pin = db.get_setting('pin_code', '')
        if lock_enabled and pin:
            sm.current = 'lock'
        else:
            sm.current = 'home'

        return sm

    def get_application_name(self):
        return 'نظام المراسلات'


if __name__ == '__main__':
    CorrespondenceApp().run()
