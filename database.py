"""
نظام قاعدة البيانات - SQLite
نظام أرشفة وإدارة المراسلات
"""
import sqlite3
import os
from datetime import datetime


def get_db_path():
    """الحصول على مسار قاعدة البيانات"""
    try:
        from android.storage import app_storage_path
        db_dir = app_storage_path()
    except ImportError:
        db_dir = os.path.expanduser("~")
    return os.path.join(db_dir, "correspondence.db")


class Database:
    def __init__(self):
        self.db_path = get_db_path()
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """تهيئة قاعدة البيانات وإنشاء الجداول"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # جدول الجهات
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                type TEXT DEFAULT 'both',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # جدول المعنيين بالتعامل
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS handlers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                department TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # جدول المراسلات الصادرة
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS outgoing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT NOT NULL,
                date TEXT NOT NULL,
                subject TEXT NOT NULL,
                entity_id INTEGER,
                entity_name TEXT,
                handler_id INTEGER,
                handler_name TEXT,
                notes TEXT,
                status TEXT DEFAULT 'قيد المتابعة',
                attachment_path TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (entity_id) REFERENCES entities(id),
                FOREIGN KEY (handler_id) REFERENCES handlers(id)
            )
        """)

        # جدول المراسلات الواردة
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS incoming (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                number TEXT NOT NULL,
                receive_date TEXT NOT NULL,
                subject TEXT NOT NULL,
                entity_id INTEGER,
                entity_name TEXT,
                handler_id INTEGER,
                handler_name TEXT,
                export_date TEXT,
                notes TEXT,
                status TEXT DEFAULT 'قيد المعالجة',
                attachment_path TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (entity_id) REFERENCES entities(id),
                FOREIGN KEY (handler_id) REFERENCES handlers(id)
            )
        """)

        # جدول الإعدادات
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        # إدخال إعدادات افتراضية
        defaults = [
            ('institution_name', 'اسم المؤسسة'),
            ('institution_logo', ''),
            ('pin_code', ''),
            ('lock_enabled', '0'),
            ('dark_mode', '0'),
            ('notification_days', '3'),
        ]
        for key, value in defaults:
            cursor.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (key, value)
            )

        # إدخال بيانات تجريبية للجهات
        sample_entities = [
            ('وزارة الداخلية', 'both'),
            ('وزارة المالية', 'both'),
            ('المديرية العامة', 'both'),
            ('مكتب المحافظ', 'both'),
            ('البلدية', 'both'),
        ]
        for name, etype in sample_entities:
            cursor.execute(
                "INSERT OR IGNORE INTO entities (name, type) VALUES (?, ?)",
                (name, etype)
            )

        # إدخال بيانات تجريبية للمعنيين
        sample_handlers = [
            ('أحمد محمد', 'قسم الإدارة'),
            ('سارة علي', 'قسم المالية'),
            ('محمد عبدالله', 'قسم التقنية'),
            ('فاطمة حسن', 'قسم الموارد البشرية'),
        ]
        for name, dept in sample_handlers:
            cursor.execute(
                "INSERT OR IGNORE INTO handlers (name, department) VALUES (?, ?)",
                (name, dept)
            )

        conn.commit()
        conn.close()

    # ==================== الجهات ====================
    def get_entities(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM entities ORDER BY name")
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def add_entity(self, name, etype='both'):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO entities (name, type) VALUES (?, ?)", (name, etype)
            )
            conn.commit()
            result = cursor.lastrowid
        except sqlite3.IntegrityError:
            result = None
        conn.close()
        return result

    def delete_entity(self, entity_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM entities WHERE id=?", (entity_id,))
        conn.commit()
        conn.close()

    # ==================== المعنيون ====================
    def get_handlers(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM handlers ORDER BY name")
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def add_handler(self, name, department=''):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO handlers (name, department) VALUES (?, ?)", (name, department)
            )
            conn.commit()
            result = cursor.lastrowid
        except sqlite3.IntegrityError:
            result = None
        conn.close()
        return result

    def delete_handler(self, handler_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM handlers WHERE id=?", (handler_id,))
        conn.commit()
        conn.close()

    # ==================== الصادر ====================
    def get_outgoing(self, search='', status='', entity=''):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM outgoing WHERE 1=1"
        params = []
        if search:
            query += " AND (number LIKE ? OR subject LIKE ? OR entity_name LIKE ? OR handler_name LIKE ?)"
            params.extend([f'%{search}%'] * 4)
        if status:
            query += " AND status=?"
            params.append(status)
        if entity:
            query += " AND entity_name LIKE ?"
            params.append(f'%{entity}%')
        query += " ORDER BY created_at DESC"
        cursor.execute(query, params)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def add_outgoing(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO outgoing 
            (number, date, subject, entity_id, entity_name, handler_id, handler_name, notes, status, attachment_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('number', ''),
            data.get('date', datetime.now().strftime('%Y-%m-%d')),
            data.get('subject', ''),
            data.get('entity_id'),
            data.get('entity_name', ''),
            data.get('handler_id'),
            data.get('handler_name', ''),
            data.get('notes', ''),
            data.get('status', 'قيد المتابعة'),
            data.get('attachment_path', ''),
        ))
        conn.commit()
        result = cursor.lastrowid
        conn.close()
        return result

    def update_outgoing(self, record_id, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE outgoing SET
            number=?, date=?, subject=?, entity_id=?, entity_name=?,
            handler_id=?, handler_name=?, notes=?, status=?, attachment_path=?,
            updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (
            data.get('number', ''),
            data.get('date', ''),
            data.get('subject', ''),
            data.get('entity_id'),
            data.get('entity_name', ''),
            data.get('handler_id'),
            data.get('handler_name', ''),
            data.get('notes', ''),
            data.get('status', ''),
            data.get('attachment_path', ''),
            record_id
        ))
        conn.commit()
        conn.close()

    def delete_outgoing(self, record_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM outgoing WHERE id=?", (record_id,))
        conn.commit()
        conn.close()

    def get_outgoing_by_id(self, record_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM outgoing WHERE id=?", (record_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    # ==================== الوارد ====================
    def get_incoming(self, search='', status='', entity=''):
        conn = self.get_connection()
        cursor = conn.cursor()
        query = "SELECT * FROM incoming WHERE 1=1"
        params = []
        if search:
            query += " AND (number LIKE ? OR subject LIKE ? OR entity_name LIKE ? OR handler_name LIKE ?)"
            params.extend([f'%{search}%'] * 4)
        if status:
            query += " AND status=?"
            params.append(status)
        if entity:
            query += " AND entity_name LIKE ?"
            params.append(f'%{entity}%')
        query += " ORDER BY created_at DESC"
        cursor.execute(query, params)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def add_incoming(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO incoming 
            (number, receive_date, subject, entity_id, entity_name, handler_id, handler_name, export_date, notes, status, attachment_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get('number', ''),
            data.get('receive_date', datetime.now().strftime('%Y-%m-%d')),
            data.get('subject', ''),
            data.get('entity_id'),
            data.get('entity_name', ''),
            data.get('handler_id'),
            data.get('handler_name', ''),
            data.get('export_date', ''),
            data.get('notes', ''),
            data.get('status', 'قيد المعالجة'),
            data.get('attachment_path', ''),
        ))
        conn.commit()
        result = cursor.lastrowid
        conn.close()
        return result

    def update_incoming(self, record_id, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE incoming SET
            number=?, receive_date=?, subject=?, entity_id=?, entity_name=?,
            handler_id=?, handler_name=?, export_date=?, notes=?, status=?, attachment_path=?,
            updated_at=CURRENT_TIMESTAMP
            WHERE id=?
        """, (
            data.get('number', ''),
            data.get('receive_date', ''),
            data.get('subject', ''),
            data.get('entity_id'),
            data.get('entity_name', ''),
            data.get('handler_id'),
            data.get('handler_name', ''),
            data.get('export_date', ''),
            data.get('notes', ''),
            data.get('status', ''),
            data.get('attachment_path', ''),
            record_id
        ))
        conn.commit()
        conn.close()

    def delete_incoming(self, record_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM incoming WHERE id=?", (record_id,))
        conn.commit()
        conn.close()

    def get_incoming_by_id(self, record_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM incoming WHERE id=?", (record_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    # ==================== الإعدادات ====================
    def get_setting(self, key, default=''):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key=?", (key,))
        row = cursor.fetchone()
        conn.close()
        return row['value'] if row else default

    def set_setting(self, key, value):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, str(value))
        )
        conn.commit()
        conn.close()

    # ==================== الإحصائيات ====================
    def get_statistics(self):
        conn = self.get_connection()
        cursor = conn.cursor()

        stats = {}

        # إحصائيات الصادر
        cursor.execute("SELECT COUNT(*) as total FROM outgoing")
        stats['outgoing_total'] = cursor.fetchone()['total']

        cursor.execute("SELECT COUNT(*) as c FROM outgoing WHERE status='تم الإنجاز'")
        stats['outgoing_done'] = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM outgoing WHERE status='قيد المتابعة'")
        stats['outgoing_pending'] = cursor.fetchone()['c']

        # إحصائيات الوارد
        cursor.execute("SELECT COUNT(*) as total FROM incoming")
        stats['incoming_total'] = cursor.fetchone()['total']

        cursor.execute("SELECT COUNT(*) as c FROM incoming WHERE status='تم الإنجاز'")
        stats['incoming_done'] = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM incoming WHERE status='قيد المعالجة'")
        stats['incoming_pending'] = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM incoming WHERE status='تم التصدير'")
        stats['incoming_exported'] = cursor.fetchone()['c']

        cursor.execute("SELECT COUNT(*) as c FROM incoming WHERE status='غير ممكن'")
        stats['incoming_impossible'] = cursor.fetchone()['c']

        # إحصائيات شهرية
        current_month = datetime.now().strftime('%Y-%m')
        cursor.execute(
            "SELECT COUNT(*) as c FROM outgoing WHERE date LIKE ?",
            (f'{current_month}%',)
        )
        stats['outgoing_this_month'] = cursor.fetchone()['c']

        cursor.execute(
            "SELECT COUNT(*) as c FROM incoming WHERE receive_date LIKE ?",
            (f'{current_month}%',)
        )
        stats['incoming_this_month'] = cursor.fetchone()['c']

        # إحصائيات سنوية
        current_year = datetime.now().strftime('%Y')
        cursor.execute(
            "SELECT COUNT(*) as c FROM outgoing WHERE date LIKE ?",
            (f'{current_year}%',)
        )
        stats['outgoing_this_year'] = cursor.fetchone()['c']

        cursor.execute(
            "SELECT COUNT(*) as c FROM incoming WHERE receive_date LIKE ?",
            (f'{current_year}%',)
        )
        stats['incoming_this_year'] = cursor.fetchone()['c']

        conn.close()
        return stats

    def get_monthly_report(self, year, month):
        """تقرير شهري"""
        conn = self.get_connection()
        cursor = conn.cursor()
        period = f'{year}-{month:02d}'

        cursor.execute(
            "SELECT * FROM outgoing WHERE date LIKE ? ORDER BY date",
            (f'{period}%',)
        )
        outgoing = [dict(row) for row in cursor.fetchall()]

        cursor.execute(
            "SELECT * FROM incoming WHERE receive_date LIKE ? ORDER BY receive_date",
            (f'{period}%',)
        )
        incoming = [dict(row) for row in cursor.fetchall()]

        conn.close()
        return {'outgoing': outgoing, 'incoming': incoming}

    def get_yearly_report(self, year):
        """تقرير سنوي"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM outgoing WHERE date LIKE ? ORDER BY date",
            (f'{year}%',)
        )
        outgoing = [dict(row) for row in cursor.fetchall()]

        cursor.execute(
            "SELECT * FROM incoming WHERE receive_date LIKE ? ORDER BY receive_date",
            (f'{year}%',)
        )
        incoming = [dict(row) for row in cursor.fetchall()]

        conn.close()
        return {'outgoing': outgoing, 'incoming': incoming}

    def get_overdue_pending(self, days=3):
        """الحصول على المراسلات المتأخرة قيد المتابعة"""
        conn = self.get_connection()
        cursor = conn.cursor()
        from datetime import timedelta
        cutoff = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        cursor.execute(
            "SELECT * FROM outgoing WHERE status='قيد المتابعة' AND date <= ?",
            (cutoff,)
        )
        outgoing = [dict(row) for row in cursor.fetchall()]

        cursor.execute(
            "SELECT * FROM incoming WHERE status='قيد المعالجة' AND receive_date <= ?",
            (cutoff,)
        )
        incoming = [dict(row) for row in cursor.fetchall()]

        conn.close()
        return {'outgoing': outgoing, 'incoming': incoming}

    def get_next_outgoing_number(self):
        """الحصول على الرقم التالي للصادر"""
        conn = self.get_connection()
        cursor = conn.cursor()
        year = datetime.now().strftime('%Y')
        cursor.execute(
            "SELECT COUNT(*) as c FROM outgoing WHERE date LIKE ?",
            (f'{year}%',)
        )
        count = cursor.fetchone()['c']
        conn.close()
        return f"{count + 1}/{year}"

    def get_next_incoming_number(self):
        """الحصول على الرقم التالي للوارد"""
        conn = self.get_connection()
        cursor = conn.cursor()
        year = datetime.now().strftime('%Y')
        cursor.execute(
            "SELECT COUNT(*) as c FROM incoming WHERE receive_date LIKE ?",
            (f'{year}%',)
        )
        count = cursor.fetchone()['c']
        conn.close()
        return f"{count + 1}/{year}"
