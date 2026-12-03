import React, { useState, useRef, useEffect } from 'react';
import { 
  Send, 
  Sparkles, 
  FileQuestion, 
  Sliders, 
  HelpCircle, 
  Loader2, 
  ShieldCheck, 
  Search 
} from 'lucide-react';
import ChatMessage from './ChatMessage';

const STARTER_PROMPTS = [
  "Summarize the key points of the document.",
  "What are the main findings or conclusions?",
  "List any specific metrics, dates, or quantitative data mentioned.",
  "What limitations or risks are identified in the text?",
];

export default function ChatWindow({
  messages,
  onSendMessage,
  loading,
  selectedDoc,
  onSelectCitation,
  topK,
  setTopK,
  similarityThreshold,
  setSimilarityThreshold,
}) {
  const [input, setInput] = useState('');
  const [showSettings, setShowSettings] = useState(false);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-[calc(100vh-4rem)] bg-slate-950 relative overflow-hidden">
      {/* Messages Feed */}
      <div className="flex-1 overflow-y-auto">
        {messages.length === 0 ? (
          <div className="max-w-2xl mx-auto px-6 py-12 flex flex-col items-center text-center">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-brand-600/20 to-indigo-600/20 border border-brand-500/30 flex items-center justify-center mb-4 text-brand-400 shadow-xl shadow-brand-500/10">
              <Sparkles className="w-7 h-7" />
            </div>

            <h2 className="text-xl font-bold text-white mb-2">
              Ask Anything About Your Documents
            </h2>
            <p className="text-xs text-slate-400 max-w-md mb-8 leading-relaxed">
              DocuMind AI indexes your PDFs into ChromaDB with dense embeddings and generates answers strictly grounded in document context with verifiable page citations.
            </p>

            {/* Grounding Guarantees Banner */}
            <div className="w-full bg-slate-900/60 border border-slate-800 rounded-xl p-4 mb-8 text-left grid grid-cols-1 md:grid-cols-3 gap-3">
              <div className="flex items-start space-x-2.5">
                <ShieldCheck className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-semibold text-slate-200">Zero Hallucination</h4>
                  <p className="text-[11px] text-slate-400 mt-0.5">Answers only using extracted text chunks.</p>
                </div>
              </div>

              <div className="flex items-start space-x-2.5">
                <FileQuestion className="w-4 h-4 text-brand-400 shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-semibold text-slate-200">Strict Provenance</h4>
                  <p className="text-[11px] text-slate-400 mt-0.5">Clickable source citations with page numbers.</p>
                </div>
              </div>

              <div className="flex items-start space-x-2.5">
                <Search className="w-4 h-4 text-indigo-400 shrink-0 mt-0.5" />
                <div>
                  <h4 className="text-xs font-semibold text-slate-200">Dense Retrieval</h4>
                  <p className="text-[11px] text-slate-400 mt-0.5">Semantic search via MiniLM vector embeddings.</p>
                </div>
              </div>
            </div>

            {/* Suggested Starter Questions */}
            <div className="w-full text-left">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
                Suggested Questions
              </p>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {STARTER_PROMPTS.map((prompt, idx) => (
                  <button
                    key={idx}
                    onClick={() => {
                      setInput(prompt);
                      inputRef.current?.focus();
                    }}
                    className="p-3 rounded-xl bg-slate-900/40 hover:bg-slate-850/90 border border-slate-800/80 hover:border-brand-500/40 text-left text-xs text-slate-300 hover:text-white transition-all shadow-sm"
                  >
                    "{prompt}"
                  </button>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="divide-y divide-slate-850/50 pb-20">
            {messages.map((msg, index) => (
              <ChatMessage
                key={index}
                message={msg}
                onSelectCitation={onSelectCitation}
              />
            ))}

            {/* Loading Indicator */}
            {loading && (
              <div className="py-6 px-6 bg-slate-800/20 border-y border-slate-800/40 flex items-center space-x-3 text-brand-400">
                <Loader2 className="w-5 h-5 animate-spin" />
                <span className="text-xs font-medium text-slate-300 animate-pulse">
                  Searching ChromaDB & synthesizing grounded answer...
                </span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input Dock */}
      <div className="p-4 bg-slate-900/90 border-t border-slate-800 backdrop-blur">
        <div className="max-w-4xl mx-auto space-y-2">
          {/* Query Context & Settings Bar */}
          <div className="flex items-center justify-between text-xs px-1">
            <div className="flex items-center space-x-2 text-slate-400">
              <span className="w-1.5 h-1.5 rounded-full bg-brand-500" />
              <span>Target:</span>
              <span className="font-semibold text-slate-200">
                {selectedDoc ? selectedDoc.filename : 'All Indexed Documents'}
              </span>
            </div>

            <button
              onClick={() => setShowSettings(!showSettings)}
              className={`flex items-center space-x-1 px-2 py-0.5 rounded text-[11px] transition-colors ${
                showSettings ? 'bg-brand-500/20 text-brand-400' : 'text-slate-400 hover:text-slate-300'
              }`}
            >
              <Sliders className="w-3 h-3" />
              <span>RAG Settings</span>
            </button>
          </div>

          {/* RAG Settings Expandable Panel */}
          {showSettings && (
            <div className="p-3 bg-slate-850 rounded-xl border border-slate-700/60 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs animate-in fade-in duration-150">
              <div>
                <div className="flex justify-between text-slate-300 mb-1">
                  <span>Top-K Retrieved Chunks:</span>
                  <span className="font-mono font-bold text-brand-400">{topK}</span>
                </div>
                <input
                  type="range"
                  min="1"
                  max="8"
                  value={topK}
                  onChange={(e) => setTopK(parseInt(e.target.value))}
                  className="w-full accent-brand-500"
                />
                <span className="text-[10px] text-slate-500">Number of context passages sent to the LLM</span>
              </div>

              <div>
                <div className="flex justify-between text-slate-300 mb-1">
                  <span>Cosine Similarity Threshold:</span>
                  <span className="font-mono font-bold text-emerald-400">{(similarityThreshold * 100).toFixed(0)}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="0.8"
                  step="0.05"
                  value={similarityThreshold}
                  onChange={(e) => setSimilarityThreshold(parseFloat(e.target.value))}
                  className="w-full accent-emerald-500"
                />
                <span className="text-[10px] text-slate-500">Minimum relevance score cutoff for retrieved chunks</span>
              </div>
            </div>
          )}

          {/* Input Form */}
          <form onSubmit={handleSubmit} className="relative flex items-center">
            <textarea
              ref={inputRef}
              rows={1}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask a question about your documents... (Press Enter to send)"
              disabled={loading}
              className="w-full bg-slate-800/80 hover:bg-slate-800 focus:bg-slate-800 border border-slate-700/80 focus:border-brand-500 rounded-xl px-4 py-3 pr-12 text-sm text-white placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-brand-500/50 resize-none transition-all"
            />
            <button
              type="submit"
              disabled={!input.trim() || loading}
              className="absolute right-2 p-2 rounded-lg bg-brand-600 hover:bg-brand-500 disabled:opacity-40 disabled:hover:bg-brand-600 text-white transition-colors"
            >
              {loading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
