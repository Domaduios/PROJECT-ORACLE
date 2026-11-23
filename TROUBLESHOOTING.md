# 🔧 PROJECT ORACLE - Troubleshooting Guide

## 🚨 Common Issues & Solutions

---

### ❌ Issue 1: "Python not found" or "Node.js not found"

**Problem:** Required software not installed

**Solution:**
1. Install Python 3.9+ from: https://python.org
   - ✅ **Important:** Check "Add Python to PATH" during installation
2. Install Node.js 18+ from: https://nodejs.org
3. Restart your terminal/command prompt
4. Verify installation:
   ```bash
   python --version
   node --version
   ```

---

### ❌ Issue 2: "No module named uvicorn"

**Problem:** Backend dependencies not installed

**Solution:**
1. Run `SETUP.bat` first
2. If still fails, try manual installation:
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

---

### ❌ Issue 3: "Can't reach the Oracle server"

**Problem:** Backend not running or connection issue

**Diagnosis:**
1. Check if Backend window is open and running
2. Look for errors in the Backend terminal
3. Test backend: http://localhost:8000/health

**Solutions:**

**A. Backend not starting:**
```bash
# Check if port 8000 is already in use
netstat -ano | findstr :8000

# Kill the process if needed
taskkill /PID <PID_NUMBER> /F

# Restart backend
cd backend
venv\Scripts\activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**B. CORS issue:**
- Check `backend\.env` has:
  ```
  CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
  ```

**C. Database missing:**
```bash
# Initialize database
INIT_DATABASE.bat
```

---

### ❌ Issue 4: "Port already in use"

**Problem:** Another process using port 8000 or 5173

**Solution:**
```bash
# Stop all services first
STOP-APP.bat

# Or manually kill processes
taskkill /IM python.exe /F
taskkill /IM node.exe /F

# Then restart
START-APP.bat
```

---

### ❌ Issue 5: Frontend loads but shows errors

**Problem:** API endpoints not matching

**Solutions:**

**A. Check VITE_API_BASE_URL:**
- Create/edit `frontend\.env`:
  ```
  VITE_API_BASE_URL=http://localhost:8000
  ```
- Restart frontend after changing .env

**B. Clear browser cache:**
- Press `Ctrl + Shift + Delete`
- Clear cache and cookies
- Reload page (`Ctrl + F5`)

---

### ❌ Issue 6: "Login failed" or "401 Unauthorized"

**Problem:** Database not initialized or wrong credentials

**Solutions:**

**A. Initialize database:**
```bash
INIT_DATABASE.bat
```

**B. Use correct credentials:**
```
Email: admin@oracle.local
Password: admin123
```

**C. Reset admin password:**
```bash
cd backend
venv\Scripts\activate
python init_db.py
```

---

### ❌ Issue 7: Graph not displaying

**Problem:** Analysis not completed or data format issue

**Solutions:**
1. Run Analysis first (Analysis page → "Run Analysis")
2. Wait for analysis to complete (~30 seconds)
3. Then go to Graph page
4. If still not showing, refresh page (`F5`)

---

### ❌ Issue 8: AI Improvements not working

**Problem:** AI provider not configured

**Solutions:**

**A. Use Demo mode (no API key needed):**
1. Go to Settings
2. Select "Demo (offline templates)"
3. Save

**B. Configure real AI provider:**

Edit `backend\.env`:

```env
# Ollama (recommended - free)
OLLAMA_API_KEY=your_key_here
OLLAMA_MODEL=gemma:2b
OLLAMA_BASE_URL=https://api.ollama.com

# Or OpenAI
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini

# Or Anthropic
ANTHROPIC_API_KEY=your_key_here
ANTHROPIC_MODEL=claude-3-5-haiku-latest
```

Restart backend after editing .env

---

### ❌ Issue 9: Test Runner always "Blocked"

**Problem:** Docker not configured

**Solution:**

This is expected behavior. Test runner requires Docker:

1. Install Docker Desktop
2. Edit `backend\.env`:
   ```
   SANDBOX_ENABLED=true
   ```
3. Restart backend

**Note:** Docker is optional - other features work without it

---

### ❌ Issue 10: "Module not found" errors

**Problem:** Incomplete installation

**Solution:**
```bash
# Reinstall everything
cd backend
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
deactivate

cd ../frontend
npm install --force
```

---

## 🔍 Diagnostic Tools

### Run System Check:
```bash
CHECK_EVERYTHING.bat
```
This checks:
- Python installation
- Node.js installation
- Backend structure
- Frontend structure
- Dependencies
- Database

### Test Backend Only:
```bash
TEST_BACKEND.bat
```

### Manual Health Check:
```bash
# Backend health
curl http://localhost:8000/health

# Or open in browser
http://localhost:8000/health
```

---

## 📝 Log Files

Check these for detailed errors:

### Backend Logs:
- Terminal output in Backend window
- Look for:
  - `ERROR` messages
  - `Exception` traces
  - `ModuleNotFoundError`

### Frontend Logs:
- Terminal output in Frontend window
- Browser Console (F12 → Console tab)
- Look for:
  - Network errors (red)
  - Console errors
  - Failed API calls

---

## 🆘 Quick Fixes

### Reset Everything:
```bash
# 1. Stop all services
STOP-APP.bat

# 2. Reinstall dependencies
SETUP.bat

# 3. Initialize database
INIT_DATABASE.bat

# 4. Start application
START-APP.bat
```

### Clean Restart:
```bash
# Stop services
STOP-APP.bat

# Delete and recreate virtual environment
cd backend
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
deactivate

# Delete and reinstall node_modules
cd ../frontend
rmdir /s /q node_modules
npm install

# Restart
cd ..
START-APP.bat
```

---

## 📞 Still Having Issues?

1. **Check system requirements:**
   - Windows 10/11
   - Python 3.9+
   - Node.js 18+
   - 4GB RAM minimum
   - 2GB free disk space

2. **Run diagnostics:**
   ```bash
   CHECK_EVERYTHING.bat
   ```

3. **Check documentation:**
   - `START_GUIDE_AR.md` - Arabic guide
   - `README_QUICK_START.md` - English guide
   - `FIXES_APPLIED.md` - Recent changes

4. **Enable verbose logging:**
   
   Edit `backend\.env`:
   ```
   LOG_LEVEL=DEBUG
   ```
   
   Check terminal for detailed logs

---

## 🎯 Verification Checklist

After fixing issues, verify:

- [ ] `CHECK_EVERYTHING.bat` passes all checks
- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Browser opens to login page
- [ ] Can login with admin@oracle.local
- [ ] Can create a project
- [ ] Can run analysis
- [ ] Graph displays correctly
- [ ] Can generate AI improvements

---

**📅 Last Updated:** November 4, 2026  
**✅ Status:** Comprehensive troubleshooting guide  
**📍 Location:** `D:\Projects\PROJECT ORACLE`
