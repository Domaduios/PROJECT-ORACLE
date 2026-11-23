# 🚀 خطوات تشغيل PROJECT ORACLE على Windows

## 📋 المتطلبات:
- Python 3.10 أو أحدث
- Node.js 18 أو أحدث
- Git (اختياري)

---

## ⚡ الطريقة السريعة (5 دقائق)

### الخطوة 1️⃣: تشغيل Backend

افتح **Command Prompt** واكتب:

```cmd
D:
cd "D:\Projects\PROJECT ORACLE\backend"

python -m venv venv
venv\Scripts\activate

python -m pip install --upgrade pip
pip install -r requirements-windows.txt

copy .env.example .env

alembic upgrade head

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

✅ **Backend شغال دلوقتي على:** http://localhost:8000

---

### الخطوة 2️⃣: تشغيل Frontend

افتح **نافذة Command Prompt جديدة** (السابقة لازم تفضل شغالة):

```cmd
D:
cd "D:\Projects\PROJECT ORACLE\frontend"

npm install

npm run dev
```

✅ **Frontend شغال دلوقتي على:** http://localhost:5173

---

## 🎯 افتح التطبيق

روح على المتصفح واكتب:
```
http://localhost:5173
```

### 🔐 أول استخدام:

1. اضغط **Register** في أول صفحة
2. اعمل حساب جديد (أي email وpassword)
3. سجل دخول
4. ابدأ تستخدم Oracle! 🔮

---

## 🛠️ حل المشاكل الشائعة

### ❌ مشكلة: `python` مش موجود
**الحل:**
```cmd
py -m venv venv
```
أو نزّل Python من: https://www.python.org/downloads/

---

### ❌ مشكلة: `npm` مش موجود
**الحل:**
نزّل Node.js من: https://nodejs.org/

---

### ❌ مشكلة: Port 8000 مستخدم
**الحل:**
غيّر الـ port:
```cmd
uvicorn app.main:app --reload --port 8001
```
وغيّر في Frontend في ملف `.env`:
```
VITE_API_URL=http://localhost:8001
```

---

### ❌ مشكلة: Port 5173 مستخدم
**الحل:**
```cmd
npm run dev -- --port 5174
```

---

## 🔄 إيقاف التطبيق

في كل نافذة Command Prompt اضغط: **Ctrl + C**

---

## 📝 ملاحظات مهمة:

1. **لازم تخلي النافذتين مفتوحين** (Backend + Frontend)
2. Backend لازم يشتغل **الأول** قبل Frontend
3. لو قفلت البرنامج وعايز تشغله تاني:
   ```cmd
   # Backend
   D:
   cd "D:\Projects\PROJECT ORACLE\backend"
   venv\Scripts\activate
   uvicorn app.main:app --reload
   
   # Frontend (نافذة تانية)
   D:
   cd "D:\Projects\PROJECT ORACLE\frontend"
   npm run dev
   ```

---

## 🎨 الميزات المتاحة:

✅ تحليل الكود (Static Analysis)  
✅ رسم بياني للـ Dependencies  
✅ توليد سيناريوهات بالذكاء الاصطناعي  
✅ تشغيل الاختبارات  
✅ تتبع المتطلبات  
✅ Dashboard مع Reports  

---

## 🆘 محتاج مساعدة؟

شوف ملف `README.md` للتفاصيل الكاملة.

**استمتع! 🚀**
