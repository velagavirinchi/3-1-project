import React, { useState } from 'react';
import { ChatMessage as ChatMessageType } from '../../types';
import { Sprout, User, Copy, Check, BookOpen, Sparkles, Loader2, CheckCircle2, BarChart3, Volume2 } from 'lucide-react';
import { SpeechAudioPlayer } from './SpeechAudioPlayer';
import { SourcesModal } from './SourcesModal';
import { AgronomicDetailsDrawer } from '../modals/AgronomicDetailsDrawer';
import { StructuredResponseRenderer } from './StructuredResponseRenderer';
import { CropSummary } from '../../data/dashboardMock';

interface ChatMessageProps {
  message: ChatMessageType;
  onSelectCrop?: (crop: CropSummary | string) => void;
  onExplainScore?: (cropName: string, score: number, conf: string) => void;
  onQuickReply?: (reply: string) => void;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
  message,
  onSelectCrop,
  onExplainScore,
  onQuickReply
}) => {
  const [copied, setCopied] = useState(false);
  const [isSourcesOpen, setIsSourcesOpen] = useState(false);
  const [isAnalysisOpen, setIsAnalysisOpen] = useState(false);
  const isUser = message.sender === 'user';

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Determine if this is a recommendation or analytical answer that has detailed analysis
  const hasAnalysisData =
    message.detailed_analysis ||
    message.recommendation_data ||
    message.content.includes('Crop Recommendation') ||
    message.content.includes('పంట సిఫార్సు') ||
    message.content.includes('फसल सिफारिश') ||
    message.content.includes('Explanation') ||
    message.content.includes('Comparison');

  return (
    <div className={`flex items-start gap-2.5 my-3 ${isUser ? 'flex-row-reverse' : 'flex-row'} animate-in fade-in`}>
      
      {/* Avatar Icon */}
      <div className={`w-7 h-7 rounded-full flex items-center justify-center shrink-0 shadow-xs text-xs ${
        isUser
          ? 'bg-[#135222] text-white'
          : 'bg-[#218838] text-white shadow-xs'
      }`}>
        {isUser ? <User className="w-3.5 h-3.5" /> : <Sprout className="w-3.5 h-3.5 stroke-[2.2]" />}
      </div>

      {/* Message Bubble Container */}
      <div className="w-full max-w-[88%] sm:max-w-[80%] space-y-1.5">
        
        <div className={`p-3 sm:p-4 rounded-2xl border shadow-xs ${
          isUser
            ? 'bg-[#218838] text-white border-[#1e7e34] rounded-tr-none'
            : 'bg-white text-[#0D3817] border-[#E2ECE6] rounded-tl-none'
        }`}>
          
          {/* Header row for assistant message */}
          {!isUser && (
            <div className="flex items-center justify-between gap-2 mb-2 pb-2 border-b border-[#E2ECE6] text-xs">
              <div className="flex items-center gap-1.5">
                <span className="font-extrabold text-[#218838] flex items-center gap-1 text-[11px]">
                  <Sparkles className="w-3 h-3 text-amber-500" />
                  <span>KrishiMitra AI</span>
                </span>
                <span className="inline-flex items-center gap-1 px-2 py-0.2 rounded-full text-[9px] font-bold bg-[#EAF5EC] text-[#218838]">
                  <BookOpen className="w-2.5 h-2.5" />
                  <span>Dynamic RAG</span>
                </span>
              </div>
              <span className="text-[10px] text-[#4B6354] font-medium">{message.timestamp}</span>
            </div>
          )}

          {/* User Text or Structured Assistant Response */}
          <div className="text-xs sm:text-sm leading-relaxed">
            {isUser ? (
              <p className="font-medium text-white break-words">
                {message.content}
              </p>
            ) : message.content ? (
              <StructuredResponseRenderer
                content={message.content}
                onSelectCrop={onSelectCrop}
                onExplainScore={onExplainScore}
                onOpenSources={() => setIsSourcesOpen(true)}
                onOpenFullAnalysis={() => setIsAnalysisOpen(true)}
              />
            ) : (
              message.isStreaming && (
                <div className="flex items-center gap-2 text-xs text-[#4B6354] py-1.5">
                  <Loader2 className="w-4 h-4 animate-spin text-[#218838]" />
                  <span>KrishiMitra is reasoning through your farm context...</span>
                </div>
              )
            )}
          </div>

          {/* Adaptive Follow-up Question & Contextual Quick-Reply Chips */}
          {!isUser && !message.isStreaming && (message.follow_up || (message.quick_replies && message.quick_replies.length > 0)) && (
            <div className="mt-3.5 pt-3 border-t border-[#E2ECE6] space-y-2">
              {message.follow_up && (
                <div className="flex items-center gap-2 text-xs font-semibold text-[#065F46] bg-[#ECFDF5] px-3.5 py-2 rounded-2xl border border-[#A7F3D0]">
                  <Sparkles className="w-3.5 h-3.5 text-[#059669] shrink-0" />
                  <span>{message.follow_up}</span>
                </div>
              )}
              {message.quick_replies && message.quick_replies.length > 0 && (
                <div className="flex flex-wrap items-center gap-1.5 pt-1">
                  {message.quick_replies.map((chip, idx) => (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => onQuickReply && onQuickReply(chip)}
                      className="px-3 py-1 rounded-full text-xs font-semibold bg-[#F0FDF4] text-[#15803D] border border-[#86EFAC] hover:bg-[#15803D] hover:text-white transition shadow-sm active:scale-95 cursor-pointer"
                    >
                      {chip}
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Assistant Action Bar: [🔊 Listen] [📊 Full Analysis] [📚 Sources] */}
          {!isUser && message.content && (
            <div className="mt-3 pt-2.5 border-t border-[#E2ECE6] flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                {/* 1. Listen Aloud */}
                <SpeechAudioPlayer text={message.content} language={message.language} />

                {/* 2. Full Analysis Button */}
                {hasAnalysisData && (
                  <button
                    type="button"
                    onClick={() => setIsAnalysisOpen(true)}
                    className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-[#E8F5EF] text-[#00A859] border border-[#00A859]/30 hover:bg-[#00A859] hover:text-white transition shadow-sm"
                  >
                    <BarChart3 className="w-3.5 h-3.5" />
                    <span>View Full Analysis</span>
                  </button>
                )}

                {/* 3. References (only when genuine retrieved sources exist) */}
                {message.sources && message.sources.length > 0 && (
                  <button
                    type="button"
                    onClick={() => setIsSourcesOpen(true)}
                    className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-[#F0F7F3] text-[#0F281E] border border-[#D0E5DA] hover:text-[#00A859] hover:border-[#00A859] transition"
                  >
                    <BookOpen className="w-3 h-3 text-[#00A859]" />
                    <span>References ({message.sources.length})</span>
                  </button>
                )}
              </div>

              {/* Copy button */}
              <button
                type="button"
                onClick={handleCopy}
                className="p-1.5 rounded-lg text-[#526B60] hover:text-[#0F281E] hover:bg-[#F0F7F3] transition ml-auto"
                title="Copy response text"
                aria-label="Copy response"
              >
                {copied ? <Check className="w-4 h-4 text-[#00A859]" /> : <Copy className="w-4 h-4" />}
              </button>
            </div>
          )}

        </div>

      </div>

      {/* Level 2 Scientific Analysis Drawer */}
      <AgronomicDetailsDrawer
        isOpen={isAnalysisOpen}
        onClose={() => setIsAnalysisOpen(false)}
        analysis={message.detailed_analysis || null}
        cropName={message.simple_summary?.main_crop || (message.recommendation_data?.primary_recommendation?.crop as string) || 'Arhar/Tur (Pigeon Pea)'}
      />

      {/* Sources Citations Modal */}
      <SourcesModal
        isOpen={isSourcesOpen}
        onClose={() => setIsSourcesOpen(false)}
        sources={message.sources || []}
      />

    </div>
  );
};
