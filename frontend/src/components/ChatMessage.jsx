import React, { useState } from 'react';
import { 
  Bot, 
  User, 
  Copy, 
  Check, 
  BookOpen, 
  AlertTriangle, 
  Clock, 
  Cpu, 
  ExternalLink 
} from 'lucide-react';

export default function ChatMessage({ message, onSelectCitation }) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';

  const copyToClipboard = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`py-4 px-6 flex space-x-4 transition-colors ${
      isUser ? 'bg-slate-900/30' : 'bg-slate-800/30 border-y border-slate-800/40'
    }`}>
      {/* Avatar */}
      <div className="shrink-0 mt-0.5">
        {isUser ? (
          <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <User className="w-4 h-4" />
          </div>
        ) : (
          <div className="w-8 h-8 rounded-lg bg-brand-600/20 border border-brand-500/30 flex items-center justify-center text-brand-400">
            <Bot className="w-4 h-4" />
          </div>
        )}
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0 space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs font-semibold text-slate-300">
            {isUser ? 'You' : 'DocuMind Assistant'}
          </span>

          {!isUser && (
            <div className="flex items-center space-x-2">
              {message.latency_ms && (
                <span className="flex items-center space-x-1 text-[11px] text-slate-500">
                  <Clock className="w-3 h-3" />
                  <span>{Math.round(message.latency_ms)}ms</span>
                </span>
              )}
              {message.model_used && (
                <span className="flex items-center space-x-1 text-[11px] text-slate-500 font-mono">
                  <Cpu className="w-3 h-3 text-brand-400" />
                  <span>{message.model_used}</span>
                </span>
              )}
              <button
                onClick={copyToClipboard}
                className="p-1 rounded text-slate-500 hover:text-slate-300 hover:bg-slate-700/50 transition-colors"
                title="Copy answer"
              >
                {copied ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
              </button>
            </div>
          )}
        </div>

        {/* Insufficient Evidence Warning Banner */}
        {!isUser && message.sufficient_evidence === false && (
          <div className="p-2.5 rounded-lg bg-amber-500/10 border border-amber-500/30 flex items-center space-x-2 text-xs text-amber-300">
            <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0" />
            <span>The retrieved context does not contain sufficient verified evidence to answer this question.</span>
          </div>
        )}

        {/* Answer Text */}
        <div className="text-sm text-slate-200 leading-relaxed whitespace-pre-wrap selection:bg-brand-500/40">
          {message.content}
        </div>

        {/* Source Citations */}
        {!isUser && message.citations && message.citations.length > 0 && (
          <div className="pt-2 border-t border-slate-800/60 mt-3">
            <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider mb-2 flex items-center space-x-1.5">
              <BookOpen className="w-3.5 h-3.5 text-brand-400" />
              <span>Grounded Citations ({message.citations.length} sources)</span>
            </p>
            <div className="flex flex-wrap gap-2">
              {message.citations.map((citation, index) => {
                const scorePercent = Math.round(citation.similarity_score * 100);
                return (
                  <button
                    key={citation.chunk_id || index}
                    onClick={() => onSelectCitation(citation)}
                    className="group flex items-center space-x-1.5 px-2.5 py-1.5 rounded-lg bg-slate-800/80 hover:bg-slate-700/80 border border-slate-700/80 hover:border-brand-500/50 text-xs text-slate-300 hover:text-white transition-all text-left shadow-sm"
                  >
                    <span className="w-4 h-4 rounded-full bg-brand-500/20 text-brand-400 font-mono text-[10px] flex items-center justify-center font-bold">
                      {index + 1}
                    </span>
                    <span className="font-medium truncate max-w-[140px] text-slate-200">
                      {citation.document_name}
                    </span>
                    <span className="text-[11px] text-slate-400">
                      p. {citation.page_number}
                    </span>
                    <span className="text-[10px] font-mono px-1 py-0.2 rounded bg-slate-700/60 text-emerald-400 group-hover:bg-brand-500/20">
                      {scorePercent}%
                    </span>
                    <ExternalLink className="w-3 h-3 text-slate-500 group-hover:text-brand-400 transition-colors" />
                  </button>
                );
              })}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
