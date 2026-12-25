import React, { useState, useEffect } from 'react';
import { MapPin, X, Check, ShieldCheck } from 'lucide-react';
import { api } from '../../services/api';
import { useFarm } from '../../contexts/FarmContext';

export const LocationConsentBanner: React.FC = () => {
  const { farm, setFarm } = useFarm();
  const [isVisible, setIsVisible] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  useEffect(() => {
    // Only check if consent status has never been resolved
    const consent = localStorage.getItem('krishi_location_consent');
    if (!consent) {
      // Delay slightly for smooth page load
      const timer = setTimeout(() => setIsVisible(true), 1200);
      return () => clearTimeout(timer);
    }
  }, []);

  const handleGrant = () => {
    if (!navigator.geolocation) {
      localStorage.setItem('krishi_location_consent', 'unsupported');
      setIsVisible(false);
      return;
    }

    setIsLoading(true);
    setStatusMsg('Detecting location...');

    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        try {
          const { latitude, longitude } = pos.coords;
          // Reverse geocode via backend
          const geoRes = await api.resolveCoordinates(latitude, longitude);
          const loc = geoRes?.location || {};

          // Persist in backend MongoDB
          await api.saveLocation({
            latitude,
            longitude,
            village: loc.village,
            mandal: loc.mandal,
            district: loc.district,
            state: loc.state,
            country: loc.country || 'India',
            source: 'gps',
            permission_status: 'granted'
          });

          // Update local farm context
          if (loc.district || loc.state) {
            setFarm({
              ...farm,
              district: loc.district || farm.district,
              state: loc.state || farm.state
            });
          }

          localStorage.setItem('krishi_location_consent', 'granted');
          setStatusMsg(loc.district ? `Detected: ${loc.district}, ${loc.state}` : 'Location saved.');
          setTimeout(() => setIsVisible(false), 1500);
        } catch (err) {
          console.warn('Location resolution error:', err);
          localStorage.setItem('krishi_location_consent', 'granted_unresolved');
          setIsVisible(false);
        } finally {
          setIsLoading(false);
        }
      },
      (err) => {
        console.warn('Geolocation permission denied or timed out:', err);
        // Do not repeatedly prompt if denied
        localStorage.setItem('krishi_location_consent', 'denied');
        setIsLoading(false);
        setIsVisible(false);
      },
      { timeout: 10000, enableHighAccuracy: false }
    );
  };

  const handleDismiss = () => {
    localStorage.setItem('krishi_location_consent', 'dismissed');
    setIsVisible(false);
  };

  if (!isVisible) return null;

  return (
    <div className="fixed bottom-5 left-4 right-4 sm:left-auto sm:right-6 sm:max-w-md z-50 animate-in slide-in-from-bottom-5">
      <div className="bg-white rounded-2xl p-4 shadow-xl border border-emerald-100 flex items-start gap-3.5">
        <div className="p-2.5 rounded-xl bg-emerald-50 text-emerald-700 shrink-0 mt-0.5">
          <MapPin className="w-5 h-5 text-[#059669]" />
        </div>
        <div className="flex-1 space-y-1.5">
          <div className="flex items-center justify-between">
            <h4 className="text-sm font-bold text-[#0F281E]">Enable Regional Advisory?</h4>
            <button
              onClick={handleDismiss}
              className="p-1 rounded-lg text-stone-400 hover:text-stone-700 transition"
              aria-label="Dismiss"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
          <p className="text-xs text-[#526B60] leading-relaxed">
            Allow location to receive localized weather forecasts, soil advisories, and region-specific crop recommendations. Coordinates are kept private.
          </p>
          {statusMsg && (
            <p className="text-xs font-semibold text-emerald-700 animate-pulse">{statusMsg}</p>
          )}
          <div className="flex items-center gap-2 pt-1">
            <button
              type="button"
              onClick={handleGrant}
              disabled={isLoading}
              className="px-3.5 py-1.5 rounded-xl bg-[#059669] hover:bg-[#047857] text-white text-xs font-bold transition shadow-sm disabled:opacity-50"
            >
              {isLoading ? 'Detecting...' : 'Allow Location'}
            </button>
            <button
              type="button"
              onClick={handleDismiss}
              className="px-3 py-1.5 rounded-xl bg-stone-100 hover:bg-stone-200 text-[#526B60] text-xs font-semibold transition"
            >
              Not Now
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
