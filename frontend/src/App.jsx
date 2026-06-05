import React, { useState, useEffect } from "react";
import Header from "./components/Header";
import TranslationForm from "./components/TranslationForm";
import TranslationResult from "./components/TranslationResult";
import DocumentUpload from "./components/DocumentUpload";
import ChatHistory from "./components/ChatHistory";
import {
  createSession,
  translateText,
  getChatHistory,
  getSessionDocuments,
  healthCheck,
} from "./api";
import "./App.css";

export default function App() {
  const [sessionId, setSessionId] = useState(null);
  const [currentResult, setCurrentResult] = useState(null);
  const [chatMessages, setChatMessages] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [isHealthy, setIsHealthy] = useState(false);

  // Initialize session on mount
  useEffect(() => {
    const initSession = async () => {
      try {
        // Check backend health
        await healthCheck();
        setIsHealthy(true);

        // Create new session
        const session = await createSession(
          "Chat Session " + new Date().toLocaleTimeString(),
        );
        setSessionId(session.session_id);
      } catch (err) {
        setError(
          "Failed to connect to backend. Ensure the FastAPI server is running on localhost:8000",
        );
        console.error(err);
      }
    };

    initSession();
  }, []);

  // Load chat history when session changes
  useEffect(() => {
    if (!sessionId) return;

    const loadChatHistory = async () => {
      try {
        const data = await getChatHistory(sessionId, 50);
        setChatMessages(data.messages);
      } catch (err) {
        console.error("Failed to load chat history:", err);
      }
    };

    loadChatHistory();
  }, [sessionId]);

  const handleTranslate = async (text, mode, useContext) => {
    setLoading(true);
    setError(null);

    try {
      const result = await translateText(text, mode, sessionId, useContext);
      setCurrentResult(result);

      // Reload chat history
      const data = await getChatHistory(sessionId, 50);
      setChatMessages(data.messages);
    } catch (err) {
      setError(err.detail || "Translation failed");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleUploadSuccess = async (result) => {
    // Reload documents
    try {
      const data = await getSessionDocuments(sessionId);
      setDocuments(data.documents);
    } catch (err) {
      console.error("Failed to load documents:", err);
    }
  };

  if (!isHealthy) {
    return (
      <div className="min-h-screen bg-red-50 flex items-center justify-center">
        <div className="bg-white rounded-lg shadow-lg p-8 max-w-md text-center">
          <p className="text-4xl mb-4">❌</p>
          <h1 className="text-2xl font-bold text-gray-800 mb-2">
            Connection Error
          </h1>
          <p className="text-gray-600 mb-4">{error}</p>
          <p className="text-sm text-gray-500">
            Make sure the FastAPI server is running:
            <code className="block bg-gray-100 p-2 mt-2 rounded">
              python -m uvicorn main:app --reload
            </code>
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <Header />

      <div className="container mx-auto px-4 py-8">
        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main content */}
          <div className="lg:col-span-2">
            <TranslationForm onTranslate={handleTranslate} loading={loading} />
            {currentResult && <TranslationResult result={currentResult} />}
            <DocumentUpload
              sessionId={sessionId}
              onUploadSuccess={handleUploadSuccess}
              disabled={loading}
            />
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            <ChatHistory messages={chatMessages} />

            {documents.length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-lg font-semibold text-gray-800 mb-4">
                  📚 Uploaded Documents
                </h3>
                <div className="space-y-2">
                  {documents.map((doc, idx) => (
                    <div
                      key={idx}
                      className="bg-gray-50 p-2 rounded border border-gray-200 text-sm"
                    >
                      <p className="font-medium text-gray-700">
                        {doc.filename}
                      </p>
                      <p className="text-xs text-gray-500">
                        {doc.extracted_buzzwords?.length || 0} buzzwords
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer className="bg-gray-800 text-gray-400 py-6 mt-12">
        <div className="container mx-auto px-4 text-center text-sm">
          <p>
            Corporate Buzzword Translator AI © 2026 | Powered by OpenAI, Qdrant,
            and FastAPI
          </p>
        </div>
      </footer>
    </div>
  );
}
