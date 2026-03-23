[app]
# معلومات التطبيق
title = نظام المراسلات
package.name = correspondence
package.domain = org.correspondence

# الملف الرئيسي
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ttf,db,txt
source.include_patterns = fonts/*.ttf, assets/*.png, assets/*.jpg

# الإصدار
version = 1.0

# المتطلبات
requirements = python3,kivy==2.3.1,kivymd==1.2.0,sqlite3,pillow,arabic-reshaper,python-bidi,plyer,fpdf2

# الأيقونة
#icon.filename = %(source.dir)s/assets/icon.png

# شاشة البداية
#presplash.filename = %(source.dir)s/assets/presplash.png

# الاتجاه
orientation = portrait

# الإصدارات
android.minapi = 21
android.api = 33
android.ndk = 25b
android.sdk = 33

# الصلاحيات
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,CAMERA,VIBRATE,RECEIVE_BOOT_COMPLETED

# الـ arch
android.archs = arm64-v8a, armeabi-v7a

# إعدادات إضافية
android.allow_backup = True
android.release_artifact = apk

# Gradle
android.gradle_dependencies = 

# fullscreen
fullscreen = 0

# Log level
log_level = 2

[buildozer]
log_level = 2
warn_on_root = 1
