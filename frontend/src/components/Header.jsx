import React from "react";
import "./Header.css";

export default function Header() {
  return (
    <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white py-6 shadow-lg">
      <div className="container mx-auto px-4">
        <h1 className="text-4xl font-bold">🎭 Corporate Buzzword Translator</h1>
        <p className="text-blue-100 mt-2">
          Translate corporate jargon into plain English, engineer-speak, or
          sarcasm
        </p>
      </div>
    </header>
  );
}
