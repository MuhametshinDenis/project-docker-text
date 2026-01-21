"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { Skeleton } from "@/components/ui/skeleton"
import { CheckCircle2, XCircle, Loader2, AlertCircle } from "lucide-react"
import type { AIStatusResponse } from "@/types/ai.type"

interface AIResultDisplayProps {
  status: AIStatusResponse | null
  isLoading?: boolean
}

export function AIResultDisplay({ status, isLoading }: AIResultDisplayProps) {
  if (isLoading && !status) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Результат обработки</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-3/4" />
          <Skeleton className="h-32 w-full" />
        </CardContent>
      </Card>
    )
  }

  if (!status) {
    return null
  }

  const getStatusBadge = () => {
    switch (status.status) {
      case "completed":
        return (
          <Badge variant="default" className="bg-green-500">
            <CheckCircle2 className="mr-1 h-3 w-3" />
            Завершено
          </Badge>
        )
      case "pending":
        return (
          <Badge variant="secondary">
            <Loader2 className="mr-1 h-3 w-3 animate-spin" />
            В обработке
          </Badge>
        )
      case "error":
        return (
          <Badge variant="destructive">
            <XCircle className="mr-1 h-3 w-3" />
            Ошибка
          </Badge>
        )
      case "not_found":
        return (
          <Badge variant="outline">
            <AlertCircle className="mr-1 h-3 w-3" />
            Не найдено
          </Badge>
        )
      default:
        return null
    }
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Результат обработки</CardTitle>
          {getStatusBadge()}
        </div>
        <CardDescription>
          Request ID: {status.requestId}
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {status.status === "pending" && (
          <Alert>
            <Loader2 className="h-4 w-4 animate-spin" />
            <AlertTitle>Обработка...</AlertTitle>
            <AlertDescription>
              Задача обрабатывается. Пожалуйста, подождите...
            </AlertDescription>
          </Alert>
        )}

        {status.status === "error" && (
          <Alert variant="destructive">
            <XCircle className="h-4 w-4" />
            <AlertTitle>Ошибка обработки</AlertTitle>
            <AlertDescription>
              {status.error || "Произошла ошибка при обработке задачи"}
            </AlertDescription>
          </Alert>
        )}

        {status.status === "not_found" && (
          <Alert variant="destructive">
            <AlertCircle className="h-4 w-4" />
            <AlertTitle>Задача не найдена</AlertTitle>
            <AlertDescription>
              Задача с указанным ID не найдена в системе
            </AlertDescription>
          </Alert>
        )}

        {status.status === "completed" && status.result && (
          <div className="space-y-4">
            <div>
              <h4 className="mb-2 text-sm font-semibold">Результат:</h4>
              <div className="rounded-lg border bg-muted/50 p-4">
                <pre className="whitespace-pre-wrap break-words text-sm">
                  {typeof status.result === "string"
                    ? status.result
                    : JSON.stringify(status.result, null, 2)}
                </pre>
              </div>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
