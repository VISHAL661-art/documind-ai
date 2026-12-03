import React from 'react';
import { Sparkles, RefreshCw, Cpu, Activity, FileText } from 'lucide-react';

export default function Header({ health, onNewChat, documentCount }) {
  const isHealthy = health?.status === 'healthy';
  const isLiveLLM = health?.llm_live_enabled;

  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur-md px-6 flex items-center justify-between z-10">
      <div className="flex items-center space-x-3">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-brand-600 to-indigo-600 flex items-center justify-center shadow-lg shadow-brand-500/20">
          <Sparkles className="w-5 h-5 text-white" />
        </div>
        <div>
          <div className="flex items-center space-x-2">
            <h1 className="font-bold text-lg text-white tracking-tight">DocuMind AI</h1>
            <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full bg-brand-500/10 text-brand-400 border border-brand-500/20">
              RAG Assistant
            </span>
          </div>
          <p className="text-xs text-slate-400">Grounded question-answering with verifiable citations</p>
        </div>
      </div>

      <div className="flex items-center space-x-4">
        {/* Backend & Model Status Indicator */}
        <div className="hidden md:flex items-center space-x-3 text-xs bg-slate-800/60 border border-slate-700/60 rounded-lg px-3 py-1.5">
          <div className="flex items-center space-x-1.5">
            <span className={`w-2 h-2 rounded-full ${isHealthy ? 'bg-emerald-500 animate-pulse' : 'bg-amber-500'}`} />
            <span className="text-slate-300 font-medium">{isHealthy ? 'Backend Ready' : 'Connecting...'}</span>
          </div>
          <span className="text-slate-600">|</span>
          <div className="flex items-center space-x-1 text-slate-400">
            <FileText className="w-3.5 h-3.5 text-brand-400" />
            <span>{documentCount} docs indexed</span>
          </div>
          <span className="text-slate-600">|</span>
          <div className="flex items-center space-x-1 text-slate-400">
            <Cpu className="w-3.5 h-3.5 text-indigo-400" />
            <span className="text-slate-300">{health?.llm_model || 'all-MiniLM-L6-v2'}</span>
          </div>
        </div>

        {/* New Chat Button */}
        <button
          onClick={onNewChat}
          className="flex items-center space-x-1.5 px-3 py-1.5 text-xs font-medium text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700 active:bg-slate-800 border border-slate-700 rounded-lg transition-colors shadow-sm"
          title="Reset conversation state"
        >
          <RefreshCw className="w-3.5 h-3.5 text-slate-400" />
          <span>New Chat</span>
        </button>
      </div>
    </header>
  );
}
