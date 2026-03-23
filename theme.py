"""
نظام الثيم والألوان
"""

# الألوان الرئيسية
COLORS = {
    # الصادر - أزرق
    'outgoing_primary': '#1565C0',
    'outgoing_light': '#1976D2',
    'outgoing_dark': '#0D47A1',
    'outgoing_bg': '#E3F2FD',
    'outgoing_accent': '#42A5F5',

    # الوارد - أخضر
    'incoming_primary': '#2E7D32',
    'incoming_light': '#388E3C',
    'incoming_dark': '#1B5E20',
    'incoming_bg': '#E8F5E9',
    'incoming_accent': '#66BB6A',

    # عام
    'white': '#FFFFFF',
    'black': '#000000',
    'background': '#F5F5F5',
    'surface': '#FFFFFF',
    'primary': '#1565C0',
    'secondary': '#2E7D32',
    'error': '#D32F2F',
    'warning': '#F57F17',
    'success': '#2E7D32',
    'text_primary': '#212121',
    'text_secondary': '#757575',
    'divider': '#BDBDBD',
    'card_bg': '#FFFFFF',
    'header_bg': '#1565C0',

    # الوضع الليلي
    'dark_background': '#121212',
    'dark_surface': '#1E1E1E',
    'dark_card': '#2D2D2D',
    'dark_text': '#FFFFFF',
    'dark_text_secondary': '#BDBDBD',
    'dark_divider': '#424242',

    # حالات الصادر
    'status_pending': '#FF8F00',
    'status_done': '#2E7D32',

    # حالات الوارد
    'status_exported': '#1565C0',
    'status_impossible': '#D32F2F',
    'status_processing': '#FF8F00',
}

STATUS_COLORS_OUTGOING = {
    'قيد المتابعة': '#FF8F00',
    'تم الإنجاز': '#2E7D32',
}

STATUS_COLORS_INCOMING = {
    'تم التصدير': '#1565C0',
    'تم الإنجاز': '#2E7D32',
    'غير ممكن': '#D32F2F',
    'قيد المعالجة': '#FF8F00',
}

OUTGOING_STATUSES = ['قيد المتابعة', 'تم الإنجاز']
INCOMING_STATUSES = ['قيد المعالجة', 'تم التصدير', 'تم الإنجاز', 'غير ممكن']
