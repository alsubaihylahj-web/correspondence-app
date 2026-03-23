"""
الأدوات المساعدة
"""
import os
import shutil
from datetime import datetime


def format_date_arabic(date_str):
    """تنسيق التاريخ بالعربية"""
    if not date_str:
        return ''
    try:
        dt = datetime.strptime(date_str[:10], '%Y-%m-%d')
        months_ar = [
            '', 'يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
            'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'
        ]
        return f"{dt.day} {months_ar[dt.month]} {dt.year}"
    except Exception:
        return date_str


def get_today():
    """الحصول على تاريخ اليوم"""
    return datetime.now().strftime('%Y-%m-%d')


def get_current_year():
    return datetime.now().year


def get_current_month():
    return datetime.now().month


def backup_database(db_path, backup_dir):
    """نسخ احتياطي لقاعدة البيانات"""
    if not os.path.exists(backup_dir):
        os.makedirs(backup_dir)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_path = os.path.join(backup_dir, f'correspondence_backup_{timestamp}.db')
    shutil.copy2(db_path, backup_path)
    return backup_path


def get_attachment_dir():
    """الحصول على مجلد المرفقات"""
    try:
        from android.storage import app_storage_path
        base = app_storage_path()
    except ImportError:
        base = os.path.expanduser("~")
    att_dir = os.path.join(base, 'attachments')
    if not os.path.exists(att_dir):
        os.makedirs(att_dir)
    return att_dir


def copy_attachment(source_path):
    """نسخ المرفق إلى مجلد التطبيق"""
    if not source_path or not os.path.exists(source_path):
        return source_path
    att_dir = get_attachment_dir()
    filename = os.path.basename(source_path)
    dest_path = os.path.join(att_dir, filename)
    shutil.copy2(source_path, dest_path)
    return dest_path


def truncate_text(text, max_len=40):
    """اختصار النص"""
    if not text:
        return ''
    return text[:max_len] + '...' if len(text) > max_len else text
