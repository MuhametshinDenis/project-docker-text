"use client"

import { useState, useRef, useEffect } from "react"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import type { AITask } from "@/types/ai.type"
import { Send } from "lucide-react"

interface ChatInputProps {
  onSubmit: (task: AITask, input: string, options?: Record<string, any>) => void
}

const AI_TASKS: { value: AITask; label: string }[] = [
  { value: "sentiment", label: "Анализ тональности" },
  { value: "summarization", label: "Суммаризация" },
  { value: "classification", label: "Классификация" },
  { value: "semantic_analysis", label: "Семантический анализ" },
  { value: "generation", label: "Генерация" },
  { value: "transformation", label: "Трансформация" },
  { value: "search", label: "Поиск" },
  { value: "rag", label: "RAG" },
  { value: "structured_output", label: "Структурированный вывод" },
]

export function ChatInput({ onSubmit }: ChatInputProps) {
  const [task, setTask] = useState<AITask | "">("")
  const [input, setInput] = useState("")
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Автоматическое изменение размера textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto"
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`
    }
  }, [input])

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (task && input.trim()) {
      const currentInput = input.trim()
      onSubmit(task, currentInput)
      setInput("")
      setTask("") // Сбрасываем выбор задачи для следующего запроса
      if (textareaRef.current) {
        textareaRef.current.style.height = "auto"
      }
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      handleSubmit(e)
    }
  }

  return (
    <div className="border-t border-border bg-background">
      <div className="mx-auto max-w-3xl px-4 py-4">
        <form onSubmit={handleSubmit} className="space-y-3">
          <Select
            value={task}
            onValueChange={(value) => setTask(value as AITask)}
          >
            <SelectTrigger className="h-9 w-full sm:w-48">
              <SelectValue placeholder="Выберите тип задачи" />
            </SelectTrigger>
            <SelectContent>
              {AI_TASKS.map((t) => (
                <SelectItem key={t.value} value={t.value}>
                  {t.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <div className="relative flex items-end">
            <Textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={task ? "Введите ваш запрос... (Shift+Enter для новой строки)" : "Сначала выберите тип задачи"}
              disabled={!task}
              className="min-h-[60px] max-h-[200px] resize-none pr-12"
              rows={1}
            />
            <Button
              type="submit"
              size="icon"
              disabled={!task || !input.trim()}
              className="absolute bottom-2 right-2 h-8 w-8 shrink-0"
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
          <p className="text-xs text-muted-foreground">
            Нажмите Enter для отправки, Shift+Enter для новой строки
          </p>
        </form>
      </div>
    </div>
  )
}
