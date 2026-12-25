import React, { useState, useEffect } from 'react';
import {
  User,
  MapPin,
  Compass,
  Droplets,
  Layers,
  Sprout,
  ShieldCheck,
  Edit3,
  RotateCcw,
  Check,
  Save,
  Server,
  Globe,
  Wifi,
  WifiOff,
  RefreshCw,
  LogOut,
  Sliders
} from 'lucide-react';
import { useFarm } from '../contexts/FarmContext';
import { useLanguage } from '../contexts/LanguageContext';
import { useChat } from '../contexts/ChatContext';
import { useServer } from '../contexts/ServerContext';
import { LanguageCode } from '../types';

export const Profile: React.FC = () => {
  const { farm, setFarm } = useFarm();
  const { language, setLanguage } = useLanguage();
  const { resetFarmScenario } = useChat();
  const {
    serverIp,
    serverPort,
    status,
    latencyMs,
    saveServerConfig,
    testConnection,
    checkStatus
  } = useServer();

  const isTe = language === 'te';

  const [isEditing, setIsEditing] = useState(false);
  const [formData, setFormData] = useState({
    farm_name: farm.farm_name || 'My Farm',
    state: farm.state || 'Telangana',
    district: farm.district || 'Karimnagar',
    soil_type: farm.soil_type || 'Red Chalka Soil',
    farm_size_acres: farm.farm_size_acres || 4,
    irrigation_type: farm.irrigation_type || 'Borewell & Drip Irrigation',
    water_availability: farm.water_availability || 'Moderate',
    season: farm.season || 'Kharif',
    primary_crops: (farm.primary_crops || ['Cotton', 'Red Gram', 'Paddy']).join(', ')
  });
  const [saveSuccess, setSaveSuccess] = useState(false);

  // Server testing states
  const [inputIp, setInputIp] = useState(serverIp);
  const [inputPort, setInputPort] = useState(serverPort);
  const [isTestingServer, setIsTestingServer] = useState(false);
  const [testResult, setTestResult] = useState<{ ok: boolean; latency: number; error?: string } | null>(null);
  const [serverSaveSuccess, setServerSaveSuccess] = useState(false);

  useEffect(() => {
    setInputIp(serverIp);
    setInputPort(serverPort);
  }, [serverIp, serverPort]);

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    await setFarm({
      ...farm,
      farm_name: formData.farm_name,
      state: formData.state,
      district: formData.district,
      soil_type: formData.soil_type,
      farm_size_acres: Number(formData.farm_size_acres),
      irrigation_type: formData.irrigation_type,
      water_availability: formData.water_availability,
      season: formData.season,
      primary_crops: formData.primary_crops.split(',').map(s => s.trim()).filter(Boolean)
    });
    setIsEditing(false);
    setSaveSuccess(true);
    setTimeout(() => setSaveSuccess(false), 3000);
  };

  const handleTestConnection = async () => {
    setIsTestingServer(true);
    setTestResult(null);
    const res = await testConnection(inputIp, inputPort);
    setTestResult(res);
    setIsTestingServer(false);
  };

  const handleSaveServer = async () => {
    const success = await saveServerConfig(inputIp, inputPort);
    if (success) {
      setServerSaveSuccess(true);
      setTimeout(() => setServerSaveSuccess(false), 2500);
    }
  };

  const handleResetScenario = () => {
    resetFarmScenario();
    alert(isTe
      ? 'తాత్కాలిక సెషన్ వ్యవసాయ దృశ్యం క్లియర్ చేయబడింది. మీ శాశ్వత ప్రొఫైల్ భద్రంగా ఉంది.'
      : 'Temporary session scenario cleared. Your confirmed permanent profile is preserved.');
  };

  return (
    <div className="space-y-4 max-w-2xl mx-auto pb-12 animate-in fade-in duration-200">
      
      {/* 1. Farmer Details Hero Card */}
      <section className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-3">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-xl bg-[#EAF5EC] border border-[#218838]/20 flex items-center justify-center text-[#218838] shrink-0">
              <User className="w-6 h-6 stroke-[2]" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <h1 className="text-base sm:text-lg font-extrabold text-[#0D3817]">
                  {farm.farm_name || (isTe ? 'రైతు అధికారిక ప్రొఫైల్' : 'Farmer Profile')}
                </h1>
                <span className="inline-flex items-center gap-0.5 text-[9px] font-bold px-1.5 py-0.2 rounded-full bg-[#EAF5EC] text-[#218838]">
                  <ShieldCheck className="w-2.5 h-2.5" />
                  <span>Verified</span>
                </span>
              </div>
              <p className="text-xs text-[#4B6354] mt-0.5">
                {farm.district || 'Karimnagar'}, {farm.state || 'Telangana'}
              </p>
            </div>
          </div>

          <button
            onClick={() => setIsEditing(!isEditing)}
            className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl bg-[#218838] hover:bg-[#1e7e34] text-white font-bold text-xs transition shadow-xs shrink-0"
          >
            <Edit3 className="w-3.5 h-3.5" />
            <span>{isEditing ? (isTe ? 'రద్దు' : 'Cancel') : (isTe ? 'సవరించు' : 'Edit')}</span>
          </button>
        </div>

        {saveSuccess && (
          <div className="p-2.5 rounded-xl bg-[#EAF5EC] border border-[#218838]/20 text-xs font-bold text-[#218838] flex items-center gap-2">
            <Check className="w-4 h-4 shrink-0" />
            <span>{isTe ? 'ప్రొఫైల్ విజయవంతంగా సేవ్ చేయబడింది!' : 'Profile saved and synchronized with MongoDB!'}</span>
          </div>
        )}
      </section>

      {/* 2. Farm Parameters or Edit Form */}
      {isEditing ? (
        <form onSubmit={handleSaveProfile} className="bg-white rounded-2xl border border-[#E2ECE6] p-4 sm:p-5 space-y-3 shadow-xs">
          <h2 className="font-extrabold text-xs uppercase tracking-wider text-[#0D3817] pb-1 border-b border-[#F0F5F2]">
            {isTe ? 'వ్యవసాయ వివరాలను సవరించండి' : 'Update Farm Parameters'}
          </h2>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            <div>
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'పొలం పేరు' : 'Farm Name'}</label>
              <input
                type="text"
                value={formData.farm_name}
                onChange={e => setFormData({ ...formData, farm_name: e.target.value })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'జిల్లా' : 'District'}</label>
              <input
                type="text"
                value={formData.district}
                onChange={e => setFormData({ ...formData, district: e.target.value })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'రాష్ట్రం' : 'State'}</label>
              <input
                type="text"
                value={formData.state}
                onChange={e => setFormData({ ...formData, state: e.target.value })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'నేల రకం' : 'Soil Type'}</label>
              <input
                type="text"
                value={formData.soil_type}
                onChange={e => setFormData({ ...formData, soil_type: e.target.value })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'విస్తీర్ణం (ఎకరాలు)' : 'Farm Size (Acres)'}</label>
              <input
                type="number"
                step="0.5"
                value={formData.farm_size_acres}
                onChange={e => setFormData({ ...formData, farm_size_acres: Number(e.target.value) })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>

            <div>
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'నీటి వసతి' : 'Irrigation Type'}</label>
              <input
                type="text"
                value={formData.irrigation_type}
                onChange={e => setFormData({ ...formData, irrigation_type: e.target.value })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>

            <div className="sm:col-span-2">
              <label className="block font-bold text-[#0D3817] mb-1">{isTe ? 'ప్రధాన పంటలు' : 'Primary Crops (comma separated)'}</label>
              <input
                type="text"
                value={formData.primary_crops}
                onChange={e => setFormData({ ...formData, primary_crops: e.target.value })}
                className="w-full p-2.5 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] font-medium focus:ring-2 focus:ring-[#218838] outline-none"
              />
            </div>
          </div>

          <div className="pt-2 flex justify-end gap-2">
            <button
              type="button"
              onClick={() => setIsEditing(false)}
              className="px-3.5 py-2 rounded-xl border border-[#E2ECE6] text-[#4B6354] font-bold text-xs hover:bg-[#F7FAF7]"
            >
              {isTe ? 'రద్దు చేయి' : 'Cancel'}
            </button>
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#218838] text-white font-bold text-xs hover:bg-[#1e7e34] shadow-xs"
            >
              <Save className="w-3.5 h-3.5" />
              <span>{isTe ? 'సేవ్ చేయండి' : 'Save Changes'}</span>
            </button>
          </div>
        </form>
      ) : (
        <div className="grid grid-cols-2 gap-2.5">
          <div className="bg-white rounded-2xl border border-[#E2ECE6] p-3.5 space-y-1 shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
            <div className="flex items-center gap-1.5 text-xs font-bold text-[#4B6354]">
              <MapPin className="w-3.5 h-3.5 text-[#218838]" />
              <span>{isTe ? 'ప్రాంతం' : 'Location'}</span>
            </div>
            <p className="text-xs sm:text-sm font-extrabold text-[#0D3817]">
              {farm.district || 'Karimnagar'}, {farm.state || 'Telangana'}
            </p>
          </div>

          <div className="bg-white rounded-2xl border border-[#E2ECE6] p-3.5 space-y-1 shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
            <div className="flex items-center gap-1.5 text-xs font-bold text-[#4B6354]">
              <Compass className="w-3.5 h-3.5 text-amber-600" />
              <span>{isTe ? 'నేల రకం' : 'Soil Classification'}</span>
            </div>
            <p className="text-xs sm:text-sm font-extrabold text-[#0D3817] truncate">
              {farm.soil_type || 'Red Chalka Soil'}
            </p>
          </div>

          <div className="bg-white rounded-2xl border border-[#E2ECE6] p-3.5 space-y-1 shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
            <div className="flex items-center gap-1.5 text-xs font-bold text-[#4B6354]">
              <Layers className="w-3.5 h-3.5 text-emerald-600" />
              <span>{isTe ? 'విస్తీర్ణం' : 'Land Size'}</span>
            </div>
            <p className="text-xs sm:text-sm font-extrabold text-[#0D3817]">
              {farm.farm_size_acres || 4.0} {isTe ? 'ఎకరాలు' : 'Acres'}
            </p>
          </div>

          <div className="bg-white rounded-2xl border border-[#E2ECE6] p-3.5 space-y-1 shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
            <div className="flex items-center gap-1.5 text-xs font-bold text-[#4B6354]">
              <Droplets className="w-3.5 h-3.5 text-sky-600" />
              <span>{isTe ? 'నీటి వసతి' : 'Irrigation'}</span>
            </div>
            <p className="text-xs sm:text-sm font-extrabold text-[#0D3817] truncate">
              {farm.irrigation_type || 'Borewell & Drip'}
            </p>
          </div>

          <div className="col-span-2 bg-white rounded-2xl border border-[#E2ECE6] p-3.5 space-y-1 shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
            <div className="flex items-center gap-1.5 text-xs font-bold text-[#4B6354]">
              <Sprout className="w-3.5 h-3.5 text-teal-600" />
              <span>{isTe ? 'ప్రధాన పంటలు' : 'Primary Crops'}</span>
            </div>
            <div className="flex flex-wrap gap-1.5 pt-0.5">
              {(farm.primary_crops || ['Cotton', 'Red Gram', 'Paddy']).map((c, idx) => (
                <span key={idx} className="px-2.5 py-0.5 rounded-full bg-[#EAF5EC] text-[#218838] font-bold text-[11px] border border-[#218838]/20">
                  {c}
                </span>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* 3. Language Preference Section */}
      <section className="bg-white rounded-2xl p-4 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-2.5">
        <div className="flex items-center gap-2">
          <Globe className="w-4 h-4 text-[#218838]" />
          <h2 className="text-xs sm:text-sm font-extrabold text-[#0D3817]">
            {isTe ? 'భాష ఎంపిక' : 'Language Preference'}
          </h2>
        </div>

        <div className="grid grid-cols-3 gap-2">
          {[
            { code: 'en' as LanguageCode, label: 'English', sub: 'English' },
            { code: 'te' as LanguageCode, label: 'తెలుగు', sub: 'Telugu' },
            { code: 'hi' as LanguageCode, label: 'हिंदी', sub: 'Hindi' },
          ].map((lang) => {
            const isSelected = language === lang.code;
            return (
              <button
                key={lang.code}
                onClick={() => setLanguage(lang.code)}
                className={`p-2.5 rounded-xl border text-center transition ${
                  isSelected
                    ? 'border-[#218838] bg-[#EAF5EC] text-[#218838] font-bold'
                    : 'border-[#E2ECE6] bg-[#F7FAF7] text-[#0D3817] hover:bg-white'
                }`}
              >
                <span className="text-xs block font-bold">{lang.label}</span>
                <span className="text-[10px] text-[#4B6354]">{lang.sub}</span>
              </button>
            );
          })}
        </div>
      </section>

      {/* 4. Laptop Backend Server Configuration & Latency Test */}
      <section className="bg-white rounded-2xl p-4 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Server className="w-4 h-4 text-[#218838]" />
            <h2 className="text-xs sm:text-sm font-extrabold text-[#0D3817]">
              {isTe ? 'ల్యాప్‌టాప్ సర్వర్ కనెక్టివిటీ' : 'Laptop Backend Server (Wi-Fi)'}
            </h2>
          </div>
          <span className={`inline-flex items-center gap-1 text-[10px] font-bold px-2 py-0.5 rounded-full ${
            status === 'connected' ? 'bg-[#EAF5EC] text-[#218838]' : 'bg-amber-100 text-amber-800'
          }`}>
            <span className={`w-1.5 h-1.5 rounded-full ${status === 'connected' ? 'bg-[#218838] animate-pulse' : 'bg-amber-500'}`} />
            <span>{status === 'connected' ? `Online (${latencyMs ?? 0}ms)` : 'Offline'}</span>
          </span>
        </div>

        <p className="text-[11px] text-[#4B6354]">
          {isTe
            ? 'మీ మొబైల్ మరియు ల్యాప్‌టాప్ ఒకే వైఫై నెట్‌వర్క్‌లో ఉండాలి.'
            : 'Phone and laptop must be connected to the same Wi-Fi router or hotspot.'}
        </p>

        <div className="grid grid-cols-3 gap-2 text-xs">
          <div className="col-span-2">
            <label className="block text-[11px] font-bold text-[#0D3817] mb-1">
              Laptop Wi-Fi IPv4
            </label>
            <input
              type="text"
              value={inputIp}
              onChange={(e) => setInputIp(e.target.value.trim())}
              placeholder="e.g. 10.186.136.151"
              className="w-full p-2 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-xs font-mono text-[#0D3817] focus:ring-2 focus:ring-[#218838] outline-none"
            />
          </div>

          <div>
            <label className="block text-[11px] font-bold text-[#0D3817] mb-1">
              Port
            </label>
            <input
              type="text"
              value={inputPort}
              onChange={(e) => setInputPort(e.target.value.trim())}
              placeholder="8000"
              className="w-full p-2 rounded-xl border border-[#E2ECE6] bg-[#F7FAF7] text-xs font-mono text-[#0D3817] focus:ring-2 focus:ring-[#218838] outline-none"
            />
          </div>
        </div>

        {/* Test Result Pill */}
        {testResult && (
          <div className={`p-2.5 rounded-xl border text-xs font-bold flex items-center gap-2 ${
            testResult.ok ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-rose-50 border-rose-200 text-rose-800'
          }`}>
            {testResult.ok ? <Wifi className="w-4 h-4 text-emerald-600" /> : <WifiOff className="w-4 h-4 text-rose-600" />}
            <span>
              {testResult.ok
                ? `Connection Successful! Latency: ${testResult.latency}ms`
                : `Connection Failed: ${testResult.error || 'Server unreachable'}`}
            </span>
          </div>
        )}

        {serverSaveSuccess && (
          <div className="p-2.5 rounded-xl bg-emerald-50 border border-emerald-200 text-xs font-bold text-emerald-800 flex items-center gap-2">
            <Check className="w-4 h-4 text-emerald-600" />
            <span>Server configuration saved successfully!</span>
          </div>
        )}

        <div className="flex items-center gap-2 pt-1">
          <button
            type="button"
            onClick={handleTestConnection}
            disabled={isTestingServer}
            className="flex-1 py-2 px-3 rounded-xl bg-[#F4F9F4] hover:bg-[#EAF5EC] border border-[#E2ECE6] text-[#0D3817] font-bold text-xs transition flex items-center justify-center gap-1.5"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isTestingServer ? 'animate-spin' : ''}`} />
            <span>{isTestingServer ? 'Testing...' : 'Test Connection'}</span>
          </button>

          <button
            type="button"
            onClick={handleSaveServer}
            className="flex-1 py-2 px-3 rounded-xl bg-[#218838] hover:bg-[#1e7e34] text-white font-bold text-xs transition shadow-xs flex items-center justify-center gap-1.5"
          >
            <Save className="w-3.5 h-3.5" />
            <span>Save Server</span>
          </button>
        </div>
      </section>

      {/* 5. App Settings & Maintenance */}
      <section className="bg-white rounded-2xl p-4 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-2">
        <h2 className="text-xs sm:text-sm font-extrabold text-[#0D3817]">
          {isTe ? 'యాప్ సమాచారం' : 'App Settings & Status'}
        </h2>

        <div className="divide-y divide-[#F0F5F2] text-xs">
          <div className="py-2 flex items-center justify-between">
            <span className="text-[#4B6354]">App Version</span>
            <span className="font-bold text-[#0D3817]">v1.0.0 (Capacitor Native Android)</span>
          </div>
          <div className="py-2 flex items-center justify-between">
            <span className="text-[#4B6354]">Local AI Model</span>
            <span className="font-bold text-[#0D3817]">Ollama Qwen 3.5 9B</span>
          </div>
          <div className="py-2 flex items-center justify-between">
            <span className="text-[#4B6354]">Persistent Database</span>
            <span className="font-bold text-[#0D3817]">MongoDB Local</span>
          </div>
        </div>

        <div className="pt-2">
          <button
            type="button"
            onClick={handleResetScenario}
            className="w-full py-2 px-3 rounded-xl bg-amber-50 hover:bg-amber-100 border border-amber-200 text-amber-800 font-bold text-xs transition flex items-center justify-center gap-1.5"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>{isTe ? 'తాత్కాలిక దృశ్యం రీసెట్' : 'Reset Temporary Session Scenario'}</span>
          </button>
        </div>
      </section>

    </div>
  );
};
