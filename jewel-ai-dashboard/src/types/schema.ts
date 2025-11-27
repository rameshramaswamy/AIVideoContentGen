// src/types/schema.ts

export type JobStatus = "pending" | "processing" | "completed" | "failed";

export interface GenerationJob {
  job_id: string;
  project_id: string;
  status: JobStatus;
  prompt_text: string;
  result_url?: string;
  cost_in_credits?: number;
  error_message?: string;
}

export interface CreateJobRequest {
  project_id: string;
  prompt: string;
  asset_s3_key: string;
}

export interface UploadURLResponse {
  upload_url: string; // The S3 Presigned URL
  s3_key: string; // The key to send to backend
}
