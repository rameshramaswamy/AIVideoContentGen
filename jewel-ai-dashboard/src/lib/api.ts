// src/lib/api.ts
import axios from "axios";
import {
  CreateJobRequest,
  GenerationJob,
  UploadURLResponse,
} from "@/types/schema";

// Point to the Python Backend
const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    "Content-Type": "application/json",
  },
});

export const jewelApi = {
  // 1. Get Presigned URL for S3 Upload
  getUploadUrl: async (filename: string): Promise<UploadURLResponse> => {
    // Requires a new endpoint in Python backend: /assets/presigned
    const { data } = await api.post<UploadURLResponse>("/assets/presigned", {
      filename,
    });
    return data;
  },

  // 2. Upload file directly to S3 (Bypassing backend for speed)
  uploadToS3: async (uploadUrl: string, file: File) => {
    await axios.put(uploadUrl, file, {
      headers: { "Content-Type": file.type },
    });
  },

  // 3. Start Generation Job
  createJob: async (payload: CreateJobRequest): Promise<GenerationJob> => {
    const { data } = await api.post<GenerationJob>(
      "/generation/create",
      payload
    );
    return data;
  },

  // 4. Check Status
  getJobStatus: async (jobId: string): Promise<GenerationJob> => {
    const { data } = await api.get<GenerationJob>(`/generation/${jobId}`);
    return data;
  },
};
