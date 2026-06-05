import React, { useState } from "react";

export default function TranslationForm({ onTranslate, loading }) {
  const [text, setText] = useState("");
  const [mode, setMode] = useState("plain_english");
  const [useContext, setUseContext] = useState(true);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (text.trim()) {
      onTranslate(text, mode, useContext);
      setText("");
    }
  };

  const examples = {
    plain_english:
      "We need to leverage cross-functional synergies to drive stakeholder value.",
    engineer:
      "Let's circle back on this action item and touch base with stakeholders.",
    sarcastic:
      "We're implementing a best-of-breed solution to optimize our core competencies.",
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Enter corporate text to translate
          </label>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder={examples[mode]}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none"
            rows="4"
            disabled={loading}
          />
          <p className="text-xs text-gray-500 mt-1">
            Max 10,000 characters. All text is sanitized for security.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Translation Mode
            </label>
            <select
              value={mode}
              onChange={(e) => setMode(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            >
              <option value="plain_english">📝 Plain English</option>
              <option value="engineer">👨‍💻 Engineer Mode</option>
              <option value="sarcastic">😏 Sarcastic Mode</option>
            </select>
          </div>

          <div className="flex items-end">
            <label className="flex items-center space-x-2 text-sm text-gray-700">
              <input
                type="checkbox"
                checked={useContext}
                onChange={(e) => setUseContext(e.target.checked)}
                className="rounded"
                disabled={loading}
              />
              <span>Use retrieved context (RAG)</span>
            </label>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading || !text.trim()}
          className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium py-2 px-4 rounded-lg transition"
        >
          {loading ? "Translating..." : "Translate"}
        </button>
      </form>
    </div>
  );
}
