# 📁 Organized Files - ملفات منظمة

هذا المجلد يحتوي على الملفات المساعدة والاختبارية التي تم نقلها من الجذر للحفاظ على النظافة.

---

## 📂 محتويات المجلد

### 1. scripts/ - سكريبتات التشغيل

```
ملفات .bat للتشغيل السريع على Windows:
├── START-APP.bat              → تشغيل Backend + Frontend
├── START-APP-TAILSCALE.bat    → تشغيل مع Tailscale
├── CHECK-CONFIG.bat           → فحص الإعدادات
├── CHECK-EVERYTHING.bat       → فحص شامل
├── DIAGNOSE.bat               → تشخيص المشاكل
├── ENABLE-TESTS.bat           → تفعيل الاختبارات
├── INIT_DATABASE.bat          → إنشاء قاعدة البيانات
├── SETUP.bat                  → إعداد أولي
├── STOP-APP.bat               → إيقاف التطبيق
├── TEST_BACKEND.bat           → اختبار Backend
├── TEST_GIT_BACKEND.bat       → اختبار Git
└── ... والمزيد
```

**الاستخدام:**
```bash
cd organized/scripts/
START-APP.bat
```

---

### 2. tests/ - ملفات الاختبار

```
ملفات Python للاختبار والفحص:
├── test_*.py                  → اختبارات متنوعة
├── check_*.py                 → فحوصات
├── fix_*.py                   → إصلاحات
├── show_*.py                  → عرض معلومات
├── quick_check.py             → فحص سريع
└── oracle.db                  → قاعدة بيانات تجريبية
```

**الاستخدام:**
```bash
cd organized/tests/
python test_ollama_simple.py
```

---

### 3. config-files/ - ملفات الإعدادات

```
ملفات البيئة والإعدادات:
├── .env                       → إعدادات البيئة (حساس!)
├── .env.example               → مثال للإعدادات
├── start.sh                   → سكريبت Linux/Mac
└── ... والمزيد
```

**⚠️ تحذير:**
ملف `.env` يحتوي على معلومات حساسة (API keys)، لا تشاركه!

---

### 4. docs-archive/ - وثائق قديمة

```
ملفات توثيقية من إصدارات سابقة:
├── START_GUIDE_AR.md
├── START_QUICK_AR.md
├── FINAL_SUMMARY_AR.md
├── INSTRUCTIONS_AR.md
├── README_QUICK_START.md
└── ... والمزيد
```

هذه الملفات قديمة. استخدم الوثائق الجديدة في الجذر:
- `README.md`
- `INDEX.md`
- `PROJECT_COMPLETE_OVERVIEW.md`
- `QUICK_START_AR.md`

---

## 🎯 لماذا تم نقل هذه الملفات؟

**قبل:**
```
PROJECT ORACLE/
├── 53 ملف في الجذر ❌
├── غير منظم
└── صعب الوصول للملفات المهمة
```

**بعد:**
```
PROJECT ORACLE/
├── 10 ملفات وثائقية رئيسية ✅
├── 6 مجلدات منظمة
└── سهل الوصول لأي شيء
```

---

## 📖 للوصول للوثائق الرئيسية

ارجع للجذر:
```bash
cd ..
```

ثم اقرأ:
- `INDEX.md` - فهرس شامل
- `README.md` - البداية
- `PROJECT_COMPLETE_OVERVIEW.md` - الشرح الكامل

---

*تم التنظيم في نوفمبر 2026*

