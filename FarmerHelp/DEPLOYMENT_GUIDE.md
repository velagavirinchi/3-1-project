# KrishiMitra AI — Local Demo & APK Rebuild Guide

## 1. Prerequisites
- **Python 3.10+** with `pip install -r backend/requirements.txt`
- **Node.js 18+** with `cd frontend && npm install`
- **MongoDB** running at `mongodb://localhost:27017`
- **Ollama** installed and running with a non-thinking instruct model:
  ```powershell
  ollama pull qwen2.5:3b-instruct-q5_K_M
  ```

## 2. One-Command Startup (Laptop + Mobile)
From `FarmerHelp/`:
```powershell
.\start_local.ps1
```
This checks Ollama, prints your current Ethernet/Wi-Fi IPv4 addresses, and starts:
- Backend API: `http://0.0.0.0:8000` (docs: `/api/docs`)
- Frontend UI: `http://0.0.0.0:5173`

## 3. Windows Firewall (First-Time Only for Mobile Access)
Run **PowerShell as Administrator**:
```powershell
New-NetFirewallRule -DisplayName "KrishiMitra Backend (8000)" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "KrishiMitra Frontend (5173)" -Direction Inbound -LocalPort 5173 -Protocol TCP -Action Allow
```

## 4. Connecting the Existing Android APK
1. Open the **KrishiMitra** app on your phone.
2. Tap **Server Settings** on the top banner (or **Profile → Settings**).
3. Enter your laptop's IPv4 address (from `start_local.ps1`, e.g., Ethernet USB tethering or Wi-Fi IP) and port `8000`.
4. Tap **Save / Test Connection**.

## 5. Rebuilding the Android APK (Optional)
If you want a fresh APK baked with your updated code and IP:
```powershell
cd frontend
# Optional: update the fallback IP in src/contexts/ServerContext.tsx and src/services/api.ts
npm run build
npx cap sync android
cd android
.\gradlew.bat assembleDebug
```
The compiled APK will be generated at:
`frontend/android/app/build/outputs/apk/debug/app-debug.apk`

*(Requires Android Studio / Android SDK + JDK 17+ installed locally.)*

## 6. Docker Compose (Optional Alternative)
```powershell
docker compose up --build
```
Ensure Ollama is running on the host machine (`http://localhost:11434`).
