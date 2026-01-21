export type AITask =
  | "sentiment"
  | "summarization"
  | "classification"
  | "semantic_analysis"
  | "generation"
  | "transformation"
  | "search"
  | "rag"
  | "structured_output";

export interface AIRequest {
  task: AITask;
  input: string;
  options?: Record<string, any>;
}

export interface AIProcessResponse {
  requestId: string;
  status: "pending" | "completed" | "error";
  result?: any;
  error?: string;
}

export interface AIStatusResponse {
  status: "pending" | "completed" | "error" | "not_found";
  requestId: string;
  result?: any;
  error?: string;
}
