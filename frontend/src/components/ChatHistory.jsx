import React from "react";

export default function ChatHistory({ messages }) {
  if (!messages || messages.length === 0) {
    return (
      <div className="bg-gray-50 rounded-lg p-8 text-center text-gray-500">
        <p className="text-4xl mb-2">💬</p>
        <p>No messages yet. Start translating to see your chat history.</p>
      </div>
    );
  }

  const getModeColor = (mode) => {
    switch (mode) {
      case "plain_english":
        return "bg-blue-50 border-blue-200";
      case "engineer":
        return "bg-purple-50 border-purple-200";
      case "sarcastic":
        return "bg-yellow-50 border-yellow-200";
      default:
        return "bg-gray-50 border-gray-200";
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        💭 Chat History
      </h3>

      <div className="space-y-4 max-h-96 overflow-y-auto">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`border rounded-lg p-3 ${getModeColor(msg.mode)}`}
          >
            <div className="flex justify-between items-start mb-2">
              <span className="text-xs font-semibold text-gray-600 uppercase">
                {msg.role}
              </span>
              {msg.mode && (
                <span className="text-xs text-gray-500">Mode: {msg.mode}</span>
              )}
            </div>
            <p className="text-sm text-gray-700">{msg.content}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
