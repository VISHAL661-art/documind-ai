import React, { useState, useRef } from 'react';
import { 
  UploadCloud, 
  FileText, 
  Trash2, 
  CheckCircle2, 
  AlertCircle, 
  Layers, 
  Database,
  Filter,
  Check
} from 'lucide-react';

export default function Sidebar({
  documents,
  selectedDocId,
  onSelectDoc,
  onUpload,
  onDelete,
  uploading,
  uploadProgress,
  uploadError,
  uploadSuccess,
}) {
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = () => {
    setDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      onUpload(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      onUpload(e.target.files[0]);
      e.target.value = ''; // Reset file input
    }
  };

  const formatBytes = (bytes) => {
    if (!bytes || bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  };

  const totalChunks = documents.reduce((sum, doc) => sum + (doc.chunk_count || 0), 0);

  return (
    <aside className="w-80 border-r border-slate-800 bg-slate-900/50 flex flex-col h-[calc(100vh-4rem)] select-none">
      {/* Upload Zone */}
      <div className="p-4 border-b border-slate-800/80">
        <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2.5 flex items-center justify-between">
          <span>Upload PDF Document</span>
          <span className="text-[10px] text-slate-500 font-normal">Max 15MB</span>
        </h2>

        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => !uploading && fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-4 text-center cursor-pointer transition-all duration-200 ${
            dragOver
              ? 'border-brand-500 bg-brand-500/10 scale-[0.99]'
              : 'border-slate-700/80 hover:border-slate-600 bg-slate-800/40 hover:bg-slate-800/60'
          } ${uploading ? 'pointer-events-none opacity-80' : ''}`}
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            accept=".pdf,application/pdf"
            className="hidden"
          />

          <div className="flex flex-col items-center">
            <div className="w-10 h-10 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center mb-2.5 text-brand-400">
              <UploadCloud className="w-5 h-5" />
            </div>
            <p className="text-xs font-medium text-slate-200">
              {dragOver ? 'Drop PDF here' : 'Drop PDF here or click to browse'}
            </p>
            <p className="text-[11px] text-slate-400 mt-1">
              Supports searchable text PDFs
            </p>
          </div>

          {/* Upload Progress Bar */}
          {uploading && (
            <div className="mt-3">
              <div className="w-full bg-slate-700 rounded-full h-1.5 overflow-hidden">
                <div
                  className="bg-brand-500 h-1.5 rounded-full transition-all duration-300"
                  style={{ width: `${uploadProgress}%` }}
                />
              </div>
              <p className="text-[10px] text-brand-400 mt-1.5 animate-pulse">
                Extracting text & generating embeddings ({uploadProgress}%)...
              </p>
            </div>
          )}
        </div>

        {/* Feedback Messages */}
        {uploadError && (
          <div className="mt-2.5 p-2.5 rounded-lg bg-red-500/10 border border-red-500/30 flex items-start space-x-2 text-xs text-red-300">
            <AlertCircle className="w-4 h-4 text-red-400 shrink-0 mt-0.5" />
            <p className="leading-snug">{uploadError}</p>
          </div>
        )}

        {uploadSuccess && (
          <div className="mt-2.5 p-2.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 flex items-start space-x-2 text-xs text-emerald-300">
            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
            <p className="leading-snug">{uploadSuccess}</p>
          </div>
        )}
      </div>

      {/* Query Scope Selector */}
      <div className="px-4 py-2.5 border-b border-slate-800/80 bg-slate-900/30 flex items-center justify-between">
        <div className="flex items-center space-x-1.5 text-xs text-slate-400">
          <Filter className="w-3.5 h-3.5 text-slate-400" />
          <span>Search Scope:</span>
        </div>
        <button
          onClick={() => onSelectDoc(null)}
          className={`text-[11px] px-2 py-0.5 rounded font-medium transition-colors ${
            selectedDocId === null
              ? 'bg-brand-500 text-white'
              : 'text-slate-400 hover:text-slate-200 bg-slate-800 hover:bg-slate-700'
          }`}
        >
          All Documents ({documents.length})
        </button>
      </div>

      {/* Document Library List */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        <div className="flex items-center justify-between text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
          <span>Knowledge Base</span>
          <span className="text-[10px] font-normal lowercase text-slate-500">
            {totalChunks} chunks in ChromaDB
          </span>
        </div>

        {documents.length === 0 ? (
          <div className="text-center py-10 px-4">
            <div className="w-12 h-12 rounded-xl bg-slate-800/50 border border-slate-800 flex items-center justify-center mx-auto mb-3 text-slate-500">
              <Database className="w-6 h-6" />
            </div>
            <p className="text-xs font-medium text-slate-300">No documents indexed yet</p>
            <p className="text-[11px] text-slate-500 mt-1">
              Upload a PDF above to begin asking grounded questions.
            </p>
          </div>
        ) : (
          documents.map((doc) => {
            const isSelected = selectedDocId === doc.doc_id;
            return (
              <div
                key={doc.doc_id}
                onClick={() => onSelectDoc(isSelected ? null : doc.doc_id)}
                className={`group relative p-3 rounded-xl border text-left cursor-pointer transition-all ${
                  isSelected
                    ? 'bg-brand-500/10 border-brand-500/50 shadow-sm shadow-brand-500/10'
                    : 'bg-slate-800/40 hover:bg-slate-800/80 border-slate-700/60 hover:border-slate-600'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-2.5 min-w-0 pr-2">
                    <div className={`w-7 h-7 rounded-lg flex items-center justify-center shrink-0 mt-0.5 ${
                      isSelected ? 'bg-brand-500/20 text-brand-400' : 'bg-slate-700/50 text-slate-400'
                    }`}>
                      <FileText className="w-4 h-4" />
                    </div>
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-slate-200 truncate" title={doc.filename}>
                        {doc.filename}
                      </p>
                      <div className="flex items-center space-x-2 text-[10px] text-slate-400 mt-1">
                        <span>{doc.page_count} pg{doc.page_count > 1 ? 's' : ''}</span>
                        <span>•</span>
                        <span>{doc.chunk_count} chunks</span>
                        <span>•</span>
                        <span>{formatBytes(doc.file_size_bytes)}</span>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center space-x-1 shrink-0">
                    {isSelected && (
                      <span className="w-4 h-4 rounded-full bg-brand-500 text-white flex items-center justify-center" title="Filter active">
                        <Check className="w-2.5 h-2.5" />
                      </span>
                    )}
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        if (confirm(`Remove '${doc.filename}' and all its embeddings?`)) {
                          onDelete(doc.doc_id);
                        }
                      }}
                      className="p-1 rounded text-slate-500 hover:text-red-400 hover:bg-red-500/10 transition-colors opacity-0 group-hover:opacity-100"
                      title="Delete document and vector embeddings"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            );
          })
        )}
      </div>

      {/* Footer Info */}
      <div className="p-3 border-t border-slate-800/80 bg-slate-900/60 text-[11px] text-slate-500 flex items-center justify-between">
        <div className="flex items-center space-x-1.5">
          <Layers className="w-3.5 h-3.5 text-brand-400" />
          <span>ChromaDB Vector Store</span>
        </div>
        <span className="text-[10px] font-mono text-slate-400">cosine space</span>
      </div>
    </aside>
  );
}
