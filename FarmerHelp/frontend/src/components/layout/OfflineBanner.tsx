import React from 'react';
import { WifiOff, RefreshCw, Settings } from 'lucide-react';
import { useServer } from '../../contexts/ServerContext';
import { useNavigate } from 'react-router-dom';

export const OfflineBanner: React.FC = () => {
  const { status, checkStatus, serverIp, serverPort } = useServer();
  const navigate = useNavigate();

  if (status !== 'offline') return null;

  return (
    <div className="bg-amber-500 text-slate-950 border-b border-amber-600 px-4 py-2 text-xs sm:text-sm font-medium shadow-md sticky top-0 z-50 animate-in slide-in-from-top">
      <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <WifiOff className="w-4 h-4 text-slate-950 shrink-0 animate-pulse" />
          <span>
            <strong>Laptop server is offline.</strong> Connect to the same Wi-Fi and start KrishiMitra on your laptop ({serverIp}:{serverPort}).
          </span>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <button
            onClick={() => checkStatus()}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-900 text-white font-semibold text-xs hover:bg-slate-800 transition"
          >
            <RefreshCw className="w-3 h-3" />
            <span>Retry</span>
          </button>
          <button
            onClick={() => navigate('/settings')}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-white text-slate-950 font-semibold text-xs hover:bg-white/90 transition shadow-sm"
          >
            <Settings className="w-3 h-3" />
            <span>Server Settings</span>
          </button>
        </div>
      </div>
    </div>
  );
};
