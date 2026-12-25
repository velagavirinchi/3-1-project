import React, { useState, useRef, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useChat } from '../contexts/ChatContext';
import { useLanguage } from '../contexts/LanguageContext';
import { useFarm } from '../contexts/FarmContext';
import { ChatMessage } from '../components/chat/ChatMessage';
import { ChatHistorySidebar } from '../components/chat/ChatHistorySidebar';
import { VoiceInputButton } from '../components/chat/VoiceInputButton';
import { LocationModal } from '../components/modals/LocationModal';
import { LanguageModal } from '../components/modals/LanguageModal';
import { ExportModal } from '../components/modals/ExportModal';
import { ShareModal } from '../components/modals/ShareModal';
import { CropDetailDrawer } from '../components/modals/CropDetailDrawer';
import { ScoreExplainModal } from '../components/modals/ScoreExplainModal';
import { TOP_RECOMMENDED_CROPS, CropSummary } from '../data/dashboardMock';
import {
  Send,
  Camera,
  MapPin,
  Sparkles,
  Share2,
  Download,
  Trash2,
  Edit3,
  X,
  Loader2,
  ChevronRight,
  ShieldCheck,
  History,
  RotateCcw,
  Sprout,
  ArrowLeft
} from 'lucide-react';

export const Chat: React.FC = () => {
  const { messages, isStreaming, sendMessage, clearChat, startNewSession, resetFarmScenario } = useChat();
  const { farm } = useFarm();
  const { language } = useLanguage();
  const location = useLocation();
  const navigate = useNavigate();

  const isTe = language === 'te';

  const [inputText, setInputText] = useState('');
  const [imagePreview, setImagePreview] = useState<string | null>(null);
  const [isVoiceListening, setIsVoiceListening] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [isLocationOpen, setIsLocationOpen] = useState(false);
  const [isLanguageOpen, setIsLanguageOpen] = useState(false);
  const [isExportOpen, setIsExportOpen] = useState(false);
  const [isShareOpen, setIsShareOpen] = useState(false);
  const [selectedCrop, setSelectedCrop] = useState<CropSummary | null>(null);
  const [isCropDrawerOpen, setIsCropDrawerOpen] = useState(false);
  const [explainData, setExplainData] = useState<{ cropName: string; score: number; conf: string } | null>(null);
  const [isScoreModalOpen, setIsScoreModalOpen] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const userHasScrolledRef = useRef(false);

  const suggestedQuestions = [
    isTe ? 'నా ఎర్ర నేల & బోరు నీటికి ఏ పంటలు అనుకూలం?' : 'Which crops suit red chalka soil with borewell irrigation?',
    isTe ? 'పత్తిలో గులాబీ రంగు పురుగు నివారణ పద్ధతులు?' : 'How to manage pink bollworm in cotton with IPM?',
    isTe ? 'టమాటా ఆకులు పసుపు రంగులోకి మారడానికి కారణం?' : 'My tomato leaves are turning yellow. What is the cause?',
    isTe ? 'వరి సాగులో రబీ సీజన్ సిఫార్సులు ఏమిటి?' : 'What are the sowing recommendations for Rabi paddy?'
  ];

  // Parse URL query if redirected from home or another module
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const q = params.get('q');
    if (q) {
      sendMessage(q);
    }
  }, [location.search]);

  // Handle scroll to bottom without jarring when user scrolls up
  const handleScroll = () => {
    if (!scrollContainerRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = scrollContainerRef.current;
    const isAtBottom = scrollHeight - scrollTop - clientHeight < 100;
    userHasScrolledRef.current = !isAtBottom;
  };

  useEffect(() => {
    if (!userHasScrolledRef.current) {
      messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages]);

  const handleSend = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if ((!inputText.trim() && !imagePreview) || isStreaming) return;
    userHasScrolledRef.current = false;
    sendMessage(inputText, imagePreview || undefined);
    setInputText('');
    setImagePreview(null);
  };

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (file.size > 5 * 1024 * 1024) {
        alert(isTe ? 'చిత్రం పరిమాణం 5MB కంటే తక్కువగా ఉండాలి.' : 'Image exceeds 5MB limit. Please select a smaller photo.');
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        setImagePreview(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSelectCrop = (cropOrName: CropSummary | string) => {
    if (typeof cropOrName === 'string') {
      const found = TOP_RECOMMENDED_CROPS.find(c => c.name.toLowerCase().includes(cropOrName.toLowerCase())) || TOP_RECOMMENDED_CROPS[0];
      setSelectedCrop(found);
    } else {
      setSelectedCrop(cropOrName);
    }
    setIsCropDrawerOpen(true);
  };

  const handleExplainScore = (cropName: string, score: number, conf: string) => {
    setExplainData({ cropName, score, conf });
    setIsScoreModalOpen(true);
  };

  const isInitialState = messages.length <= 1;

  return (
    <div className="flex flex-col h-[calc(100vh-8.5rem)] max-w-4xl mx-auto bg-white rounded-2xl border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] overflow-hidden">
      
      {/* 1. Chat Top Control Bar */}
      <div className="px-3.5 py-2.5 bg-white border-b border-[#E2ECE6] flex items-center justify-between gap-2 shrink-0">
        
        <div className="flex items-center gap-2 min-w-0">
          <button
            type="button"
            onClick={() => setIsHistoryOpen(!isHistoryOpen)}
            className="p-1.5 rounded-lg text-[#4B6354] hover:text-[#218838] hover:bg-[#F4F9F4] transition border border-[#E2ECE6]"
            title={isTe ? 'సంభాషణల చరిత్ర' : 'History'}
          >
            <History className="w-4 h-4 text-[#218838]" />
          </button>
          
          <div className="flex items-center gap-1.5 min-w-0">
            <span className="w-2 h-2 rounded-full bg-[#218838] animate-pulse shrink-0" />
            <h1 className="font-extrabold text-sm text-[#0D3817] truncate">
              KrishiMitra AI
            </h1>
            <span className="hidden xs:inline-flex items-center gap-1 px-2 py-0.2 rounded-full text-[9px] font-bold bg-[#EAF5EC] text-[#218838] border border-[#218838]/20 shrink-0">
              <ShieldCheck className="w-2.5 h-2.5" />
              <span>Grounded</span>
            </span>
          </div>
        </div>

        {/* Quick Chat Actions */}
        <div className="flex items-center gap-1 shrink-0">
          <button
            type="button"
            onClick={startNewSession}
            className="p-1.5 rounded-lg text-[#4B6354] hover:text-[#218838] hover:bg-[#F4F9F4] transition"
            title={isTe ? 'కొత్త సంప్రదింపు' : 'New Chat'}
          >
            <Edit3 className="w-3.5 h-3.5" />
          </button>

          <button
            type="button"
            onClick={() => setIsExportOpen(true)}
            className="p-1.5 rounded-lg text-[#4B6354] hover:text-[#218838] hover:bg-[#F4F9F4] transition"
            title={isTe ? 'ఎగుమతి' : 'Export'}
          >
            <Download className="w-3.5 h-3.5" />
          </button>

          <button
            type="button"
            onClick={resetFarmScenario}
            className="p-1.5 rounded-lg text-[#4B6354] hover:text-amber-700 hover:bg-amber-50 transition"
            title={isTe ? 'వ్యవసాయ దృశ్యం రీసెట్' : 'Reset Scenario'}
          >
            <RotateCcw className="w-3.5 h-3.5" />
          </button>

          <button
            type="button"
            onClick={clearChat}
            className="p-1.5 rounded-lg text-[#4B6354] hover:text-rose-600 hover:bg-rose-50 transition"
            title={isTe ? 'స్క్రీన్ క్లియర్' : 'Clear Chat'}
          >
            <Trash2 className="w-3.5 h-3.5" />
          </button>
        </div>

      </div>

      {/* 2. Main Content Area (History Drawer + Messages) */}
      <div className="flex-1 flex min-h-0 relative">
        
        {/* Optional History Sidebar Overlay for Mobile */}
        {isHistoryOpen && (
          <div className="absolute inset-0 z-30 bg-black/40 backdrop-blur-xs flex">
            <div className="w-72 bg-white h-full shadow-xl flex flex-col animate-in slide-in-from-left duration-200">
              <div className="p-3 border-b border-[#E2ECE6] flex items-center justify-between">
                <span className="font-bold text-xs text-[#0D3817]">
                  {isTe ? 'గత సంప్రదింపులు' : 'Past Consultations'}
                </span>
                <button
                  onClick={() => setIsHistoryOpen(false)}
                  className="p-1 rounded-lg text-[#4B6354] hover:bg-[#F4F9F4]"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
              <div className="flex-1 overflow-y-auto">
                <ChatHistorySidebar
                  isOpen={true}
                  onToggle={() => setIsHistoryOpen(false)}
                />
              </div>
            </div>
            <div className="flex-1" onClick={() => setIsHistoryOpen(false)} />
          </div>
        )}

        {/* Scrollable Message List */}
        <div
          ref={scrollContainerRef}
          onScroll={handleScroll}
          className="flex-1 overflow-y-auto p-3 sm:p-4 space-y-3 bg-[#F7FAF7]"
        >
          {/* Initial State Mascot & Welcome */}
          {isInitialState && (
            <div className="text-center py-4 space-y-3 max-w-md mx-auto animate-in fade-in">
              <div className="w-16 h-16 rounded-2xl bg-[#EAF5EC] border border-[#218838]/20 flex items-center justify-center text-[#218838] mx-auto shadow-xs">
                <Sprout className="w-8 h-8 stroke-[2.2]" />
              </div>

              <div>
                <h2 className="text-base sm:text-lg font-black text-[#0D3817]">
                  {isTe ? 'కృషిమిత్ర AI కి స్వాగతం' : 'KrishiMitra Agricultural AI'}
                </h2>
                <p className="text-xs text-[#4B6354] mt-0.5 leading-relaxed">
                  {isTe
                    ? 'మీ నేల రకం, పంట తెగుళ్ళు, ఎరువుల మోతాదు లేదా వాతావరణంపై ఏదైనా ప్రశ్న అడగండి.'
                    : 'Personalized agronomic advice grounded in soil, weather telemetry, and verified research.'}
                </p>
              </div>

              {/* District & Soil Context Pill */}
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white border border-[#E2ECE6] text-[11px] font-medium text-[#135222] shadow-xs">
                <MapPin className="w-3 h-3 text-[#218838]" />
                <span>{farm.district || 'Karimnagar'}, {farm.state || 'Telangana'} • {farm.soil_type || 'Red Soil'}</span>
              </div>

              {/* 4 Quick Suggestion Pills */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2 text-left">
                {suggestedQuestions.map((q, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => sendMessage(q)}
                    className="p-2.5 rounded-xl bg-white hover:bg-[#EAF5EC] border border-[#E2ECE6] hover:border-[#218838]/40 text-xs font-semibold text-[#0D3817] transition shadow-xs flex items-center justify-between group cursor-pointer"
                  >
                    <span className="line-clamp-2 leading-snug">{q}</span>
                    <ChevronRight className="w-4 h-4 text-[#218838] shrink-0 ml-1 opacity-70 group-hover:opacity-100" />
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Active Conversation Messages */}
          {!isInitialState && (
            <div className="space-y-3">
              {messages.map((msg) => (
                <ChatMessage
                  key={msg.id}
                  message={msg}
                  onSelectCrop={handleSelectCrop}
                  onExplainScore={handleExplainScore}
                  onQuickReply={(reply) => sendMessage(reply)}
                />
              ))}
              <div ref={messagesEndRef} />
            </div>
          )}

        </div>

      </div>

      {/* 3. Bottom Sticky Message Input Composer */}
      <div className="p-2.5 sm:p-3 bg-white border-t border-[#E2ECE6] shrink-0 space-y-2">
        
        {/* Voice Listening Banner */}
        {isVoiceListening && (
          <div className="p-2 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-800 font-semibold flex items-center gap-2 animate-pulse">
            <span className="w-2 h-2 rounded-full bg-rose-600 animate-ping" />
            <span>{isTe ? 'వినబడుతోంది... మీ ప్రశ్న మాట్లాడండి.' : 'Listening... Speak your agricultural question.'}</span>
          </div>
        )}

        {/* Attached Image Preview */}
        {imagePreview && (
          <div className="relative inline-block rounded-xl overflow-hidden border border-[#218838] shadow-xs">
            <img src={imagePreview} alt="Attached plant" className="w-14 h-14 object-cover" />
            <button
              type="button"
              onClick={() => setImagePreview(null)}
              className="absolute top-0.5 right-0.5 p-0.5 rounded-full bg-black/75 text-white"
            >
              <X className="w-3 h-3" />
            </button>
          </div>
        )}

        <form onSubmit={handleSend} className="flex items-center gap-1.5 sm:gap-2">
          
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleImageUpload}
            accept="image/*"
            className="hidden"
          />

          {/* Location button */}
          <button
            type="button"
            onClick={() => setIsLocationOpen(true)}
            className="p-2.5 rounded-xl bg-[#F4F9F4] border border-[#E2ECE6] text-[#4B6354] hover:text-[#218838] hover:border-[#218838] transition shrink-0"
            title={isTe ? 'ప్రాంతం' : 'Location'}
          >
            <MapPin className="w-4 h-4" />
          </button>

          {/* Camera / Photo Attachment */}
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="p-2.5 rounded-xl bg-[#F4F9F4] border border-[#E2ECE6] text-[#4B6354] hover:text-[#218838] hover:border-[#218838] transition shrink-0"
            title={isTe ? 'పంట ఫోటో' : 'Attach Photo'}
          >
            <Camera className="w-4 h-4" />
          </button>

          {/* Text Input */}
          <input
            type="text"
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            placeholder={isTe ? 'మీ ప్రశ్నను ఇక్కడ అడగండి...' : 'Ask about crops, pests, fertilizers...'}
            disabled={isStreaming}
            className="flex-1 px-3 py-2.5 rounded-xl bg-[#F7FAF7] border border-[#E2ECE6] text-xs sm:text-sm text-[#0D3817] placeholder:text-[#4B6354]/60 focus:outline-none focus:ring-2 focus:ring-[#218838] focus:border-transparent transition"
          />

          {/* Voice Mic Button */}
          <VoiceInputButton
            currentText={inputText}
            onTranscript={(text) => setInputText(text)}
            onListeningChange={setIsVoiceListening}
            disabled={isStreaming}
          />

          {/* Send Button */}
          <button
            type="submit"
            disabled={isStreaming || (!inputText.trim() && !imagePreview)}
            className="p-2.5 rounded-xl bg-[#218838] hover:bg-[#1e7e34] disabled:opacity-40 text-white font-bold transition shadow-xs flex items-center justify-center shrink-0"
            aria-label="Send message"
          >
            {isStreaming ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
          </button>

        </form>

      </div>

      {/* Preserved Modals */}
      <LocationModal
        isOpen={isLocationOpen}
        onClose={() => setIsLocationOpen(false)}
      />

      <LanguageModal
        isOpen={isLanguageOpen}
        onClose={() => setIsLanguageOpen(false)}
      />

      <ExportModal
        isOpen={isExportOpen}
        onClose={() => setIsExportOpen(false)}
        chatContent={messages.map(m => `${m.sender.toUpperCase()}: ${m.content}`).join('\n\n')}
      />

      <ShareModal
        isOpen={isShareOpen}
        onClose={() => setIsShareOpen(false)}
      />

      <CropDetailDrawer
        isOpen={isCropDrawerOpen}
        onClose={() => setIsCropDrawerOpen(false)}
        crop={selectedCrop}
      />

      <ScoreExplainModal
        isOpen={isScoreModalOpen}
        onClose={() => setIsScoreModalOpen(false)}
        cropName={explainData?.cropName}
        score={explainData?.score}
        confidence={explainData?.conf}
      />

    </div>
  );
};
