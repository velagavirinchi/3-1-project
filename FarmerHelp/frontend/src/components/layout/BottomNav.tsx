import React from 'react';
import { NavLink } from 'react-router-dom';
import { Home, Sparkles, Sprout, History, User } from 'lucide-react';
import { useLanguage } from '../../contexts/LanguageContext';

export const BottomNav: React.FC = () => {
  const { language } = useLanguage();
  const isTe = language === 'te';

  const navItems = [
    { to: '/', label: isTe ? 'హోమ్' : 'Home', icon: Home },
    { to: '/chat', label: isTe ? 'AI చాట్' : 'AI Chat', icon: Sparkles, badge: 'AI' },
    { to: '/farming', label: isTe ? 'వ్యవసాయం' : 'Farming', icon: Sprout },
    { to: '/history', label: isTe ? 'చరిత్ర' : 'History', icon: History },
    { to: '/profile', label: isTe ? 'ప్రొఫైల్' : 'Profile', icon: User },
  ];

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-50 bg-white/98 backdrop-blur-md border-t border-[#E2ECE6] shadow-[0_-2px_12px_rgba(0,0,0,0.06)] pb-[max(0.35rem,env(safe-area-inset-bottom))]">
      <div className="flex items-center justify-around h-15 max-w-lg mx-auto px-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex flex-col items-center justify-center w-full py-1.5 px-1 rounded-xl text-[11px] transition-all duration-150 relative select-none ${
                  isActive
                    ? 'text-[#218838] font-bold'
                    : 'text-[#5B7365] hover:text-[#0D3817] font-medium'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <div className={`relative flex items-center justify-center px-3 py-1 rounded-full transition-colors ${
                    isActive ? 'bg-[#EAF5EC]' : 'bg-transparent'
                  }`}>
                    <Icon className={`w-5 h-5 transition-transform ${isActive ? 'scale-105 stroke-[2.3]' : 'stroke-[1.8]'}`} />
                    {item.badge && (
                      <span className="absolute -top-1 -right-1 px-1 py-0.2 text-[8px] font-black rounded-full bg-[#218838] text-white leading-tight shadow-xs">
                        {item.badge}
                      </span>
                    )}
                  </div>
                  <span className={`truncate tracking-tight mt-0.5 ${isActive ? 'text-[#135222] font-extrabold' : ''}`}>
                    {item.label}
                  </span>
                </>
              )}
            </NavLink>
          );
        })}
      </div>
    </nav>
  );
};
