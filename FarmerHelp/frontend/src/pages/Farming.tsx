import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Sprout,
  Compass,
  Bug,
  CloudSun,
  TrendingUp,
  Droplets,
  ArrowRight,
  Sparkles,
  MapPin,
  ChevronRight
} from 'lucide-react';
import { useLanguage } from '../contexts/LanguageContext';
import { useFarm } from '../contexts/FarmContext';

export const Farming: React.FC = () => {
  const { language } = useLanguage();
  const { farm } = useFarm();
  const navigate = useNavigate();

  const isTe = language === 'te';

  const farmingModules = [
    {
      id: 'crops',
      title: isTe ? 'పంట సిఫార్సు & సాగు' : 'Crop Advisory & Sowing',
      desc: isTe
        ? 'మీ నేల, వాతావరణం మరియు నీటి ఆధారంగా అనువైన పంటలు, విత్తన మోతాదు.'
        : 'Matched crop varieties based on soil physicochemical data and season.',
      icon: Sprout,
      iconBg: 'bg-emerald-50 text-[#218838] border-emerald-100',
      badge: isTe ? 'ICAR సిఫార్సులు' : 'Grounded',
      route: '/recommend',
      actionText: isTe ? 'పంటలను చూడండి' : 'Explore Crops'
    },
    {
      id: 'soil',
      title: isTe ? 'నేల ఆరోగ్యం & ఎరువులు' : 'Soil Health & Testing',
      desc: isTe
        ? 'నల్లరేగడి, ఎర్ర నేలలు, pH విశ్లేషణ మరియు సమతుల్య ఎరువుల మోతాదు.'
        : 'Physicochemical soil health, pH balance, and targeted NPK dosage.',
      icon: Compass,
      iconBg: 'bg-amber-50 text-amber-700 border-amber-100',
      badge: isTe ? 'ల్యాబ్ విశ్లేషణ' : 'Analytical',
      route: '/soil',
      actionText: isTe ? 'నేల ప్రొఫైల్' : 'Analyze Soil'
    },
    {
      id: 'pests',
      title: isTe ? 'తెగుళ్ళు & పురుగుల నివారణ' : 'Pest Diagnostics & IPM',
      desc: isTe
        ? 'ఆకు తెగుళ్ళు, కాండం తొలిచే పురుగు మరియు సేంద్రీయ IPM నివారణ.'
        : 'Leaf pathology identification, ETL thresholds, and biological IPM care.',
      icon: Bug,
      iconBg: 'bg-rose-50 text-rose-700 border-rose-100',
      badge: isTe ? 'క్లినికల్ కేర్' : 'Differential',
      route: '/chat?q=How to diagnose crop leaf diseases and apply biological IPM treatments?',
      actionText: isTe ? 'తెగుళ్ళను గుర్తించండి' : 'Diagnose Pests'
    },
    {
      id: 'weather',
      title: isTe ? 'ప్రత్యక్ష వాతావరణం & వర్షపాతం' : 'Weather Telemetry',
      desc: isTe
        ? 'ఉష్ణోగ్రత, గాలిలో తేమ, వర్ష సూచన మరియు స్ప్రే సమయాలు.'
        : 'High-resolution telemetry: precipitation, humidity, and spraying windows.',
      icon: CloudSun,
      iconBg: 'bg-sky-50 text-sky-700 border-sky-100',
      badge: isTe ? 'లైవ్ రాడార్' : 'Telemetry',
      route: '/weather',
      actionText: isTe ? 'వాతావరణం చూడండి' : 'View Weather'
    },
    {
      id: 'market',
      title: isTe ? 'మార్కెట్ ధరలు & లాభాలు' : 'Mandi Prices & MSP',
      desc: isTe
        ? 'సమీప వ్యవసాయ మార్కెట్లలో తాజా పంట ధరలు మరియు MSP మద్దతు ధర.'
        : 'Real-time Agmarknet mandi modal prices, price trends, and MSP tracking.',
      icon: TrendingUp,
      iconBg: 'bg-purple-50 text-purple-700 border-purple-100',
      badge: isTe ? 'తాజా మార్కెట్' : 'Agmarknet',
      route: '/market',
      actionText: isTe ? 'ధరలను తనిఖీ చేయండి' : 'Check Prices'
    },
    {
      id: 'irrigation',
      title: isTe ? 'సాగునీటి ప్రణాళిక' : 'Irrigation Planning',
      desc: isTe
        ? 'బిందు సేద్యం (Drip) మరియు వర్షాధార సాగులో క్లిష్టమైన నీటి తడులు.'
        : 'Crop water requirements (Kc x ETo), drip scheduling, and drought mitigation.',
      icon: Droplets,
      iconBg: 'bg-cyan-50 text-cyan-700 border-cyan-100',
      badge: isTe ? 'నీటి పొదుపు' : 'Water Guard',
      route: '/chat?q=What is the recommended irrigation schedule and drip water requirement for my farm?',
      actionText: isTe ? 'నీటి షెడ్యూల్' : 'Plan Irrigation'
    }
  ];

  return (
    <div className="space-y-4 max-w-2xl mx-auto pb-12 animate-in fade-in duration-200">
      
      {/* Header Info Card */}
      <section className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-[#EAF5EC] flex items-center justify-center text-[#218838]">
              <Sprout className="w-5 h-5 stroke-[2.2]" />
            </div>
            <h1 className="text-base sm:text-lg font-extrabold text-[#0D3817]">
              {isTe ? 'వ్యవసాయ సేవలు' : 'Farming Services Hub'}
            </h1>
          </div>
          <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#EAF5EC] text-[#218838]">
            6 Modules
          </span>
        </div>

        <p className="text-xs text-[#4B6354] leading-relaxed">
          {isTe
            ? 'మీ నేల, పంటలు, వాతావరణం మరియు మార్కెట్ ధరలపై ధృవీకరించబడిన సేవల విభాగం.'
            : 'Explore specialized agricultural modules calibrated to your local soil, weather, and market conditions.'}
        </p>

        {/* Current Farm Context Strip */}
        <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[#F0F5F2] text-[11px] text-[#4B6354]">
          <span className="inline-flex items-center gap-1 font-medium">
            <MapPin className="w-3 h-3 text-[#218838]" />
            <span>{farm.district || 'Karimnagar'}, {farm.state || 'Telangana'}</span>
          </span>
          <span>•</span>
          <span>{farm.farm_size_acres || 4} {isTe ? 'ఎకరాలు' : 'Acres'}</span>
          <span>•</span>
          <span>{farm.soil_type || 'Red Chalka Soil'}</span>
        </div>
      </section>

      {/* The 6 Farming Module Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {farmingModules.map((mod) => {
          const Icon = mod.icon;
          return (
            <button
              key={mod.id}
              type="button"
              onClick={() => navigate(mod.route)}
              className="bg-white rounded-2xl p-4 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] hover:border-[#218838]/40 hover:shadow-sm transition text-left flex flex-col justify-between group cursor-pointer"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className={`w-9 h-9 rounded-xl flex items-center justify-center border ${mod.iconBg}`}>
                    <Icon className="w-5 h-5 stroke-[2.2]" />
                  </div>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#F7FAF7] text-[#4B6354] border border-[#E2ECE6]">
                    {mod.badge}
                  </span>
                </div>

                <div>
                  <h2 className="font-extrabold text-sm text-[#0D3817] group-hover:text-[#218838] transition-colors">
                    {mod.title}
                  </h2>
                  <p className="text-xs text-[#4B6354] leading-relaxed mt-1">
                    {mod.desc}
                  </p>
                </div>
              </div>

              <div className="pt-3 mt-2 border-t border-[#F0F5F2] flex items-center justify-between text-xs font-bold text-[#218838]">
                <span>{mod.actionText}</span>
                <ChevronRight className="w-4 h-4 transform group-hover:translate-x-1 transition" />
              </div>
            </button>
          );
        })}
      </div>

      {/* AI Consultation Prompt Card */}
      <section className="bg-[#EAF5EC] border border-[#218838]/20 rounded-2xl p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 shadow-xs">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-[#218838] text-white flex items-center justify-center shrink-0">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <h3 className="font-extrabold text-xs sm:text-sm text-[#0D3817]">
              {isTe ? 'వ్యక్తిగత వ్యవసాయ సలహా కావాలా?' : 'Need personalized agronomic guidance?'}
            </h3>
            <p className="text-[11px] text-[#4B6354]">
              {isTe
                ? 'మీ నిర్దిష్ట పరిస్థితులపై కృషిమిత్ర AI ని నేరుగా సంప్రదించండి.'
                : 'Chat with KrishiMitra AI grounded in your soil and weather profile.'}
            </p>
          </div>
        </div>

        <button
          onClick={() => navigate('/chat')}
          className="w-full sm:w-auto px-3.5 py-2 rounded-xl bg-[#218838] hover:bg-[#1e7e34] text-white font-bold text-xs transition shrink-0 shadow-xs flex items-center justify-center gap-1.5"
        >
          <span>{isTe ? 'AI చాట్' : 'Ask AI'}</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </button>
      </section>

    </div>
  );
};
