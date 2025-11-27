// src/app/dashboard/page.tsx
"use client";

import React, { useState } from "react";
import { AssetUploader } from "@/components/wizard/AssetUploader";
import { jewelApi } from "@/lib/api";
import { useJobPolling } from "@/hooks/use-polling";
import { Loader2, Play } from "lucide-react";

export default function Dashboard() {
  const [s3Key, setS3Key] = useState<string | null>(null);
  const [prompt, setPrompt] = useState("");
  const [activeJobId, setActiveJobId] = useState<string | null>(null);

  // Hook handles the polling automatically
  const { data: job, isLoading } = useJobPolling(activeJobId);

  const handleGenerate = async () => {
    if (!s3Key || !prompt) return;
    try {
      const res = await jewelApi.createJob({
        project_id: "demo_project", // Hardcoded for MVP
        prompt: prompt,
        asset_s3_key: s3Key,
      });
      setActiveJobId(res.job_id);
    } catch (error) {
      alert("Failed to start generation");
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-8">
      <h1 className="text-3xl font-bold mb-8 text-gray-800">JewelAI Studio</h1>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* LEFT COLUMN: Input */}
        <div className="space-y-6">
          {/* Step 1: Upload */}
          <div className="bg-white p-6 rounded-xl shadow-sm border">
            <h2 className="text-lg font-semibold mb-4">1. Upload Product</h2>
            <AssetUploader onUploadComplete={setS3Key} />
          </div>

          {/* Step 2: Configure */}
          <div className="bg-white p-6 rounded-xl shadow-sm border">
            <h2 className="text-lg font-semibold mb-4">2. Design Story</h2>
            <textarea
              className="w-full border rounded p-3 h-32 focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="Describe the video... e.g. 'Slow rotation, sparkles, space background'"
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
            />
            <button
              onClick={handleGenerate}
              disabled={!s3Key || !prompt || !!activeJobId}
              className={`mt-4 w-full py-3 rounded-lg font-medium text-white transition
                ${
                  !s3Key || !prompt
                    ? "bg-gray-300 cursor-not-allowed"
                    : "bg-blue-600 hover:bg-blue-700"
                }
              `}
            >
              {activeJobId ? "Processing..." : "Generate Trailer"}
            </button>
          </div>
        </div>

        {/* RIGHT COLUMN: Preview */}
        <div className="bg-gray-900 rounded-xl p-6 flex flex-col items-center justify-center min-h-[400px] text-white">
          {!activeJobId ? (
            <div className="text-center text-gray-400">
              <Play className="h-12 w-12 mx-auto mb-2 opacity-50" />
              <p>Your AI video will appear here</p>
            </div>
          ) : job?.status === "completed" && job.result_url ? (
            <video
              src={job.result_url}
              controls
              autoPlay
              loop
              className="w-full rounded-lg shadow-2xl"
            />
          ) : (
            <div className="text-center">
              <Loader2 className="h-12 w-12 animate-spin mx-auto mb-4 text-blue-400" />
              <h3 className="text-xl font-medium">Generating Magic...</h3>
              <p className="text-gray-400 mt-2 text-sm">
                {job?.status === "processing"
                  ? "Rendering Physics & Light..."
                  : "Queued"}
              </p>
            </div>
          )}

          {/* Error State */}
          {job?.status === "failed" && (
            <div className="text-red-400 text-center">
              <p className="font-bold">Generation Failed</p>
              <p className="text-sm">{job.error_message}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
