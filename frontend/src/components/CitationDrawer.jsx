import React, { useState } from 'react';
import { X, FileText, Bookmark, Copy, Check, Hash, Percent } from 'lucide-react';

export default function CitationDrawer({ citation, onClose }) {
  const [copied, setCopied] = useState(false);

  if (!citation) return null;

  const handleCopy = () => {
    navigator.clipboard.writeText(citation.snippet || '');
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const scorePercent = Math.round((citation.similarity_score || 0) * 100);

  return (
    <div className="fixed inset-y-0 right-0 w-96 bg-slate-900 border-l border-slate-800 shadow-2xl z-50 flex flex-col animate-in slide-in-from-right duration-200">
      {/* Drawer Header */}
      <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/80 backdrop-blur">
        <div className="flex items-center space-x-2 text-brand-400">
          <Bookmark className="w-4 h-4" />
          <h3 className="text-sm font-semibold text-white">Source Passage Citation</h3>
        </div>
        <button
          onClick={onClose}
          className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      {/* Provenance Metadata Badges */}
      <div className="p-4 border-b border-slate-800/60 bg-slate-850/40 space-y-2.5">
        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400 flex items-center space-x-1.5">
            <FileText className="w-3.5 h-3.5 text-slate-500" />
            <span>Document:</span>
          </span>
          <span className="font-medium text-slate-200 truncate max-w-[200px]" title={citation.document_name}>
            {citation.document_name}
          </span>
        </div>

        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400 flex items-center space-x-1.5">
            <Hash className="w-3.5 h-3.5 text-slate-500" />
            <span>Page Number:</span>
          </span>
          <span className="px-2 py-0.5 rounded bg-brand-500/10 text-brand-400 font-mono text-[11px] font-semibold">
            Page {citation.page_number}
          </span>
        </div>

        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400 flex items-center space-x-1.5">
            <Percent className="w-3.5 h-3.5 text-slate-500" />
            <span>Cosine Similarity:</span>
          </span>
          <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 font-mono text-[11px] font-semibold">
            {scorePercent}% Match ({citation.similarity_score?.toFixed(4)})
          </span>
        </div>

        {citation.chunk_id && (
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-400">Chunk ID:</span>
            <span className="font-mono text-[10px] text-slate-500 truncate max-w-[200px]">
              {citation.chunk_id}
            </span>
          </div>
        )}
      </div>

      {/* Passage Excerpt */}
      <div className="flex-1 overflow-y-auto p-4 space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            Context Excerpt
          </span>
          <button
            onClick={handleCopy}
            className="flex items-center space-x-1 text-xs text-slate-400 hover:text-white px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 transition-colors"
          >
            {copied ? (
              <>
                <Check className="w-3 h-3 text-emerald-400" />
                <span className="text-emerald-400">Copied</span>
              </>
            ) : (
              <>
                <Copy className="w-3 h-3" />
                <span>Copy</span>
              </>
            )}
          </button>
        </div>

        <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 text-xs text-slate-300 leading-relaxed font-mono whitespace-pre-wrap selection:bg-brand-500/30">
          {citation.snippet}
        </div>
      </div>

      {/* Footer Notice */}
      <div className="p-4 border-t border-slate-800 text-[11px] text-slate-500">
        This passage was retrieved directly from the indexed PDF via ChromaDB dense vector similarity.
      </div>
    </div>
  );
}
