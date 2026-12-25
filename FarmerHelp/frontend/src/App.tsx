import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { App as CapApp } from '@capacitor/app';
import { ServerProvider } from './contexts/ServerContext';
import { LanguageProvider } from './contexts/LanguageContext';
import { FarmProvider } from './contexts/FarmContext';
import { ChatProvider } from './contexts/ChatContext';
import { TopHeader } from './components/layout/TopHeader';
import { BottomNav } from './components/layout/BottomNav';
import { OfflineBanner } from './components/layout/OfflineBanner';
import { LocationConsentBanner } from './components/layout/LocationConsentBanner';
import { LocationModal } from './components/modals/LocationModal';
import { LanguageModal } from './components/modals/LanguageModal';
import { NotificationsDrawer } from './components/modals/NotificationsDrawer';
import { HelpCenterModal } from './components/modals/HelpCenterModal';

import { Home } from './pages/Home';
import { Chat } from './pages/Chat';
import { Recommend } from './pages/Recommend';
import { Soil } from './pages/Soil';
import { Weather } from './pages/Weather';
import { Crops } from './pages/Crops';
import { CropDetail } from './pages/CropDetail';
import { Farming } from './pages/Farming';
import { History } from './pages/History';
import { Profile } from './pages/Profile';
import { Farm } from './pages/Farm';
import { Market } from './pages/Market';
import { Admin } from './pages/Admin';
import { Settings } from './pages/Settings';

/**
 * Handles Android physical / gesture back button gracefully.
 * If user is on a secondary screen (e.g. /farming, /chat, /history), navigates back.
 * If user is on root (/), exits the application.
 */
const NativeBackButtonHandler: React.FC = () => {
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    let listener: any = null;
    const registerBackHandler = async () => {
      try {
        listener = await CapApp.addListener('backButton', ({ canGoBack }) => {
          if (location.pathname !== '/') {
            navigate(-1);
          } else {
            CapApp.exitApp();
          }
        });
      } catch (err) {
        // Ignored on web browsers
      }
    };

    registerBackHandler();

    return () => {
      if (listener && typeof listener.remove === 'function') {
        listener.remove();
      }
    };
  }, [location.pathname, navigate]);

  return null;
};

export const App: React.FC = () => {
  const [isLocationOpen, setIsLocationOpen] = useState(false);
  const [isLanguageOpen, setIsLanguageOpen] = useState(false);
  const [isNotificationsOpen, setIsNotificationsOpen] = useState(false);
  const [isHelpOpen, setIsHelpOpen] = useState(false);

  return (
    <BrowserRouter>
      <NativeBackButtonHandler />
      <ServerProvider>
        <LanguageProvider>
          <FarmProvider>
            <ChatProvider>
              <div className="min-h-screen bg-[#F7FAF7] text-[#0D3817] flex flex-col font-sans selection:bg-[#218838]/20 selection:text-[#135222]">
                
                {/* Offline & Server Reachability Banner */}
                <OfflineBanner />

                {/* Top Navigation Header */}
                <TopHeader
                  onOpenLocation={() => setIsLocationOpen(true)}
                  onOpenLanguage={() => setIsLanguageOpen(true)}
                  onOpenNotifications={() => setIsNotificationsOpen(true)}
                />

                {/* Main Content Viewport with mobile bottom nav safe padding */}
                <main className="flex-1 p-3.5 sm:p-6 lg:p-8 overflow-y-auto pb-20 md:pb-8">
                  <Routes>
                    <Route path="/" element={<Home />} />
                    <Route path="/chat" element={<Chat />} />
                    <Route path="/farming" element={<Farming />} />
                    <Route path="/history" element={<History />} />
                    <Route path="/profile" element={<Profile />} />
                    <Route path="/recommend" element={<Recommend />} />
                    <Route path="/market" element={<Market />} />
                    <Route path="/soil" element={<Soil />} />
                    <Route path="/weather" element={<Weather />} />
                    <Route path="/crops" element={<Crops />} />
                    <Route path="/crops/:id" element={<CropDetail />} />
                    <Route path="/farm" element={<Navigate to="/profile" replace />} />
                    <Route path="/admin" element={<Admin />} />
                    <Route path="/settings" element={<Settings />} />
                  </Routes>
                </main>

                {/* Dedicated Mobile Bottom Navigation Bar (5 Primary Tabs) */}
                <BottomNav />

                {/* Location Consent & Detection */}
                <LocationConsentBanner />

                {/* Global Modals & Drawers */}
                <LocationModal
                  isOpen={isLocationOpen}
                  onClose={() => setIsLocationOpen(false)}
                />

                <LanguageModal
                  isOpen={isLanguageOpen}
                  onClose={() => setIsLanguageOpen(false)}
                />

                <NotificationsDrawer
                  isOpen={isNotificationsOpen}
                  onClose={() => setIsNotificationsOpen(false)}
                />

                <HelpCenterModal
                  isOpen={isHelpOpen}
                  onClose={() => setIsHelpOpen(false)}
                />

              </div>
            </ChatProvider>
          </FarmProvider>
        </LanguageProvider>
      </ServerProvider>
    </BrowserRouter>
  );
};

export default App;

