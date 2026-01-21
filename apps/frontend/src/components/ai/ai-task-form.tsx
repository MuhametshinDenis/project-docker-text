"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Label } from "@/components/ui/label"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import type { AITask } from "@/types/ai.type"
import { Loader2, Send } from "lucide-react"

interface AITaskFormProps {
  onSubmit: (task: AITask, input: string, options?: Record<string, any>) => void
  isLoading?: boolean
}

const AI_TASKS: { value: AITask; label: string; description: string }[] = [
  {
    value: "sentiment",
    label: "Анализ тональности",
    description: "Определение эмоциональной окраски текста",
  },
  {
    value: "summarization",
    label: "Суммаризация",
    description: "Создание краткого содержания текста",
  },
  {
    value: "classification",
    label: "Классификация",
    description: "Отнесение текста к определенной категории",
  },
  {
    value: "semantic_analysis",
    label: "Семантический анализ",
    description: "Анализ смысла и тематики текста",
  },
  {
    value: "generation",
    label: "Генерация",
    description: "Генерация текста на основе запроса",
  },
  {
    value: "transformation",
    label: "Трансформация",
    description: "Преобразование текста (перефразирование и т.д.)",
  },
  {
    value: "search",
    label: "Поиск",
    description: "Поиск информации в тексте",
  },
  {
    value: "rag",
    label: "RAG",
    description: "Retrieval-Augmented Generation",
  },
  {
    value: "structured_output",
    label: "Структурированный вывод",
    description: "Извлечение структурированных данных из текста",
  },
]

export function AITaskForm({ onSubmit, isLoading = false }: AITaskFormProps) {
  const [task, setTask] = useState<AITask | "">("")
  const [input, setInput] = useState("")
  const [options, setOptions] = useState<Record<string, any>>({})

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (task && input.trim()) {
      onSubmit(task, input, options)
    }
  }

  const selectedTask = AI_TASKS.find((t) => t.value === task)

  return (
    <Card>
      <CardHeader>
        <CardTitle>AI Обработка текста</CardTitle>
        <CardDescription>
          Выберите тип задачи и введите текст для обработки
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="space-y-2">
            <Label htmlFor="task">Тип задачи</Label>
            <Select value={task} onValueChange={(value) => setTask(value as AITask)}>
              <SelectTrigger id="task">
                <SelectValue placeholder="Выберите тип задачи" />
              </SelectTrigger>
              <SelectContent>
                {AI_TASKS.map((t) => (
                  <SelectItem key={t.value} value={t.value}>
                    <div className="flex flex-col">
                      <span>{t.label}</span>
                      <span className="text-xs text-muted-foreground">
                        {t.description}
                      </span>
                    </div>
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            {selectedTask && (
              <p className="text-sm text-muted-foreground">
                {selectedTask.description}
              </p>
            )}
          </div>

          <div className="space-y-2">
            <Label htmlFor="input">Входной текст</Label>
            <Textarea
              id="input"
              placeholder="Введите текст для обработки..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              rows={6}
              required
              disabled={isLoading}
            />
            <p className="text-xs text-muted-foreground">
              {input.length} символов
            </p>
          </div>

          <Button type="submit" disabled={!task || !input.trim() || isLoading} className="w-full">
            {isLoading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Обработка...
              </>
            ) : (
              <>
                <Send className="mr-2 h-4 w-4" />
                Отправить на обработку
              </>
            )}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
