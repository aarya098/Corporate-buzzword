import React, { useState } from "react";
import { uploadDocument } from "../api";

export default function DocumentUpload({
  sessionId,
  onUploadSuccess,
  disabled,
}) {
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);
  const [error, setError] = useState(null);

  const handleUpload = async (file) => {
    if (!file) return;

    const validTypes = [".txt", ".pdf", ".docx"];
    const ext = "." + file.name.split(".").pop().toLowerCase();

    if (!validTypes.includes(ext)) {
      setError(`Invalid file type. Allowed: ${validTypes.join(", ")}`);
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("File too large. Max size: 10 MB");
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const result = await uploadDocument(sessionId, file);
      onUploadSuccess(result);
    } catch (err) {
      setError(err.detail || "Failed to upload document");
    } finally {
      setUploading(false);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUpload(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        📄 Upload Document
      </h3>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-4">
          {error}
        </div>
      )}

      <div
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-lg p-8 text-center transition ${
          dragActive
            ? "border-blue-500 bg-blue-50"
            : "border-gray-300 hover:border-gray-400"
        } ${disabled || uploading ? "opacity-50 cursor-not-allowed" : "cursor-pointer"}`}
      >
        <input
          type="file"
          id="file-upload"
          onChange={(e) => handleUpload(e.target.files?.[0])}
          disabled={disabled || uploading}
          accept=".txt,.pdf,.docx"
          className="hidden"
        />

        <label htmlFor="file-upload" className="cursor-pointer">
          <div className="text-4xl mb-2">📤</div>
          <p className="font-medium text-gray-700">
            {uploading ? "Uploading..." : "Drag and drop your file here"}
          </p>
          <p className="text-sm text-gray-500">or click to browse</p>
          <p className="text-xs text-gray-400 mt-2">
            Supported: TXT, PDF, DOCX (max 10 MB)
          </p>
        </label>
      </div>

      <p className="text-xs text-gray-500 mt-3">
        Uploaded files will be analyzed for buzzwords and added to your
        knowledge base.
      </p>
    </div>
  );
}
