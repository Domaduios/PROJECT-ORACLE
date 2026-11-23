# 📋 تعليمات التشغيل - PROJECT ORACLE

## 🎯 الخطوات بالترتيب

---

## المرة الأولى (Setup):

### 1️⃣ تأكد من البرامج المطلوبة

**Python:**
- نزّل من: https://python.org (إصدار 3.9 أو أحدث)
- ✅ **مهم:** اختار "Add Python to PATH" أثناء التنصيب

**Node.js:**
- نزّل من: https://nodejs.org (إصدار 18 أو أحدث)

**تحقق من التنصيب:**
```bash
python --version
node --version
```

---

### 2️⃣ نصّب Dependencies

**Double-click على:** `SETUP.bat`

ده هينصّب:
- ✅ Backend dependencies (FastAPI, uvicorn, etc.)
- ✅ Frontend dependencies (React, Vite, etc.)
- ✅ Virtual environment للـ backend

⏱️ **الوقت:** 5-10 دقايق

---

### 3️⃣ جهّز Database

**Double-click على:** `INIT_DATABASE.bat`

ده هيعمل:
- ✅ ينشئ الـ database tables
- ✅ يضيف المستخدم الافتراضي (admin)

---

### 4️⃣ تحقق من كل حاجة

**Double-click على:** `CHECK_EVERYTHING.bat`

لازم كل الـ checks تعدي بنجاح ✅

---

## تشغيل البروجيكت (كل مرة):

### الطريقة السهلة 🚀

**Double-click على:** `START-APP.bat`

**ده هيعمل:**
1. ✅ يتأكد من Python و Node.js
2. ✅ يشغّل Backend (port 8000)
3. ✅ يشغّل Frontend (port 5173)
4. ✅ يفتح المتصفح لوحده

⏱️ **الوقت:** 10-15 ثانية

---

## إيقاف البروجيكت:

**Double-click على:** `STOP-APP.bat`

ده بيقفل كل الخدمات دفعة واحدة

---

## استخدام البروجيكت:

### 1️⃣ تسجيل الدخول

```
URL: http://localhost:5173
Email: admin@oracle.local
Password: admin123
```

### 2️⃣ إنشاء Project

- روح على **"Projects"**
- اضغط **"New project"**
- اختار:
  - **Git URL:** مثلاً `https://github.com/user/repo`
  - أو **Upload ZIP:** ارفع ملف ZIP

### 3️⃣ تحليل الكود

- روح على **"Analysis"**
- اضغط **"Run Analysis"**
- استنى ~30 ثانية

### 4️⃣ اقتراحات التحسين (NEW! 🆕)

- روح على **"Improvements"**
- اضغط **"Generate Suggestions"**
- شوف كل الاقتراحات من الـ AI!

---

## الصفحات المتاحة:

1. **Dashboard** 📊 - نظرة عامة على البروجيكت
2. **Analysis** 🔍 - نتائج التحليل والمشاكل
3. **Improvements** 💡 - اقتراحات التحسين بالـ AI (جديد!)
4. **Graph** 🕸️ - رسم الـ dependencies
5. **Scenarios** 🎯 - مقارنة سيناريوهات مختلفة
6. **Test Runs** 🧪 - تشغيل الـ tests
7. **Requirements** 📝 - إدارة المتطلبات
8. **Projects** 📁 - إدارة المشاريع
9. **Settings** ⚙️ - إعدادات الـ AI

---

## إعدادات الـ AI:

### Demo Mode (افتراضي - بدون API key):

1. روح على **Settings**
2. اختار **"Demo (offline templates)"**
3. اضغط **Save**

### Real AI (محتاج API key):

فتح الملف: `backend\.env`

اختار واحد:

```env
# Ollama (مجاني)
OLLAMA_API_KEY=your_key_here
OLLAMA_MODEL=gemma:2b

# أو OpenAI
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini

# أو Anthropic
ANTHROPIC_API_KEY=your_key_here
ANTHROPIC_MODEL=claude-3-5-haiku-latest
```

بعد التعديل، restart الـ Backend

---

## 🐛 لو حصلت مشكلة:

### "Can't reach the Oracle server"

**الحل:**
1. تأكد إن Backend window شغال
2. شوف لو في errors في الـ terminal
3. جرب: `TEST_BACKEND.bat`
4. لو لسه مش شغال: `STOP-APP.bat` ثم `START-APP.bat`

### "No module named uvicorn"

**الحل:**
```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
```

### Port already in use

**الحل:**
```bash
STOP-APP.bat
# ثم
START-APP.bat
```

### كل شيء آخر

**الحل:**
```bash
CHECK_EVERYTHING.bat
```

شوف الـ output وصلح المشاكل

أو شوف: `TROUBLESHOOTING.md`

---

## 📁 الملفات المهمة:

```
PROJECT ORACLE/
│
├── 🚀 START-APP.bat         ← شغّل كل حاجة
├── 🛑 STOP-APP.bat          ← أوقف كل حاجة
├── ⚙️ SETUP.bat              ← أول مرة بس: نصّب dependencies
├── 🗄️ INIT_DATABASE.bat     ← أول مرة بس: جهّز database
├── ✅ CHECK_EVERYTHING.bat  ← تحقق من كل شيء
├── 🔧 TEST_BACKEND.bat      ← جرب Backend بس
│
├── 📂 backend/              ← FastAPI Backend
├── 📂 frontend/             ← React Frontend
│
└── 📚 docs/
    ├── INSTRUCTIONS_AR.md   ← هذا الملف
    ├── TROUBLESHOOTING.md   ← حلول المشاكل
    ├── START_GUIDE_AR.md    ← دليل سريع
    └── VISUAL_GUIDE.txt     ← دليل مرئي
```

---

## ✅ Checklist - تأكد من:

قبل التشغيل الأول:
- [ ] Python منصّب (3.9+)
- [ ] Node.js منصّب (18+)
- [ ] شغّلت `SETUP.bat`
- [ ] شغّلت `INIT_DATABASE.bat`
- [ ] شغّلت `CHECK_EVERYTHING.bat` ونجح

كل مرة تشغّل:
- [ ] شغّلت `START-APP.bat`
- [ ] Backend window فتح بدون errors
- [ ] Frontend window فتح بدون errors
- [ ] المتصفح فتح على http://localhost:5173
- [ ] قدرت تسجل دخول

بعد الاستخدام:
- [ ] شغّلت `STOP-APP.bat`
- أو قفلت الـ windows يدوياً

---

## 🎯 Quick Test:

بعد التشغيل، جرب:

1. ✅ Login: admin@oracle.local / admin123
2. ✅ Projects → Create new project
3. ✅ Analysis → Run Analysis
4. ✅ Graph → View dependency graph
5. ✅ Improvements → Generate AI suggestions

لو كل ده اشتغل، يبقى البروجيكت شغال 100%! 🎉

---

## 🔗 روابط مفيدة:

- **Frontend:** http://localhost:5173
- **Backend:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

---

## 💡 نصائح:

1. **Backend لازم يشتغل الأول** قبل Frontend
2. **استنى 10-15 ثانية** بعد التشغيل
3. **لو حصلت مشكلة،** شغّل `CHECK_EVERYTHING.bat`
4. **لو عايز تستخدم AI حقيقي،** ضيف API key في `.env`
5. **خلّي الـ terminal windows مفتوحة** أثناء الاستخدام

---

**📅 تاريخ:** 4 نوفمبر 2026  
**✅ الحالة:** جاهز للاستخدام  
**📍 المكان:** `D:\Projects\PROJECT ORACLE`

**🎉 استمتع بالبروجيكت! 🎉**
