// src/components/wizard/AssetUploader.tsx
import React, { useState } from "react";
import { jewelApi } from "@/lib/api";
import { UploadCloud, CheckCircle, Loader2 } from "lucide-react";

interface Props {
  onUploadComplete: (s3Key: string) => void;
}

export const AssetUploader: React.FC<Props> = ({ onUploadComplete }) => {
  const [uploading, setUploading] = useState(false);
  const [uploaded, setUploaded] = useState(false);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    try {
      setUploading(true);

      // Step 1: Get URL from Python Backend
      // Note: In a real app, use a unique ID for filename to prevent overwrites
      const { upload_url, s3_key } = await jewelApi.getUploadUrl(file.name);

      // Step 2: Upload to AWS S3
      await jewelApi.uploadToS3(upload_url, file);

      setUploaded(true);
      onUploadComplete(s3_key);
    } catch (err) {
      console.error("Upload failed", err);
      alert("Upload failed. See console.");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="border-2 border-dashed border-gray-300 rounded-lg p-10 text-center hover:bg-gray-50 transition">
      {uploading ? (
        <div className="flex flex-col items-center">
          <Loader2 className="animate-spin h-10 w-10 text-blue-500" />
          <p className="mt-2 text-sm text-gray-500">
            Uploading to Secure Vault...
          </p>
        </div>
      ) : uploaded ? (
        <div className="flex flex-col items-center text-green-600">
          <CheckCircle className="h-10 w-10" />
          <p className="mt-2 font-medium">Asset Ready</p>
        </div>
      ) : (
        <label className="cursor-pointer flex flex-col items-center">
          <UploadCloud className="h-10 w-10 text-gray-400" />
          <span className="mt-2 text-sm text-gray-600">
            Click to upload Jewelry Photo (JPG/PNG)
          </span>
          <input
            type="file"
            className="hidden"
            accept="image/*"
            onChange={handleFileChange}
          />
        </label>
      )}
    </div>
  );
};
