import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sparkles,
  Sprout,
  Compass,
  Bug,
  Droplets,
  CloudSun,
  TrendingUp,
  MapPin,
  Mic,
  ArrowRight,
  History,
  Thermometer,
  Wind,
  ShieldCheck,
  ChevronRight,
  User
} from 'lucide-react';
import { useLanguage } from '../contexts/LanguageContext';
import { useFarm } from '../contexts/FarmContext';
import { useServer } from '../contexts/ServerContext';
import { useChat } from '../contexts/ChatContext';

export const Home: React.FC = () => {
  const { language } = useLanguage();
  const { farm } = useFarm();
  const { status, latencyMs } = useServer();
  const { sessions, sendMessage } = useChat();
  const navigate = useNavigate();
  const [chatPrompt, setChatPrompt] = useState('');

  const isTe = language === 'te';

  const handleAsk = (e: React.FormEvent) => {
    e.preventDefault();
    if (chatPrompt.trim()) {
      navigate(`/chat?q=${encodeURIComponent(chatPrompt)}`);
    } else {
      navigate('/chat');
    }
  };

  const farmerName = farm.farm_name || (isTe ? 'రైతు మిత్రుడు' : 'Farmer');

  const shortcuts = [
    {
      title: isTe ? 'పంట సిఫార్సు' : 'Crop Advisory',
      desc: isTe ? 'మీ నేలకు అనువైన పంటలు' : 'Best crops for your soil',
      icon: Sprout,
      color: 'bg-emerald-50 text-[#218838] border-emerald-100',
      route: '/recommend'
    },
    {
      title: isTe ? 'నేల ఆరోగ్యం' : 'Soil Health',
      desc: isTe ? 'pH & N-P-K పోషకాలు' : 'NPK & pH testing balance',
      icon: Compass,
      color: 'bg-amber-50 text-amber-700 border-amber-100',
      route: '/soil'
    },
    {
      title: isTe ? 'తెగుళ్ళ నివారణ' : 'Pest Diagnostics',
      desc: isTe ? 'వ్యాధుల గుర్తింపు & IPM' : 'Leaf diagnosis & IPM care',
      icon: Bug,
      color: 'bg-rose-50 text-rose-700 border-rose-100',
      route: '/chat?q=How can I diagnose pests and yellow leaves in my crop with biological IPM treatments?'
    },
    {
      title: isTe ? 'సాగునీటి ప్రణాళిక' : 'Irrigation Planning',
      desc: isTe ? 'బిందు సేద్యం షెడ్యూల్' : 'Drip scheduling & Kc water',
      icon: Droplets,
      color: 'bg-cyan-50 text-cyan-700 border-cyan-100',
      route: '/chat?q=What is the recommended irrigation schedule and drip water requirement for my farm?'
    },
    {
      title: isTe ? 'మార్కెట్ ధరలు' : 'Mandi Prices',
      desc: isTe ? 'తాజా వ్యవసాయ ధరలు' : 'Live modal prices & MSP',
      icon: TrendingUp,
      color: 'bg-purple-50 text-purple-700 border-purple-100',
      route: '/market'
    },
    {
      title: isTe ? 'వాతావరణ రాడార్' : 'Weather Radar',
      desc: isTe ? 'వర్ష సూచన & స్ప్రే గంటలు' : 'Rain telemetry & spray hours',
      icon: CloudSun,
      color: 'bg-sky-50 text-sky-700 border-sky-100',
      route: '/weather'
    }
  ];

  const quickQuestions = [
    isTe ? 'పత్తిలో గులాబీ రంగు పురుగు నివారణ ఏమిటి?' : 'Pink bollworm control in cotton',
    isTe ? 'వరిలో ఎరువుల మోతాదు ఎంత?' : 'Optimal NPK fertilizer for paddy',
    isTe ? 'నేటి వర్షపాతంలో పురుగుమందు స్ప్రే చేయవచ్చా?' : 'Can I spray pesticides in today\'s weather?'
  ];

  return (
    <div className="space-y-4 max-w-2xl mx-auto pb-12 animate-in fade-in duration-200">
      
      {/* 1. Farmer Welcome & Profile Greeting Card */}
      <section className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-xl bg-[#EAF5EC] border border-[#218838]/20 flex items-center justify-center text-[#218838] shrink-0">
              <User className="w-6 h-6 stroke-[2]" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold text-[#4B6354]">
                  {isTe ? 'నమస్తే' : 'Welcome back,'}
                </span>
                <span className={`w-2 h-2 rounded-full ${status === 'connected' ? 'bg-[#218838]' : 'bg-amber-500'}`} />
              </div>
              <h1 className="text-lg sm:text-xl font-extrabold text-[#0D3817] tracking-tight">
                {farmerName}
              </h1>
            </div>
          </div>

          <button
            onClick={() => navigate('/profile')}
            className="px-2.5 py-1 rounded-lg bg-[#F4F9F4] hover:bg-[#EAF5EC] border border-[#E2ECE6] text-[11px] font-bold text-[#135222] transition shrink-0"
          >
            {isTe ? 'ప్రొఫైల్' : 'Edit Farm'}
          </button>
        </div>

        {/* Location & Soil Badges */}
        <div className="flex flex-wrap items-center gap-2 mt-3 pt-3 border-t border-[#F0F5F2] text-xs text-[#4B6354]">
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-[#F7FAF7] border border-[#E2ECE6] font-medium text-[11px]">
            <MapPin className="w-3 h-3 text-[#218838]" />
            <span>{farm.district || 'Karimnagar'}, {farm.state || 'Telangana'}</span>
          </span>
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-[#F7FAF7] border border-[#E2ECE6] font-medium text-[11px]">
            <Compass className="w-3 h-3 text-amber-600" />
            <span>{farm.soil_type || 'Red Chalka Soil'}</span>
          </span>
          <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-[#F7FAF7] border border-[#E2ECE6] font-medium text-[11px]">
            <Sprout className="w-3 h-3 text-teal-600" />
            <span>{farm.farm_size_acres || 4} {isTe ? 'ఎకరాలు' : 'Acres'}</span>
          </span>
        </div>
      </section>

      {/* 2. Compact Local Weather Telemetry Card */}
      <section className="bg-gradient-to-br from-[#135222] to-[#0D3817] text-white rounded-2xl p-4 shadow-sm relative overflow-hidden">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CloudSun className="w-5 h-5 text-amber-300" />
            <span className="text-xs font-bold uppercase tracking-wider text-emerald-200">
              {isTe ? 'స్థానిక వాతావరణం' : 'Farm Weather Today'}
            </span>
          </div>
          <span className="text-[11px] text-emerald-100/90 font-medium">
            {farm.district || 'Karimnagar'}
          </span>
        </div>

        <div className="grid grid-cols-3 gap-2 mt-3 pt-3 border-t border-white/10 text-center">
          <div className="p-2 rounded-xl bg-white/10">
            <span className="text-[10px] text-emerald-100 block">{isTe ? 'ఉష్ణోగ్రత' : 'Temp'}</span>
            <span className="text-base sm:text-lg font-black text-white">29°C</span>
          </div>
          <div className="p-2 rounded-xl bg-white/10">
            <span className="text-[10px] text-emerald-100 block">{isTe ? 'గాలి తేమ' : 'Humidity'}</span>
            <span className="text-base sm:text-lg font-black text-white">62%</span>
          </div>
          <div className="p-2 rounded-xl bg-white/10">
            <span className="text-[10px] text-emerald-100 block">{isTe ? 'వర్ష సూచన' : 'Rain'}</span>
            <span className="text-base sm:text-lg font-black text-amber-300">10%</span>
          </div>
        </div>

        <div className="mt-2.5 flex items-center justify-between text-[11px] text-emerald-100/90">
          <span className="truncate">
            💡 {isTe ? 'నేడు పురుగుమందుల స్ప్రే చేయడానికి అనుకూల సమయం.' : 'Optimal window for foliar spray today.'}
          </span>
          <button
            onClick={() => navigate('/weather')}
            className="text-amber-300 font-bold hover:underline shrink-0 ml-2"
          >
            {isTe ? 'వివరాలు' : 'Radar'} &rarr;
          </button>
        </div>
      </section>

      {/* 3. Quick Access to AI Chat (Input Box) */}
      <section className="bg-white rounded-2xl p-4 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-[#218838]" />
            <h2 className="text-sm font-extrabold text-[#0D3817]">
              {isTe ? 'కృషిమిత్ర AI ని అడగండి' : 'Ask KrishiMitra AI'}
            </h2>
          </div>
          <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#EAF5EC] text-[#218838]">
            Qwen 3.5 9B
          </span>
        </div>

        <form onSubmit={handleAsk} className="relative">
          <input
            type="text"
            value={chatPrompt}
            onChange={(e) => setChatPrompt(e.target.value)}
            placeholder={isTe ? 'మీ వ్యవసాయ ప్రశ్నను టైప్ చేయండి...' : 'Ask about crops, pests, soil, fertilizers...'}
            className="w-full pl-3.5 pr-20 py-2.5 rounded-xl bg-[#F7FAF7] border border-[#E2ECE6] text-xs sm:text-sm text-[#0D3817] placeholder:text-[#4B6354]/60 focus:outline-none focus:ring-2 focus:ring-[#218838] focus:border-transparent transition"
          />
          <button
            type="submit"
            className="absolute right-1.5 top-1/2 -translate-y-1/2 px-3 py-1.5 rounded-lg bg-[#218838] hover:bg-[#1e7e34] text-white font-bold text-xs transition flex items-center gap-1 shadow-xs"
          >
            <span>{isTe ? 'అడగండి' : 'Ask'}</span>
            <ArrowRight className="w-3 h-3" />
          </button>
        </form>

        {/* Quick Question Chips */}
        <div className="flex flex-wrap gap-1.5 pt-1">
          {quickQuestions.map((q, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => navigate(`/chat?q=${encodeURIComponent(q)}`)}
              className="text-[11px] px-2.5 py-1 rounded-full bg-[#F4F9F4] text-[#135222] border border-[#E2ECE6] hover:bg-[#EAF5EC] transition truncate max-w-full text-left"
            >
              {q}
            </button>
          ))}
        </div>
      </section>

      {/* 4. Agricultural Services Grid (The 6 Modules) */}
      <section className="space-y-2.5">
        <div className="flex items-center justify-between px-1">
          <h2 className="text-sm font-extrabold text-[#0D3817]">
            {isTe ? 'వ్యవసాయ సేవలు' : 'Farming Services'}
          </h2>
          <button
            onClick={() => navigate('/farming')}
            className="text-[11px] font-bold text-[#218838] hover:underline flex items-center gap-0.5"
          >
            <span>{isTe ? 'అన్నీ చూడండి' : 'View Hub'}</span>
            <ChevronRight className="w-3 h-3" />
          </button>
        </div>

        <div className="grid grid-cols-2 gap-2.5">
          {shortcuts.map((item, idx) => {
            const Icon = item.icon;
            return (
              <button
                key={idx}
                type="button"
                onClick={() => navigate(item.route)}
                className="bg-white rounded-2xl p-3.5 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] hover:border-[#218838]/40 hover:shadow-sm transition text-left flex flex-col justify-between group cursor-pointer"
              >
                <div className={`w-9 h-9 rounded-xl flex items-center justify-center border mb-2 ${item.color}`}>
                  <Icon className="w-5 h-5 stroke-[2.2]" />
                </div>
                <div>
                  <h3 className="text-xs sm:text-sm font-bold text-[#0D3817] group-hover:text-[#218838] transition-colors leading-tight">
                    {item.title}
                  </h3>
                  <p className="text-[10px] text-[#4B6354] line-clamp-1 mt-0.5">
                    {item.desc}
                  </p>
                </div>
              </button>
            );
          })}
        </div>
      </section>

      {/* 5. Recent Activity / Consultations Card */}
      <section className="bg-white rounded-2xl p-4 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <History className="w-4 h-4 text-[#4B6354]" />
            <h2 className="text-sm font-extrabold text-[#0D3817]">
              {isTe ? 'ఇటీవలి సంప్రదింపులు' : 'Recent Consultations'}
            </h2>
          </div>
          <button
            onClick={() => navigate('/history')}
            className="text-[11px] font-bold text-[#218838] hover:underline"
          >
            {isTe ? 'మొత్తం చరిత్ర' : 'History'} &rarr;
          </button>
        </div>

        {sessions && sessions.length > 0 ? (
          <div className="space-y-1.5">
            {sessions.slice(0, 3).map((s) => (
              <button
                key={s.id}
                onClick={() => {
                  navigate(`/chat?session=${s.id}`);
                }}
                className="w-full p-2.5 rounded-xl bg-[#F7FAF7] hover:bg-[#EAF5EC] border border-[#E2ECE6] text-left flex items-center justify-between text-xs transition"
              >
                <div className="min-w-0 pr-2">
                  <p className="font-bold text-[#0D3817] truncate">{s.title}</p>
                  <p className="text-[10px] text-[#4B6354]">{s.date || 'Recent'}</p>
                </div>
                <ChevronRight className="w-4 h-4 text-[#4B6354] shrink-0" />
              </button>
            ))}
          </div>
        ) : (
          <div className="p-4 rounded-xl bg-[#F7FAF7] border border-[#E2ECE6] text-center text-xs text-[#4B6354]">
            <p>{isTe ? 'ఇంకా ఎటువంటి గత ప్రశ్నలు లేవు.' : 'No recent consultations yet.'}</p>
            <button
              onClick={() => navigate('/chat')}
              className="mt-2 text-[#218838] font-bold hover:underline inline-block"
            >
              {isTe ? 'AI చాట్ ప్రారంభించండి' : 'Start your first consultation'} &rarr;
            </button>
          </div>
        )}
      </section>

    </div>
  );
};
