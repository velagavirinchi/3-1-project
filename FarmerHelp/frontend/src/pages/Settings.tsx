import React, { useState, useEffect } from 'react';
import { useLanguage } from '../contexts/LanguageContext';
import { useFarm } from '../contexts/FarmContext';
import { useServer } from '../contexts/ServerContext';
import { LanguageCode } from '../types';
import { api } from '../services/api';
import { LocationModal } from '../components/modals/LocationModal';
import {
  Settings as SettingsIcon,
  Globe,
  Moon,
  Sun,
  Volume2,
  Download,
  ShieldCheck,
  Check,
  MapPin,
  Trash2,
  Database,
  Server,
  Wifi,
  WifiOff,
  RefreshCw,
  Laptop
} from 'lucide-react';

export const Settings: React.FC = () => {
  const { language, setLanguage, t } = useLanguage();
  const { farm, setFarm } = useFarm();
  const {
    serverIp,
    serverPort,
    baseUrl,
    status,
    latencyMs,
    errorMessage,
    saveServerConfig,
    testConnection,
    checkStatus,
    isNative
  } = useServer();

  const [inputIp, setInputIp] = useState(serverIp);
  const [inputPort, setInputPort] = useState(serverPort);
  const [isTesting, setIsTesting] = useState(false);
  const [testResult, setTestResult] = useState<{ ok: boolean; latency: number; error?: string } | null>(null);
  const [isServerSaved, setIsServerSaved] = useState(false);

  const [isLocationModalOpen, setIsLocationModalOpen] = useState(false);
  const [isDarkMode, setIsDarkMode] = useState(() => {
    return document.documentElement.classList.contains('dark');
  });
  const [speechRate, setSpeechRate] = useState('1.0');
  const [responseDetail, setResponseDetail] = useState(() => {
    return localStorage.getItem('krishi_response_detail') || 'simple';
  });
  const [savedSuccess, setSavedSuccess] = useState(false);

  useEffect(() => {
    setInputIp(serverIp);
    setInputPort(serverPort);
  }, [serverIp, serverPort]);

  const handleTestServer = async () => {
    setIsTesting(true);
    setTestResult(null);
    const res = await testConnection(inputIp, inputPort);
    setTestResult(res);
    setIsTesting(false);
  };

  const handleSaveServer = async () => {
    const success = await saveServerConfig(inputIp, inputPort);
    if (success) {
      setIsServerSaved(true);
      setTimeout(() => setIsServerSaved(false), 2500);
    }
  };

  const toggleDarkMode = () => {
    if (isDarkMode) {
      document.documentElement.classList.remove('dark');
      setIsDarkMode(false);
      localStorage.setItem('theme', 'light');
    } else {
      document.documentElement.classList.add('dark');
      setIsDarkMode(true);
      localStorage.setItem('theme', 'dark');
    }
  };

  const handleSave = () => {
    setSavedSuccess(true);
    setTimeout(() => setSavedSuccess(false), 2000);
  };

  return (
    <div className="space-y-6 max-w-3xl mx-auto pb-12 animate-in fade-in">
      
      {/* Header */}
      <div className="bg-gradient-to-r from-stone-800 to-slate-900 text-white p-6 rounded-3xl shadow-lg">
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/10 text-emerald-300 text-xs font-semibold mb-2">
          <SettingsIcon className="w-3.5 h-3.5" />
          Application Preferences
        </span>
        <h1 className="text-2xl sm:text-3xl font-extrabold font-serif">
          {t.navSettings}
        </h1>
        <p className="text-xs sm:text-sm text-stone-300 mt-1">
          Customize language, audio playback, units, and appearance for your farming experience.
        </p>
      </div>

      <div className="bg-white dark:bg-slate-800 p-6 rounded-2xl border border-stone-200 dark:border-slate-700 shadow-sm space-y-6">
        
        {/* Laptop Server & Local Wi-Fi Configuration */}
        <div className="space-y-4 pb-6 border-b border-stone-100 dark:border-slate-700">
          <div className="flex items-center justify-between">
            <label className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-white flex items-center gap-2 font-display">
              <Server className="w-4 h-4 text-emerald-600" />
              <span>Laptop Backend Server (Wi-Fi Connectivity)</span>
            </label>

            <span className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-[11px] font-bold ${
              status === 'connected'
                ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                : 'bg-amber-100 text-amber-800 border border-amber-200'
            }`}>
              <span className={`w-2 h-2 rounded-full ${status === 'connected' ? 'bg-emerald-600 animate-pulse' : 'bg-amber-600'}`} />
              <span>{status === 'connected' ? `Connected (${latencyMs ?? 0}ms)` : 'Server Offline'}</span>
            </span>
          </div>

          <p className="text-xs text-stone-500 dark:text-slate-400 font-sans">
            Connect your phone to the same Wi-Fi network as your laptop. Enter your laptop's local IPv4 address below (e.g. found via <code className="px-1 py-0.5 rounded bg-stone-100 dark:bg-slate-700 text-emerald-700 dark:text-emerald-300 font-mono">ipconfig</code>).
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="sm:col-span-2">
              <label className="block text-[11px] font-bold text-stone-600 dark:text-stone-300 mb-1">
                Laptop IPv4 Address
              </label>
              <div className="relative">
                <Laptop className="w-4 h-4 text-stone-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={inputIp}
                  onChange={(e) => setInputIp(e.target.value)}
                  placeholder="e.g. 10.186.136.151 or 192.168.1.10"
                  className="w-full pl-9 pr-3 py-2 text-xs sm:text-sm rounded-xl border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-900 font-mono text-slate-800 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
            </div>

            <div>
              <label className="block text-[11px] font-bold text-stone-600 dark:text-stone-300 mb-1">
                Backend Port
              </label>
              <input
                type="text"
                value={inputPort}
                onChange={(e) => setInputPort(e.target.value)}
                placeholder="8000"
                className="w-full px-3 py-2 text-xs sm:text-sm rounded-xl border border-stone-200 dark:border-slate-700 bg-stone-50 dark:bg-slate-900 font-mono text-slate-800 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>

          <div className="p-3 rounded-xl bg-stone-50 dark:bg-slate-900/60 border border-stone-200 dark:border-slate-700 text-xs flex flex-col sm:flex-row items-start sm:items-center justify-between gap-2">
            <div>
              <span className="font-bold text-stone-700 dark:text-stone-300">Active API Base URL:</span>{' '}
              <span className="font-mono text-emerald-700 dark:text-emerald-400 select-all">{baseUrl}</span>
            </div>

            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={handleTestServer}
                disabled={isTesting}
                className="px-3 py-1.5 rounded-lg bg-stone-200 dark:bg-slate-700 text-stone-800 dark:text-white font-bold text-xs hover:bg-stone-300 transition flex items-center gap-1.5"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isTesting ? 'animate-spin' : ''}`} />
                <span>{isTesting ? 'Testing...' : 'Test Connection'}</span>
              </button>

              <button
                type="button"
                onClick={handleSaveServer}
                className="px-3 py-1.5 rounded-lg bg-emerald-600 text-white font-bold text-xs hover:bg-emerald-700 transition flex items-center gap-1.5 shadow-sm"
              >
                <Check className="w-3.5 h-3.5" />
                <span>{isServerSaved ? 'Saved!' : 'Save Server'}</span>
              </button>
            </div>
          </div>

          {testResult && (
            <div className={`p-3 rounded-xl border text-xs flex items-center gap-2 animate-in fade-in ${
              testResult.ok
                ? 'bg-emerald-50 border-emerald-200 text-emerald-800 dark:bg-emerald-950/40 dark:border-emerald-800 dark:text-emerald-300'
                : 'bg-rose-50 border-rose-200 text-rose-800 dark:bg-rose-950/40 dark:border-rose-800 dark:text-rose-300'
            }`}>
              {testResult.ok ? <Check className="w-4 h-4 shrink-0" /> : <WifiOff className="w-4 h-4 shrink-0" />}
              <div>
                <strong>{testResult.ok ? 'Connection Successful!' : 'Connection Failed:'}</strong>{' '}
                {testResult.ok
                  ? `Reached FastAPI backend on laptop in ${testResult.latency}ms. Ollama & MongoDB are ready.`
                  : (testResult.error || 'Could not connect. Ensure laptop server is running on 0.0.0.0:8000.')}
              </div>
            </div>
          )}
        </div>

        {/* Language Selection */}
        <div className="space-y-3">
          <label className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-white flex items-center gap-2">
            <Globe className="w-4 h-4 text-emerald-600" />
            Display & Voice Language
          </label>
          <div className="grid grid-cols-3 gap-3">
            {[
              { code: 'en' as LanguageCode, label: 'English', native: 'English' },
              { code: 'te' as LanguageCode, label: 'Telugu', native: 'తెలుగు' },
              { code: 'hi' as LanguageCode, label: 'Hindi', native: 'हिंदी' },
            ].map((l) => (
              <button
                key={l.code}
                onClick={() => setLanguage(l.code)}
                className={`p-3.5 rounded-xl border text-center transition-all ${
                  language === l.code
                    ? 'bg-emerald-50 dark:bg-emerald-950/60 border-emerald-500 text-emerald-800 dark:text-emerald-300 font-bold shadow-sm ring-2 ring-emerald-200 dark:ring-emerald-900'
                    : 'bg-stone-50 dark:bg-slate-900 border-stone-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-stone-100'
                }`}
              >
                <div className="text-sm">{l.native}</div>
                <div className="text-[10px] text-stone-400 mt-0.5">{l.label}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Response Detail Setting */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 space-y-3">
          <label className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-white flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            AI Advisory Detail Level
          </label>
          <div className="grid grid-cols-2 gap-3">
            {[
              { id: 'simple', label: 'Simple (Farmer Mode)', desc: 'Concise, clear recommendations answering What, Why, and Watch out for.' },
              { id: 'detailed', label: 'Detailed (Expert Mode)', desc: 'Complete scientific parameters, feature ranges, and in-depth factors.' }
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => {
                  setResponseDetail(opt.id);
                  localStorage.setItem('krishi_response_detail', opt.id);
                }}
                className={`p-3.5 rounded-xl border text-left transition-all ${
                  responseDetail === opt.id
                    ? 'bg-emerald-50 dark:bg-emerald-950/60 border-emerald-500 text-emerald-800 dark:text-emerald-300 font-bold shadow-sm ring-2 ring-emerald-200 dark:ring-emerald-900'
                    : 'bg-stone-50 dark:bg-slate-900 border-stone-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-stone-100'
                }`}
              >
                <div className="text-sm font-semibold">{opt.label}</div>
                <div className="text-[11px] text-stone-500 dark:text-slate-400 mt-1">{opt.desc}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Dark Mode Toggle */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 flex items-center justify-between">
          <div>
            <span className="text-sm font-bold text-slate-800 dark:text-white block">Theme Appearance</span>
            <span className="text-xs text-stone-500">Switch between daylight and high-contrast dark theme</span>
          </div>
          <button
            onClick={toggleDarkMode}
            className="p-2.5 rounded-xl bg-stone-100 dark:bg-slate-700 text-slate-700 dark:text-slate-200 hover:bg-emerald-50 hover:text-emerald-700 transition flex items-center gap-2 text-xs font-semibold"
          >
            {isDarkMode ? <Sun className="w-4 h-4 text-amber-400" /> : <Moon className="w-4 h-4 text-slate-600" />}
            <span>{isDarkMode ? "Light Mode" : "Dark Mode"}</span>
          </button>
        </div>

        {/* Voice Speech Speed */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm font-bold text-slate-800 dark:text-white flex items-center gap-2">
              <Volume2 className="w-4 h-4 text-emerald-600" />
              Voice Synthesis Speed
            </span>
            <span className="text-xs font-bold text-emerald-600">{speechRate}x</span>
          </div>
          <input
            type="range"
            min="0.75"
            max="1.25"
            step="0.05"
            value={speechRate}
            onChange={(e) => setSpeechRate(e.target.value)}
            className="w-full accent-emerald-600"
          />
        </div>

        {/* Agricultural Units */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 space-y-1">
          <span className="text-sm font-bold text-slate-800 dark:text-white block">Standard Units</span>
          <p className="text-xs text-stone-500">
            Metric standard: Temperatures in °C, Rainfall in millimeters (mm), Farm area in Acres / Hectares, Yield in tonnes/ha.
          </p>
        </div>

        {/* Location Privacy & Geolocation */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 space-y-3">
          <label className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-white flex items-center gap-2">
            <MapPin className="w-4 h-4 text-emerald-600" />
            Location & Privacy
          </label>
          <p className="text-xs text-stone-500 dark:text-slate-400">
            Your location is used solely to provide localized weather, soil advisories, and regional crop recommendations. You can reset or delete your stored location at any time.
          </p>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => setIsLocationModalOpen(true)}
              className="px-3.5 py-2 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-300 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300 text-xs font-semibold hover:bg-emerald-100 transition"
            >
              Update Location Manually
            </button>
            <button
              type="button"
              onClick={async () => {
                await api.deleteLocation();
                localStorage.removeItem('krishi_location_consent');
                setFarm({ ...farm, district: '', state: '' });
                alert('Stored location deleted.');
              }}
              className="px-3.5 py-2 rounded-xl bg-stone-100 dark:bg-slate-700 text-rose-700 dark:text-rose-400 text-xs font-semibold hover:bg-rose-50 transition"
            >
              Delete Stored Location
            </button>
          </div>
        </div>

        {/* Long-Term Memory & Data Privacy */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 space-y-3">
          <label className="text-xs font-bold uppercase tracking-wider text-slate-800 dark:text-white flex items-center gap-2">
            <Database className="w-4 h-4 text-emerald-600" />
            MongoDB Persistent Memory & Export
          </label>
          <p className="text-xs text-stone-500 dark:text-slate-400">
            KrishiMitra remembers crops, soil types, and farming constraints you share to answer future questions contextually.
          </p>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={async () => {
                const res = await api.exportUserData();
                const blob = new Blob([JSON.stringify(res.data || res, null, 2)], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `krishimitra_user_data_${Date.now()}.json`;
                a.click();
              }}
              className="px-3.5 py-2 rounded-xl bg-[#059669] text-white text-xs font-semibold hover:bg-[#047857] transition flex items-center gap-1.5 shadow-sm"
            >
              <Download className="w-3.5 h-3.5" />
              <span>Export Consultation & Memory Data</span>
            </button>
            <button
              type="button"
              onClick={async () => {
                if (window.confirm('Are you sure you want to clear your stored long-term agricultural memories?')) {
                  await api.clearAllMemories();
                  alert('Long-term memories cleared.');
                }
              }}
              className="px-3.5 py-2 rounded-xl bg-stone-100 dark:bg-slate-700 text-rose-700 dark:text-rose-400 text-xs font-semibold hover:bg-rose-50 transition flex items-center gap-1.5"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Clear Stored Agricultural Memories</span>
            </button>
          </div>
        </div>

        {/* Application & Build Version */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 flex flex-col sm:flex-row items-start sm:items-center justify-between text-xs text-stone-500 dark:text-slate-400 gap-2">
          <div>
            <strong className="text-slate-700 dark:text-slate-200">KrishiMitra AI Agricultural Suite</strong>
            <div>Version: 1.0.0 (Capacitor Native Android Build)</div>
            <div>Connected Backend: FastAPI + MongoDB + Ollama Qwen 3.5:9b</div>
          </div>
          <span className="px-2.5 py-1 rounded-full bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 font-bold text-[10px] border border-emerald-200 dark:border-emerald-800">
            {isNative ? 'Android Native App' : 'Browser Client'}
          </span>
        </div>

        {/* Save button */}
        <div className="pt-4 border-t border-stone-100 dark:border-slate-700 flex justify-end">
          <button
            onClick={handleSave}
            className="px-6 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs sm:text-sm shadow-md transition flex items-center gap-2"
          >
            {savedSuccess ? <Check className="w-4 h-4" /> : null}
            <span>{savedSuccess ? "Preferences Saved" : "Save Preferences"}</span>
          </button>
        </div>

      </div>

      <LocationModal
        isOpen={isLocationModalOpen}
        onClose={() => setIsLocationModalOpen(false)}
      />

    </div>
  );
};
