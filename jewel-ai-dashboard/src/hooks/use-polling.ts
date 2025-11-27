// src/hooks/use-polling.ts
import { useQuery } from "@tanstack/react-query";
import { jewelApi } from "@/lib/api";
import { JobStatus } from "@/types/schema";

export const useJobPolling = (jobId: string | null) => {
  return useQuery({
    queryKey: ["job", jobId],
    queryFn: () => jewelApi.getJobStatus(jobId!),
    enabled: !!jobId, // Only run if we have an ID
    refetchInterval: (data) => {
      // Logic: Stop polling if completed or failed
      if (
        data?.state.data?.status === "completed" ||
        data?.state.data?.status === "failed"
      ) {
        return false;
      }
      return 3000; // Poll every 3 seconds
    },
    refetchIntervalInBackground: true,
  });
};
