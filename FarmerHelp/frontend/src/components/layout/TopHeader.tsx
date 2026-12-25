import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  Sprout,
  Globe,
  Settings,
  Sparkles,
  Wifi,
  WifiOff
} from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';
import { useServer } from '../../contexts/ServerContext';

interface TopHeaderProps {
  onOpenLocation?: () => void;
  onOpenLanguage?: () => void;
  onOpenNotifications?: () => void;
}

export const TopHeader: React.FC<TopHeaderProps> = ({
  onOpenLanguage
}) => {
  const { language } = useLanguage();
  const { status, latencyMs } = useServer();
  const location = useLocation();

  const getLanguageLabel = () => {
    switch (language) {
      case 'te': return 'తెలుగు';
      case 'hi': return 'हिंदी';
      default: return 'English';
    }
  };

  const navLinks = [
    { to: '/chat', label: 'AI Chat', badge: 'AI' },
    { to: '/recommend', label: 'Crop Advisory' },
    { to: '/market', label: 'Mandi & Profit' },
    { to: '/soil', label: 'Soil Health' },
    { to: '/weather', label: 'Weather Radar' },
    { to: '/crops', label: 'Crops Explorer' },
  ];

  return (
    <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-[#E2ECE6] px-3.5 sm:px-6 lg:px-8 py-2.5 transition-all shadow-[0_1px_3px_rgba(0,0,0,0.03)]">
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        
        {/* Brand Logo: KrishiMitra */}
        <div className="flex items-center gap-6">
          <Link to="/" className="flex items-center gap-2 group">
            <div className="w-9 h-9 rounded-xl bg-[#218838] flex items-center justify-center text-white shadow-sm shadow-emerald-900/10 group-hover:scale-105 transition-transform">
              <Sprout className="w-5 h-5 stroke-[2.2]" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-extrabold text-xl sm:text-2xl tracking-tight text-[#0D3817]">
                  KrishiMitra
                </span>
                <span className="px-1.5 py-0.2 text-[9px] font-black tracking-wider uppercase rounded bg-[#218838] text-white">
                  AI
                </span>
              </div>
              <p className="text-[10px] text-[#4B6354] hidden sm:block font-medium -mt-0.5">
                Agricultural Expert System
              </p>
            </div>
          </Link>

          {/* Desktop Navigation Links */}
          <nav className="hidden md:flex items-center gap-5 text-xs font-semibold text-[#4B6354]">
            {navLinks.map((link) => {
              const isActive = location.pathname === link.to;
              return (
                <Link
                  key={link.to}
                  to={link.to}
                  className={`transition hover:text-[#218838] flex items-center gap-1 py-1 ${
                    isActive ? 'text-[#218838] font-bold border-b-2 border-[#218838]' : ''
                  }`}
                >
                  <span>{link.label}</span>
                  {link.badge && (
                    <span className="px-1.5 py-0.2 text-[8px] font-black rounded-full bg-[#EAF5EC] text-[#218838]">
                      {link.badge}
                    </span>
                  )}
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Right Actions: Server Status + Language + Settings */}
        <div className="flex items-center gap-2 sm:gap-3">
          
          {/* Server Status Pill */}
          <Link
            to="/settings"
            className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-[#F4F9F4] border border-[#E2ECE6] text-[11px] font-medium text-[#0D3817] hover:border-[#218838] transition"
            title={status === 'connected' ? `Connected (${latencyMs ?? 0}ms)` : 'Server Offline'}
          >
            <span className={`w-2 h-2 rounded-full ${status === 'connected' ? 'bg-[#218838] animate-pulse' : 'bg-amber-500'}`} />
            <span className="hidden xs:inline text-[10px] font-bold">
              {status === 'connected' ? 'Online' : 'Offline'}
            </span>
          </Link>

          {/* Language Toggle */}
          <button
            type="button"
            onClick={onOpenLanguage}
            className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-[#F4F9F4] border border-[#E2ECE6] text-[11px] font-semibold text-[#0D3817] hover:border-[#218838] transition"
          >
            <Globe className="w-3.5 h-3.5 text-[#218838]" />
            <span>{getLanguageLabel()}</span>
          </button>

          {/* Settings Shortcut */}
          <Link
            to="/settings"
            className="p-1.5 rounded-full text-[#4B6354] hover:text-[#218838] hover:bg-[#F4F9F4] transition"
            aria-label="Settings"
          >
            <Settings className="w-4 h-4" />
          </Link>

          {/* Desktop Launch Chat CTA */}
          <Link
            to="/chat"
            className="hidden sm:inline-flex items-center gap-1.5 px-4 py-1.5 rounded-full bg-[#218838] hover:bg-[#1e7e34] text-white text-xs font-bold shadow-xs transition hover:scale-[1.02]"
          >
            <Sparkles className="w-3.5 h-3.5 text-amber-200" />
            <span>AI Chat</span>
          </Link>

        </div>

      </div>
    </header>
  );
};
