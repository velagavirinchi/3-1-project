import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  History as HistoryIcon,
  MessageSquare,
  Search,
  Trash2,
  Calendar,
  ChevronRight,
  Sparkles,
  ArrowRight
} from 'lucide-react';
import { useChat } from '../contexts/ChatContext';
import { useLanguage } from '../contexts/LanguageContext';

export const History: React.FC = () => {
  const { sessions, activeSessionId, switchSession, deleteSession, startNewSession } = useChat();
  const { language } = useLanguage();
  const navigate = useNavigate();

  const isTe = language === 'te';
  const [searchQuery, setSearchQuery] = useState('');
  const [confirmDeleteId, setConfirmDeleteId] = useState<string | null>(null);

  const filteredSessions = sessions.filter((s) =>
    s.title.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const handleOpenConversation = (sessionId: string) => {
    switchSession(sessionId);
    navigate('/chat');
  };

  const handleDelete = (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation();
    deleteSession(sessionId);
    setConfirmDeleteId(null);
  };

  return (
    <div className="space-y-4 max-w-2xl mx-auto pb-12 animate-in fade-in duration-200">
      
      {/* Top Header Card */}
      <section className="bg-white rounded-2xl p-4 sm:p-5 border border-[#E2ECE6] shadow-[0_1px_3px_rgba(0,0,0,0.03)] space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-[#EAF5EC] flex items-center justify-center text-[#218838]">
              <HistoryIcon className="w-5 h-5 stroke-[2.2]" />
            </div>
            <h1 className="text-base sm:text-lg font-extrabold text-[#0D3817]">
              {isTe ? 'సంభాషణల చరిత్ర' : 'Consultation History'}
            </h1>
          </div>

          <button
            onClick={() => {
              startNewSession();
              navigate('/chat');
            }}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-[#218838] hover:bg-[#1e7e34] text-white font-bold text-xs transition shadow-xs shrink-0"
          >
            <Sparkles className="w-3.5 h-3.5 text-amber-200" />
            <span>{isTe ? 'కొత్త చాట్' : 'New Chat'}</span>
          </button>
        </div>

        <p className="text-xs text-[#4B6354]">
          {isTe
            ? 'మీ మునుపటి వ్యవసాయ ప్రశ్నలు మరియు AI సిఫార్సులు MongoDB లో సురక్షితంగా ఉన్నాయి.'
            : 'Review previous agronomic questions and recommendations saved in your database.'}
        </p>
      </section>

      {/* Search Input */}
      <div className="relative">
        <Search className="w-4 h-4 text-[#4B6354] absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none" />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder={isTe ? 'సంభాషణలను వెతకండి...' : 'Search past consultations...'}
          className="w-full pl-10 pr-4 py-2.5 rounded-xl bg-white border border-[#E2ECE6] text-xs sm:text-sm text-[#0D3817] placeholder:text-[#4B6354]/60 focus:outline-none focus:ring-2 focus:ring-[#218838] focus:border-transparent transition shadow-xs"
        />
      </div>

      {/* Session List */}
      {filteredSessions.length === 0 ? (
        <div className="bg-white rounded-2xl border border-[#E2ECE6] p-8 text-center space-y-3 shadow-xs">
          <div className="w-12 h-12 rounded-full bg-[#EAF5EC] text-[#218838] flex items-center justify-center mx-auto">
            <MessageSquare className="w-6 h-6 stroke-[2]" />
          </div>
          <h2 className="font-extrabold text-sm text-[#0D3817]">
            {isTe ? 'సంభాషణలు కనుగొనబడలేదు' : 'No Consultations Found'}
          </h2>
          <p className="text-xs text-[#4B6354] max-w-sm mx-auto">
            {isTe
              ? 'మీరు ఇంకా ఎటువంటి ప్రశ్నలు అడగలేదు లేదా శోధనకు సరిపోలిన సంభాషణలు లేవు.'
              : 'You have no saved conversations matching your search. Start a new consultation to get expert advice.'}
          </p>
          <button
            onClick={() => {
              startNewSession();
              navigate('/chat');
            }}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#218838] text-white font-bold text-xs hover:bg-[#1e7e34] transition shadow-xs mt-2"
          >
            <span>{isTe ? 'ప్రశ్న అడగండి' : 'Ask a Question'}</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      ) : (
        <div className="space-y-2">
          {filteredSessions.map((session) => {
            const isActive = session.id === activeSessionId;
            return (
              <div
                key={session.id}
                onClick={() => handleOpenConversation(session.id)}
                className={`bg-white rounded-2xl border p-3.5 transition-all duration-150 cursor-pointer shadow-xs hover:shadow-sm flex items-center justify-between group ${
                  isActive
                    ? 'border-[#218838] ring-1 ring-[#218838]/30'
                    : 'border-[#E2ECE6] hover:border-[#218838]/40'
                }`}
              >
                <div className="flex items-start gap-2.5 min-w-0 flex-1 pr-2">
                  <div className={`w-8 h-8 rounded-lg flex items-center justify-center shrink-0 mt-0.5 ${
                    isActive ? 'bg-[#218838] text-white' : 'bg-[#EAF5EC] text-[#218838]'
                  }`}>
                    <MessageSquare className="w-4 h-4 stroke-[2]" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2">
                      <h3 className="font-extrabold text-xs sm:text-sm text-[#0D3817] truncate group-hover:text-[#218838] transition">
                        {session.title || 'Agricultural Advisory'}
                      </h3>
                      {isActive && (
                        <span className="text-[9px] font-bold px-1.5 py-0.2 rounded-full bg-[#EAF5EC] text-[#218838] shrink-0">
                          Active
                        </span>
                      )}
                    </div>
                    <div className="flex items-center gap-2 text-[10px] text-[#4B6354] mt-0.5">
                      <span className="flex items-center gap-1">
                        <Calendar className="w-3 h-3 text-[#4B6354]/70" />
                        <span>{session.date || 'Recent'}</span>
                      </span>
                      <span>•</span>
                      <span>{session.messageCount || 1} {isTe ? 'సందేశాలు' : 'msgs'}</span>
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-1.5 shrink-0">
                  {confirmDeleteId === session.id ? (
                    <div className="flex items-center gap-1 bg-rose-50 p-1 rounded-xl border border-rose-200 animate-in fade-in">
                      <button
                        onClick={(e) => handleDelete(e, session.id)}
                        className="px-2 py-1 bg-rose-600 text-white rounded-lg text-[10px] font-bold hover:bg-rose-700 transition"
                      >
                        Delete
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setConfirmDeleteId(null);
                        }}
                        className="px-2 py-1 bg-white text-slate-700 rounded-lg text-[10px] font-bold hover:bg-slate-100 transition border border-slate-200"
                      >
                        Cancel
                      </button>
                    </div>
                  ) : (
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        setConfirmDeleteId(session.id);
                      }}
                      className="p-1.5 rounded-lg text-[#4B6354] hover:text-rose-600 hover:bg-rose-50 transition"
                      title="Delete Conversation"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  )}
                  <ChevronRight className="w-4 h-4 text-[#4B6354]/60 group-hover:text-[#218838] transition" />
                </div>
              </div>
            );
          })}
        </div>
      )}

    </div>
  );
};
