# نظام أرشفة وإدارة المراسلات
## Correspondence Management System

تطبيق Android متكامل لإدارة وأرشفة المراسلات الصادرة والواردة.

---

## المميزات الرئيسية

### المراسلات الصادرة
- إضافة وتعديل وحذف المراسلات الصادرة
- تتبع حالة الإنجاز (قيد المتابعة / تم الإنجاز)
- إرفاق ملفات PDF أو صور
- إدارة الجهات والمعنيين بالتعامل

### المراسلات الواردة
- إضافة وتعديل وحذف المراسلات الواردة
- تتبع حالة المعالجة
- ربط المراسلات الواردة بالصادرة
- إدارة الجهات المرسلة

### الأرشيف
- أرشفة المراسلات المكتملة
- البحث المتقدم في الأرشيف
- استعراض التفاصيل الكاملة

### لوحة التحكم والتقارير
- رسوم بيانية للإحصائيات
- تقارير يومية وشهرية وسنوية
- تصدير التقارير بصيغة PDF

### الإعدادات والأمان
- شاشة قفل بـ PIN
- رفع شعار المؤسسة
- اسم المؤسسة في التقارير
- نسخ احتياطي محلي

---

## طريقة بناء APK

### الطريقة الأولى: GitHub Actions (الأسهل والأسرع)

1. **رفع المشروع على GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/correspondence-app.git
   git push -u origin main
   ```

2. **تشغيل GitHub Actions:**
   - اذهب إلى صفحة المشروع على GitHub
   - انقر على تبويب **Actions**
   - انقر على **Build Android APK**
   - انقر على **Run workflow**

3. **تحميل APK:**
   - بعد اكتمال البناء (20-40 دقيقة)
   - انقر على اسم الـ workflow
   - في قسم **Artifacts** ستجد ملف `correspondence-app-debug.zip`
   - حمّله وفك ضغطه للحصول على ملف `.apk`

---

### الطريقة الثانية: البناء المحلي (Linux/Mac)

#### المتطلبات:
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y git zip unzip openjdk-17-jdk build-essential \
  gcc g++ libssl-dev libffi-dev autoconf automake libtool cmake python3-dev

# Python packages
pip install "cython==0.29.37" buildozer kivy kivymd pillow arabic-reshaper python-bidi fpdf2
```

#### البناء:
```bash
cd correspondence-app
buildozer android debug
```

ستجد ملف APK في مجلد `bin/`

---

### الطريقة الثالثة: استخدام Google Colab (مجاني)

1. افتح [Google Colab](https://colab.research.google.com)
2. أنشئ notebook جديد
3. أضف الكود التالي:

```python
# تثبيت المتطلبات
!apt-get update -qq
!apt-get install -y -qq git zip unzip openjdk-17-jdk build-essential \
  gcc g++ libssl-dev libffi-dev autoconf automake libtool cmake python3-dev

!pip install -q "cython==0.29.37" buildozer kivy kivymd pillow arabic-reshaper python-bidi fpdf2

# رفع ملفات المشروع
from google.colab import files
# ارفع ملف correspondence-app.zip

# فك الضغط
!unzip correspondence-app.zip -d /content/

# البناء
import os
os.chdir('/content/correspondence-app')
!yes | buildozer android debug

# تحميل APK
files.download('/content/correspondence-app/bin/correspondence-debug.apk')
```

---

## هيكل المشروع

```
correspondence-app/
├── main.py                    # الملف الرئيسي للتطبيق
├── buildozer.spec             # إعدادات بناء APK
├── fonts/
│   └── Cairo.ttf              # الخط العربي
├── assets/
│   └── (الصور والأيقونات)
├── utils/
│   ├── database.py            # قاعدة البيانات SQLite
│   ├── theme.py               # الثيم والألوان
│   ├── helpers.py             # الأدوات المساعدة
│   └── report_generator.py   # مولد التقارير PDF
└── .github/
    └── workflows/
        └── build-apk.yml      # GitHub Actions workflow
```

---

## قاعدة البيانات

يستخدم التطبيق SQLite محلياً مع الجداول التالية:

| الجدول | الوصف |
|--------|-------|
| `outgoing` | المراسلات الصادرة |
| `incoming` | المراسلات الواردة |
| `entities` | الجهات |
| `handlers` | المعنيون بالتعامل |
| `archive` | الأرشيف |
| `settings` | إعدادات التطبيق |

---

## التقنيات المستخدمة

| التقنية | الاستخدام |
|---------|-----------|
| Python 3.11 | لغة البرمجة |
| KivyMD 1.2.0 | واجهة المستخدم |
| SQLite | قاعدة البيانات |
| fpdf2 | توليد PDF |
| arabic-reshaper | دعم العربية |
| python-bidi | دعم RTL |
| buildozer | بناء APK |

---

## الدعم والمساهمة

لأي استفسار أو مشكلة، يرجى فتح Issue على GitHub.
