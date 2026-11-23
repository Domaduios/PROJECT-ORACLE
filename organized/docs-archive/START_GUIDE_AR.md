# 🚀 دليل التشغيل السريع

## ⚡ أول مرة تشغّل البروجيكت

**1. Double-click على:** `SETUP.bat`
- ده هينصّب كل الـ dependencies
- هياخد 5-10 دقايق

---

## ▶️ تشغيل البروجيكت

### 🎯 الطريقة السهلة (مُنصح بيها):

**Double-click على:** `START-APP.bat`

**الملف ده بيعمل:**
- ✅ بيشغّل Backend server
- ✅ بيشغّل Frontend server
- ✅ بيفتح المتصفح لوحده
- ✅ بيعرضلك معلومات الدخول

**وبس! كده البروجيكت شغال! 🎉**

---

### 📋 الطريقة اليدوية (لو عايز):

**Backend بس:**
- Double-click: `backend\START-BACKEND.bat`

**Frontend بس:**
- Double-click: `frontend\START-FRONTEND.bat`

---

## 🛑 إيقاف البروجيكت

### الطريقة السهلة:
**Double-click على:** `STOP-APP.bat`
- ده بيقفل Backend و Frontend مع بعض

### الطريقة اليدوية:
- قفّل window الـ Backend
- قفّل window الـ Frontend
- أو اضغط `CTRL+C` في كل window

---

## 🌐 فتح البروجيكت

بعد ما تشغّل `START-APP.bat`:

- **الموقع:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

**بيانات الدخول:**
```
Email: admin@oracle.local
Password: admin123
```

---

## 📁 الملفات الموجودة

```
PROJECT ORACLE/
│
├── START-APP.bat          ← دوس عليه عشان تشغّل كل حاجة
├── STOP-APP.bat           ← دوس عليه عشان توقف كل حاجة
├── SETUP.bat              ← أول مرة بس: ينصّب الـ dependencies
│
├── backend/
│   └── START-BACKEND.bat  ← لو عايز Backend بس
│
└── frontend/
    └── START-FRONTEND.bat ← لو عايز Frontend بس
```

---

## 🎯 تجربة سريعة

بعد التشغيل:

1. ✅ الموقع هيفتح لوحده: http://localhost:5173
2. ✅ سجّل دخول بالبيانات اللي فوق
3. ✅ روح على "Projects" → اعمل project جديد
4. ✅ روح على "Analysis" → اضغط Run Analysis
5. ✅ روح على "Improvements" → اضغط Generate Suggestions
6. ✅ شوف الاقتراحات! 🎉

---

## ⚙️ إعدادات إضافية (اختياري)

### لو عايز تستخدم AI حقيقي:

فتح الملف: `backend\.env`

ضيف واحد من دول:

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

---

## 🐛 لو حصلت مشكلة

### "Python not found"
- نزّل Python من: python.org
- أثناء التنصيب، اختار "Add to PATH"

### "Node.js not found"
- نزّل Node.js من: nodejs.org
- بعد التنصيب، restart الـ terminal

### "Port already in use"
- شغّل `STOP-APP.bat` الأول
- أو restart الكمبيوتر

### "Dependencies not installed"
- شغّل `SETUP.bat` الأول
- شوف لو في errors في الـ output

---

## 📞 محتاج مساعدة؟

شوف الملفات دي:
- `README_QUICK_START.md` - دليل بالإنجليزي
- `START_QUICK_AR.md` - دليل مفصل بالعربي
- `FIXES_APPLIED.md` - آخر التحديثات
- `SESSION_HANDOFF.md` - وثائق كاملة

---

## 🎉 جاهز!

**دلوقتي:**
1. شغّل `START-APP.bat`
2. استنى 10-15 ثانية
3. المتصفح هيفتح لوحده
4. ابدأ تستخدم البروجيكت!

**استمتع! 🚀**

---

**تاريخ:** 4 نوفمبر 2026  
**الحالة:** ✅ جاهز للاستخدام  
**المكان:** `D:\Projects\PROJECT ORACLE`
