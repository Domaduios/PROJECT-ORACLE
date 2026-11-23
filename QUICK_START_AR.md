# 🚀 دليل البدء السريع - PROJECT ORACLE

**نظام تحليل الأكواد البرمجية بالذكاء الاصطناعي**

---

## 📋 المحتويات

1. [ماذا تحتاج؟](#-ماذا-تحتاج)
2. [التشغيل السريع](#-التشغيل-السريع)
3. [أول استخدام](#-أول-استخدام)
4. [المشاكل الشائعة](#-المشاكل-الشائعة)

---

## 🎯 ماذا تحتاج؟

```
✅ Python 3.10 أو أحدث
✅ Node.js 18 أو أحدث
✅ متصفح حديث (Chrome, Firefox, Edge)
```

**اختياري:**
- Docker (للاختبارات الآمنة)
- Git (لاستنساخ المشاريع من GitHub)

---

## ⚡ التشغيل السريع

### الطريقة الأولى: Windows Batch Files

```batch
# 1. تشغيل كل شيء
START-APP.bat

# 2. فحص الإعدادات
CHECK-CONFIG.bat
```

### الطريقة الثانية: يدوياً

#### **Backend (الواجهة الخلفية)**

```bash
# 1. افتح Terminal في مجلد backend
cd backend

# 2. أنشئ بيئة Python افتراضية
python -m venv venv

# 3. فعّل البيئة
.\venv\Scripts\activate

# 4. ثبّت الحزم
pip install -r requirements.txt

# 5. طبّق Migrations
alembic upgrade head

# 6. شغّل Backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ **Backend يعمل الآن:** http://localhost:8000

#### **Frontend (الواجهة الأمامية)**

```bash
# 1. افتح Terminal جديد في مجلد frontend
cd frontend

# 2. ثبّت الحزم
npm install

# 3. شغّل Frontend
npm run dev
```

✅ **Frontend يعمل الآن:** http://localhost:5173

---

## 🎨 أول استخدام

### 1️⃣ التسجيل

1. افتح http://localhost:5173
2. اضغط "Register"
3. أدخل:
   - Email: `test@example.com`
   - Username: `testuser`
   - Password: `12345678` (8 أحرف على الأقل)
4. اضغط "Register"

### 2️⃣ إنشاء مشروع

1. اضغط "New Project"
2. أدخل:
   - Name: `My First Project`
   - Description: `Testing Oracle` (اختياري)
3. اضغط "Create"

### 3️⃣ رفع الكود

**خيار أ: رفع ملف ZIP**
1. اضغط "Upload Repository"
2. اختر `backend/sample_repos/demo-shop.zip`
3. انتظر حتى ينتهي الرفع

**خيار ب: استنساخ من Git**
1. اضغط "Clone from Git"
2. أدخل URL (مثلاً: https://github.com/username/repo)
3. اضغط "Clone"

### 4️⃣ تشغيل التحليل

1. اضغط "Run Analysis"
2. انتظر 10-30 ثانية
3. شاهد النتائج:
   - 🔴 المشاكل الأمنية (Security Findings)
   - 📊 المقاييس (LOC, Complexity)
   - 🕸️ الـ Dependency Graph

### 5️⃣ توليد السيناريوهات

1. اذهب إلى "Scenarios"
2. اكتب طلباً (مثلاً: "Add user authentication")
3. اضغط "Generate"
4. قارن بين 3 سيناريوهات:
   - **Simple:** سريع وبسيط
   - **Moderate:** متوسط الجهد
   - **Complex:** شامل ودقيق

### 6️⃣ تشغيل الاختبارات (اختياري)

1. اذهب إلى "Tests"
2. اختر Framework (pytest/jest/junit)
3. اضغط "Run Tests"
4. شاهد النتائج المباشرة

---

## 🧩 استكشاف المميزات

### Analysis (التحليل)

```
📁 Findings           → مشاكل الأمان والجودة
📊 Metrics            → إحصائيات الكود
🕸️  Dependency Graph   → العلاقات بين الملفات
```

**إصلاح تلقائي:**
- اضغط "Apply Fix" على أي مشكلة
- ✅ تفعيل "Auto Re-scan" في Settings لإعادة التحليل تلقائياً

### Scenarios (السيناريوهات)

```
اكتب: "Add payment gateway"

النتيجة:
├── Simple (8-12h)    → تكامل أساسي مع Stripe
├── Moderate (20-30h) → إضافة webhooks ومعالجة الأخطاء
└── Complex (40-60h)  → نظام دفع متكامل مع تشفير PCI
```

### Requirements (المتطلبات)

```
1. أضف متطلباً (مثلاً: "Login validates email")
2. اربطه بملفات الاختبار
3. تتبع التغطية (Coverage %)
```

### Charts (الرسوم البيانية)

```
25 نوع رسم بياني:
├── Bar, Line, Area, Pie
├── Scatter, Bubble, Histogram
├── Gantt, Gauge, Heatmap
└── والمزيد...

+ تحميل PNG بجودة عالية
+ تحليل إحصائي تلقائي
```

### History (سجل الإصلاحات)

```
شاهد:
├── ماذا تم إصلاحه
├── متى
├── Diff كامل (+ الأسطر المضافة / - المحذوفة)
```

---

## 🌍 تغيير اللغة

1. اذهب إلى "Settings"
2. اختر Language:
   - 🇬🇧 English
   - 🇸🇦 العربية ✅
   - 🇫🇷 Français
   - 🇪🇸 Español
3. الواجهة تتحول فوراً!

---

## ⚙️ الإعدادات (Settings)

### Analysis

```
✅ Auto Re-scan after Fix
   → يعيد تشغيل التحليل تلقائياً بعد إصلاح أي مشكلة
```

### AI Provider

```
الافتراضي: Ollama (مجاني)

للتغيير:
1. عدّل ملف .env في الجذر
2. غيّر AI_PROVIDER=ollama إلى openai
3. أضف OPENAI_API_KEY=sk-...
4. أعد تشغيل Backend
```

---

## ❌ المشاكل الشائعة

### 1. "Module not found" (Backend)

**السبب:** البيئة الافتراضية (venv) غير مفعلة

**الحل:**
```bash
cd backend
.\venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

---

### 2. "Port 8000 already in use"

**السبب:** Backend شغال من قبل

**الحل (Windows):**
```batch
netstat -ano | findstr :8000
taskkill /PID <الرقم> /F
```

**الحل (Linux/Mac):**
```bash
lsof -ti:8000 | xargs kill -9
```

---

### 3. Frontend لا يتصل بالـ Backend

**السبب:** عنوان API خاطئ

**الحل:**
1. افتح `frontend/src/lib/api.ts`
2. تأكد من السطر:
```typescript
private baseURL = "http://localhost:8000/api/v1";
```

---

### 4. "Database locked" (SQLite)

**السبب:** عدة processes تستخدم نفس الـ database

**الحل:**
```bash
# أغلق كل terminals
# أعد تشغيل Backend مرة واحدة فقط
```

---

### 5. التحليل يفشل

**الأسباب المحتملة:**
- ملف ZIP تالف
- Git URL خاطئ
- ملفات غير مدعومة

**الحل:**
1. تأكد من صحة الملف/URL
2. جرب مشروع تجريبي: `backend/sample_repos/demo-shop.zip`
3. تحقق من logs في Terminal

---

## 📊 ماذا بعد؟

### تعلّم المزيد

```
📖 PROJECT_COMPLETE_OVERVIEW.md  → شرح شامل ومفصل
📖 README.md                     → الوثيقة الرئيسية
📖 CHANGELOG.md                  → سجل التحديثات
📖 TROUBLESHOOTING.md            → حل مشاكل متقدمة
```

### تجربة مميزات متقدمة

```
🔬 Docker Sandbox Tests       → اختبارات آمنة ومعزولة
🤖 AI Scenario Generation     → توليد خطط تطوير ذكية
📈 Advanced Charts (25 type)  → رسوم بيانية احترافية
🔗 Dependency Graph           → رؤية العلاقات بين الملفات
```

---

## 🎯 الخلاصة

```
✅ تثبيت Backend + Frontend
✅ التسجيل وإنشاء مشروع
✅ رفع/استنساخ الكود
✅ تشغيل التحليل
✅ استكشاف النتائج
━━━━━━━━━━━━━━━━━━━━━━━
🎉 أنت الآن جاهز!
```

---

## 📧 الدعم

**مشكلة؟**
1. تحقق من [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
2. اقرأ [PROJECT_COMPLETE_OVERVIEW.md](PROJECT_COMPLETE_OVERVIEW.md)
3. افتح Issue على GitHub

---

**🌟 استمتع بتحليل أكوادك مع PROJECT ORACLE!**

*آخر تحديث: نوفمبر 2026*

