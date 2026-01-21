"use client"

import { useState, useEffect, useRef } from "react"
import { ChatMessage } from "@/components/ai/chat-message"
import { ChatInput } from "@/components/ai/chat-input"
import { aiApi } from "@/api/ai.api"
import type { AITask, AIProcessResponse, AIStatusResponse } from "@/types/ai.type"
import { Sparkles } from "lucide-react"
import { UserMenu } from "@/components/auth/user-menu"

const POLLING_INTERVAL = 2000 // 2 секунды
const MAX_POLLING_ATTEMPTS = 60 // максимум 2 минуты

interface Message {
  id: string
  role: "user" | "assistant"
  content: string
  task?: AITask
  status?: "pending" | "completed" | "error"
  result?: any
  timestamp: Date
}

export default function HomePage() {
  const [messages, setMessages] = useState<Message[]>([])
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const pollingTimeoutsRef = useRef<Map<string, NodeJS.Timeout>>(new Map())

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // Очистка polling при размонтировании
  useEffect(() => {
    return () => {
      pollingTimeoutsRef.current.forEach((timeout) => clearTimeout(timeout))
      pollingTimeoutsRef.current.clear()
    }
  }, [])

  const handleSubmit = async (task: AITask, input: string, options?: Record<string, any>) => {
    const userMessageId = `user-${Date.now()}-${Math.random()}`
    const userMessage: Message = {
      id: userMessageId,
      role: "user",
      content: input,
      task,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])

    const assistantMessageId = `assistant-${Date.now()}-${Math.random()}`
    const assistantMessage: Message = {
      id: assistantMessageId,
      role: "assistant",
      content: "",
      status: "pending",
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, assistantMessage])

    try {
      const response: AIProcessResponse = await aiApi.process({
        task,
        input,
        options,
      })

      // Если задача уже обработана, сразу показываем результат
      if (response.status === "completed") {
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === assistantMessageId
              ? {
                  ...msg,
                  status: "completed",
                  result: response.result,
                }
              : msg
          )
        )
        return
      }

      // Если задача в обработке, начинаем polling
      if (response.status === "pending") {
        startPolling(response.requestId, assistantMessageId)
      }
    } catch (err: any) {
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantMessageId
            ? {
                ...msg,
                status: "error",
                content: err.response?.data?.message || err.message || "Ошибка при отправке запроса",
              }
            : msg
        )
      )
    }
  }

  const startPolling = (requestId: string, messageId: string) => {
    let attempts = 0

    const poll = async () => {
      try {
        const statusResponse = await aiApi.getStatus(requestId)

        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === messageId
              ? {
                  ...msg,
                  status: statusResponse.status,
                  result: statusResponse.result,
                  content: statusResponse.error || "",
                }
              : msg
          )
        )

        // Если задача завершена или произошла ошибка, останавливаем polling
        if (statusResponse.status === "completed" || statusResponse.status === "error") {
          pollingTimeoutsRef.current.delete(messageId)
          return
        }

        // Если задача не найдена, останавливаем polling
        if (statusResponse.status === "not_found") {
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === messageId
                ? {
                    ...msg,
                    status: "error",
                    content: "Задача не найдена в системе",
                  }
                : msg
            )
          )
          pollingTimeoutsRef.current.delete(messageId)
          return
        }

        // Продолжаем polling
        attempts++
        if (attempts >= MAX_POLLING_ATTEMPTS) {
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === messageId
                ? {
                    ...msg,
                    status: "error",
                    content: "Превышено время ожидания ответа",
                  }
                : msg
            )
          )
          pollingTimeoutsRef.current.delete(messageId)
          return
        }

        const timeout = setTimeout(poll, POLLING_INTERVAL)
        pollingTimeoutsRef.current.set(messageId, timeout)
      } catch (err: any) {
        setMessages((prev) =>
          prev.map((msg) =>
            msg.id === messageId
              ? {
                  ...msg,
                  status: "error",
                  content: err.response?.data?.message || err.message || "Ошибка при получении статуса",
                }
              : msg
          )
        )
        pollingTimeoutsRef.current.delete(messageId)
      }
    }

    // Начинаем polling через небольшую задержку
    const timeout = setTimeout(poll, POLLING_INTERVAL)
    pollingTimeoutsRef.current.set(messageId, timeout)
  }

  return (
    <div className="flex h-full flex-col">
      {/* Header */}
      <div className="border-b border-border bg-background">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-3 px-4 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <h1 className="text-lg font-semibold">AI Ассистент</h1>
              <p className="text-xs text-muted-foreground">
                Обработка текста с помощью искусственного интеллекта
              </p>
            </div>
          </div>
          <UserMenu />
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto">
        {messages.length === 0 ? (
          <div className="flex h-full items-center justify-center">
            <div className="text-center space-y-4 max-w-md px-4">
              <div className="flex justify-center">
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10">
                  <Sparkles className="h-8 w-8 text-primary" />
                </div>
              </div>
              <div>
                <h2 className="text-xl font-semibold">Добро пожаловать!</h2>
                <p className="mt-2 text-sm text-muted-foreground">
                  Выберите тип задачи и начните обработку текста с помощью AI
                </p>
              </div>
            </div>
          </div>
        ) : (
          <div className="mx-auto max-w-3xl">
            {messages.map((message) => (
              <ChatMessage
                key={message.id}
                role={message.role}
                content={message.content}
                task={message.task}
                status={message.status}
                result={message.result}
                timestamp={message.timestamp}
              />
            ))}
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Input */}
      <ChatInput onSubmit={handleSubmit} />
    </div>
  )
}
