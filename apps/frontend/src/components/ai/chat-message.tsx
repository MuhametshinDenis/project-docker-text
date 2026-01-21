"use client"

import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Loader2, User, Bot, CheckCircle2, XCircle } from "lucide-react"
import type { AITask } from "@/types/ai.type"
import { ResultFormatter } from "./result-formatter"

interface ChatMessageProps {
  role: "user" | "assistant"
  content: string
  task?: AITask
  status?: "pending" | "completed" | "error"
  result?: any
  timestamp?: Date
}

const TASK_LABELS: Record<AITask, string> = {
  sentiment: "Анализ тональности",
  summarization: "Суммаризация",
  classification: "Классификация",
  semantic_analysis: "Семантический анализ",
  generation: "Генерация",
  transformation: "Трансформация",
  search: "Поиск",
  rag: "RAG",
  structured_output: "Структурированный вывод",
}

export function ChatMessage({
  role,
  content,
  task,
  status,
  result,
  timestamp,
}: ChatMessageProps) {
  if (role === "user") {
    return (
      <div className="flex gap-4 py-6 px-4 md:px-8">
        <div className="flex flex-1 flex-col items-end gap-2">
          <div className="flex items-center gap-2">
            {task && (
              <Badge variant="secondary" className="text-xs">
                {TASK_LABELS[task]}
              </Badge>
            )}
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground">
              <User className="h-4 w-4" />
            </div>
          </div>
          <Card className="max-w-[85%] rounded-2xl rounded-tr-sm bg-muted/50 p-4">
            <p className="whitespace-pre-wrap text-sm leading-relaxed">{content}</p>
          </Card>
        </div>
      </div>
    )
  }

  return (
    <div className="flex gap-4 border-b border-border bg-background py-6 px-4 md:px-8">
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-primary text-primary-foreground">
        <Bot className="h-4 w-4" />
      </div>
      <div className="flex flex-1 flex-col gap-3">
        {status === "pending" && (
          <div className="flex items-center gap-2">
            <Loader2 className="h-4 w-4 animate-spin text-muted-foreground" />
            <span className="text-sm text-muted-foreground">Обработка...</span>
          </div>
        )}

        {status === "error" && (
          <div className="flex items-center gap-2 text-destructive">
            <XCircle className="h-4 w-4" />
            <span className="text-sm">Ошибка при обработке</span>
          </div>
        )}

        {status === "completed" && result && (
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4 text-green-500" />
              <span className="text-sm font-medium">Результат обработки</span>
            </div>
            <div className="rounded-lg border bg-muted/30 p-4">
              <ResultFormatter result={result} />
            </div>
          </div>
        )}

        {!status && content && (
          <p className="whitespace-pre-wrap text-sm leading-relaxed">{content}</p>
        )}
      </div>
    </div>
  )
}
