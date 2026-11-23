# 🚀 PROJECT ORACLE - Quick Start Guide

## 🎯 First Time Setup

1. **Double-click:** `SETUP.bat`
   - This will install all dependencies (Backend + Frontend)
   - Takes 5-10 minutes

## ▶️ Start Application

**Option 1: Auto-start Everything (Recommended)**
- **Double-click:** `START-APP.bat`
- This will:
  - ✅ Start Backend server
  - ✅ Start Frontend server
  - ✅ Open browser automatically
  - ✅ Display login info

**Option 2: Manual Start**
- Backend only: Run `backend\START-BACKEND.bat`
- Frontend only: Run `frontend\START-FRONTEND.bat`

## 🛑 Stop Application

**Option 1: Auto-stop Everything**
- **Double-click:** `STOP-APP.bat`
- Kills all Backend and Frontend processes

**Option 2: Manual Stop**
- Close the Backend window
- Close the Frontend window
- Or press `CTRL+C` in each window

## 🌐 Access Application

After running `START-APP.bat`:
- **Frontend:** http://localhost:5173
- **Backend:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

**Default Login:**
- Email: `admin@oracle.local`
- Password: `admin123`

## 📁 Files Overview

```
PROJECT ORACLE/
├── START-APP.bat           ← Main launcher (runs everything)
├── STOP-APP.bat            ← Stop all services
├── SETUP.bat               ← First-time dependency install
├── backend/
│   └── START-BACKEND.bat   ← Backend only
└── frontend/
    └── START-FRONTEND.bat  ← Frontend only
```

## ⚙️ Configuration

### AI Provider Setup (Optional)

Edit `backend\.env`:

```env
# Choose one:
OLLAMA_API_KEY=your_key_here
OLLAMA_MODEL=gemma:2b

# Or
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini

# Or
ANTHROPIC_API_KEY=your_key_here
ANTHROPIC_MODEL=claude-3-5-haiku-latest
```

### Enable Test Runner (Optional)

Requires Docker:
```env
SANDBOX_ENABLED=true
```

## 🎯 Quick Test

After starting:
1. ✅ Open: http://localhost:5173
2. ✅ Login with default credentials
3. ✅ Go to "Projects" → Create new project
4. ✅ Go to "Analysis" → Run Analysis
5. ✅ Go to "Improvements" → Generate Suggestions (NEW!)

## 🐛 Troubleshooting

### "Python not found"
- Install Python 3.9+ from python.org
- Add to PATH during installation

### "Node.js not found"
- Install Node.js 18+ from nodejs.org
- Restart terminal after installation

### Port already in use
- Run `STOP-APP.bat` first
- Or change ports in code

### Dependencies not installed
- Run `SETUP.bat` first
- Check for errors in the output

## 📞 Need Help?

Check these files:
- `FIXES_APPLIED.md` - Recent changes
- `START_QUICK_AR.md` - Arabic guide
- `SESSION_HANDOFF.md` - Full documentation

---

**🎉 Enjoy PROJECT ORACLE!**
