import { apiInstance } from "./api-instance";
import type { AIRequest, AIProcessResponse, AIStatusResponse } from "@/types/ai.type";

export const aiApi = {
  /**
   * Отправляет задачу на обработку в AI сервис
   */
  process: async (request: AIRequest): Promise<AIProcessResponse> => {
    const response = await apiInstance.post<AIProcessResponse>(
      "/v1/ai/process",
      request
    );
    return response.data;
  },

  /**
   * Получает статус задачи по requestId
   */
  getStatus: async (requestId: string): Promise<AIStatusResponse> => {
    const response = await apiInstance.get<AIStatusResponse>(
      `/v1/ai/status/${requestId}`
    );
    return response.data;
  },
};
