# Debian Calculator Android

نسخة Android من مشروع Debian Calculator، بواجهة Kivy، ومفتوحة المصدر برخصة MIT.

## بناء APK من الهاتف باستخدام GitHub Actions

1. أنشئ مستودع GitHub جديداً وارفع جميع ملفات هذا المشروع.
2. افتح تبويب **Actions** في المستودع.
3. اختر **Build Debian Calculator APK**.
4. اضغط **Run workflow** وانتظر انتهاء البناء.
5. افتح عملية البناء الناجحة، ثم نزّل artifact باسم `Debian-Calculator-APK`.
6. فك ضغط artifact لتحصل على ملف APK، ثم افتحه على هاتف Android للتثبيت.

> أول بناء قد يستغرق وقتاً أطول لأنه ينزّل Android SDK/NDK ومكونات البناء.

## تشغيل نسخة سطح المكتب على Debian

يتطلب هذا المشروع Python 3 وKivy:

```bash
sudo apt update
sudo apt install -y python3 python3-pip
python3 -m pip install kivy
python3 main.py
```

## التعديل

- `main.py`: الواجهة والحسابات.
- `buildozer.spec`: اسم التطبيق وإعدادات Android.
- `.github/workflows/build-apk.yml`: خطوات بناء APK على GitHub.

## ملاحظات
- الملف الناتج من سير العمل هو APK تجريبي (debug) قابل للتثبيت للاختبار.
- للنشر على متجر Google Play، أنشئ لاحقاً إصداراً موقّعاً (release) بمفتاح خاص بك.
- المشروع لا يحتاج إلى اتصال بالإنترنت أثناء استخدام الآلة الحاسبة.

## License
MIT — راجع ملف `LICENSE`.
