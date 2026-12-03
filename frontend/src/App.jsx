import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import ChatWindow from './components/ChatWindow';
import CitationDrawer from './components/CitationDrawer';
import { api } from './services/api';

export default function App() {
  const [health, setHealth] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [selectedDocId, setSelectedDocId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selectedCitation, setSelectedCitation] = useState(null);

  // Upload state
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadError, setUploadError] = useState(null);
  const [uploadSuccess, setUploadSuccess] = useState(null);

  // RAG Hyperparameters
  const [topK, setTopK] = useState(4);
  const [similarityThreshold, setSimilarityThreshold] = useState(0.30);

  // Initial load
  useEffect(() => {
    fetchInitialData();
    const interval = setInterval(checkBackendHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const checkBackendHealth = async () => {
    try {
      const data = await api.checkHealth();
      setHealth(data);
    } catch (err) {
      setHealth({ status: 'offline' });
    }
  };

  const fetchInitialData = async () => {
    await checkBackendHealth();
    await fetchDocumentList();
  };

  const fetchDocumentList = async () => {
    try {
      const res = await api.listDocuments();
      setDocuments(res.documents || []);
    } catch (err) {
      console.error('Failed to load documents:', err);
    }
  };

  const handleUpload = async (file) => {
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setUploadError('Only PDF files are supported.');
      return;
    }

    setUploading(true);
    setUploadProgress(10);
    setUploadError(null);
    setUploadSuccess(null);

    try {
      const result = await api.uploadDocument(file, (percent) => {
        setUploadProgress(percent);
      });

      if (result.already_indexed) {
        setUploadSuccess(`'${file.name}' is already indexed in the knowledge base.`);
      } else {
        setUploadSuccess(`'${file.name}' indexed successfully (${result.document.chunk_count} chunks).`);
      }

      await fetchDocumentList();
      await checkBackendHealth();
      setTimeout(() => setUploadSuccess(null), 5000);
    } catch (err) {
      const errorDetail = err.response?.data?.detail || 'Failed to process and index PDF.';
      setUploadError(errorDetail);
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDelete = async (docId) => {
    try {
      await api.deleteDocument(docId);
      if (selectedDocId === docId) {
        setSelectedDocId(null);
      }
      await fetchDocumentList();
      await checkBackendHealth();
    } catch (err) {
      console.error('Failed to delete document:', err);
      alert('Failed to delete document: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleSendMessage = async (queryText) => {
    const userMsg = {
      role: 'user',
      content: queryText,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const response = await api.queryChat({
        query: queryText,
        docId: selectedDocId,
        topK,
        similarityThreshold,
      });

      const assistantMsg = {
        role: 'assistant',
        content: response.answer,
        citations: response.citations || [],
        sufficient_evidence: response.sufficient_evidence,
        latency_ms: response.latency_ms,
        model_used: response.model_used,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      const errorMsg = {
        role: 'assistant',
        content: `Error: ${err.response?.data?.detail || 'Unable to retrieve answer. Please verify your connection or backend server.'}`,
        citations: [],
        sufficient_evidence: false,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleNewChat = async () => {
    try {
      await api.clearChat();
    } catch (e) {
      // Non-blocking
    }
    setMessages([]);
    setSelectedCitation(null);
  };

  const selectedDoc = documents.find((d) => d.doc_id === selectedDocId) || null;

  return (
    <div className="min-h-screen bg-slate-950 flex flex-col antialiased">
      <Header
        health={health}
        onNewChat={handleNewChat}
        documentCount={documents.length}
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar
          documents={documents}
          selectedDocId={selectedDocId}
          onSelectDoc={setSelectedDocId}
          onUpload={handleUpload}
          onDelete={handleDelete}
          uploading={uploading}
          uploadProgress={uploadProgress}
          uploadError={uploadError}
          uploadSuccess={uploadSuccess}
        />

        <main className="flex-1 flex flex-col min-w-0">
          <ChatWindow
            messages={messages}
            onSendMessage={handleSendMessage}
            loading={loading}
            selectedDoc={selectedDoc}
            onSelectCitation={setSelectedCitation}
            topK={topK}
            setTopK={setTopK}
            similarityThreshold={similarityThreshold}
            setSimilarityThreshold={setSimilarityThreshold}
          />
        </main>
      </div>

      {/* Slide-over Source Citation Drawer */}
      <CitationDrawer
        citation={selectedCitation}
        onClose={() => setSelectedCitation(null)}
      />
    </div>
  );
}
