import React from "react";

export default function TranslationResult({ result }) {
  if (!result) return null;

  const modeEmoji = {
    plain_english: "📝",
    engineer: "👨‍💻",
    sarcastic: "😏",
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-800 mb-3">
          {modeEmoji[result.mode]} Translation Result
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
          <div>
            <p className="text-xs font-medium text-gray-500 uppercase mb-1">
              Original
            </p>
            <div className="bg-gray-50 p-3 rounded border border-gray-200">
              <p className="text-gray-700 text-sm">{result.original_text}</p>
            </div>
          </div>
          <div>
            <p className="text-xs font-medium text-gray-500 uppercase mb-1">
              Translation
            </p>
            <div className="bg-blue-50 p-3 rounded border border-blue-200">
              <p className="text-gray-800 text-sm font-medium">
                {result.translated_text}
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center justify-between text-sm text-gray-600">
          <span>
            Confidence:{" "}
            <span className="font-semibold">
              {(result.confidence_score * 100).toFixed(0)}%
            </span>
          </span>
          <span className="text-xs text-gray-500">
            {new Date(result.timestamp).toLocaleTimeString()}
          </span>
        </div>
      </div>

      {result.retrieved_terms && result.retrieved_terms.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <p className="text-xs font-medium text-gray-500 uppercase mb-2">
            Retrieved Context
          </p>
          <div className="space-y-2">
            {result.retrieved_terms.map((term, idx) => (
              <div
                key={idx}
                className="bg-green-50 p-2 rounded border border-green-200 text-sm"
              >
                <span className="font-semibold text-green-700">
                  "{term.buzzword}"
                </span>
                <span className="text-gray-600"> → {term.plain_english}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
