"use client"

interface ResultFormatterProps {
  result: any
}

export function ResultFormatter({ result }: ResultFormatterProps) {
  if (!result) return null

  // Если результат - строка, просто показываем её
  if (typeof result === "string") {
    return <p className="whitespace-pre-wrap leading-relaxed">{result}</p>
  }

  // Если результат - объект, форматируем красиво
  if (typeof result === "object") {
    // Проверяем, есть ли специальные поля для красивого отображения
    if (result.text || result.content || result.answer) {
      return (
        <div className="space-y-2">
          <p className="whitespace-pre-wrap leading-relaxed">
            {result.text || result.content || result.answer}
          </p>
        </div>
      )
    }

    // Если есть sentiment результат
    if (result.sentiment) {
      return (
        <div className="space-y-3">
          <div className="flex items-center gap-2">
            <span className="font-medium">Тональность:</span>
            <span className={`px-2 py-1 rounded text-sm ${
              result.sentiment === "positive" 
                ? "bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200"
                : result.sentiment === "negative"
                ? "bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200"
                : "bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200"
            }`}>
              {result.sentiment === "positive" ? "Позитивная" : 
               result.sentiment === "negative" ? "Негативная" : "Нейтральная"}
            </span>
          </div>
          {result.confidence && (
            <div>
              <span className="font-medium">Уверенность: </span>
              <span>{(result.confidence * 100).toFixed(1)}%</span>
            </div>
          )}
          {result.explanation && (
            <div className="mt-2 p-3 rounded-lg bg-muted/50">
              <p className="text-sm">{result.explanation}</p>
            </div>
          )}
        </div>
      )
    }

    // Если есть summary результат
    if (result.summary) {
      return (
        <div className="space-y-2">
          <div className="font-medium mb-2">Краткое содержание:</div>
          <p className="whitespace-pre-wrap leading-relaxed">{result.summary}</p>
          {result.keyPoints && Array.isArray(result.keyPoints) && (
            <div className="mt-4">
              <div className="font-medium mb-2">Ключевые моменты:</div>
              <ul className="list-disc list-inside space-y-1">
                {result.keyPoints.map((point: string, index: number) => (
                  <li key={index} className="text-sm">{point}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )
    }

    // Если есть classification результат
    if (result.category || result.class) {
      return (
        <div className="space-y-3">
          <div>
            <span className="font-medium">Категория: </span>
            <span>{result.category || result.class}</span>
          </div>
          {result.confidence && (
            <div>
              <span className="font-medium">Уверенность: </span>
              <span>{(result.confidence * 100).toFixed(1)}%</span>
            </div>
          )}
          {result.categories && Array.isArray(result.categories) && (
            <div>
              <div className="font-medium mb-2">Все категории:</div>
              <div className="flex flex-wrap gap-2">
                {result.categories.map((cat: any, index: number) => (
                  <span
                    key={index}
                    className="px-2 py-1 rounded bg-muted text-sm"
                  >
                    {typeof cat === "string" ? cat : cat.name || cat.label}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )
    }

    // Если есть topics (семантический анализ)
    if (result.topics && Array.isArray(result.topics)) {
      return (
        <div className="space-y-3">
          <div className="font-medium">Темы:</div>
          <div className="space-y-2">
            {result.topics.map((topic: any, index: number) => (
              <div key={index} className="p-3 rounded-lg bg-muted/50">
                {typeof topic === "string" ? (
                  <p>{topic}</p>
                ) : (
                  <>
                    {topic.name && <p className="font-medium">{topic.name}</p>}
                    {topic.description && (
                      <p className="text-sm text-muted-foreground mt-1">
                        {topic.description}
                      </p>
                    )}
                    {topic.score && (
                      <p className="text-xs text-muted-foreground mt-1">
                        Релевантность: {(topic.score * 100).toFixed(1)}%
                      </p>
                    )}
                  </>
                )}
              </div>
            ))}
          </div>
        </div>
      )
    }

    // Если есть data (структурированный вывод)
    if (result.data) {
      return (
        <div className="space-y-3">
          {Array.isArray(result.data) ? (
            <div className="space-y-2">
              {result.data.map((item: any, index: number) => (
                <div key={index} className="p-3 rounded-lg border">
                  {typeof item === "object" ? (
                    <pre className="text-sm whitespace-pre-wrap">
                      {JSON.stringify(item, null, 2)}
                    </pre>
                  ) : (
                    <p>{item}</p>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="p-3 rounded-lg border">
              <pre className="text-sm whitespace-pre-wrap">
                {JSON.stringify(result.data, null, 2)}
              </pre>
            </div>
          )}
        </div>
      )
    }

    // Если есть error
    if (result.error) {
      return (
        <div className="p-3 rounded-lg bg-destructive/10 text-destructive">
          <p className="font-medium">Ошибка:</p>
          <p className="text-sm mt-1">{result.error}</p>
        </div>
      )
    }

    // Если есть metadata, показываем основное содержимое
    if (result.result) {
      return <ResultFormatter result={result.result} />
    }

    // По умолчанию показываем JSON, но красиво
    return (
      <div className="space-y-2">
        {Object.entries(result).map(([key, value]) => (
          <div key={key} className="p-2 rounded border">
            <div className="font-medium text-sm mb-1">{key}:</div>
            <div className="text-sm">
              {typeof value === "object" ? (
                <pre className="whitespace-pre-wrap text-xs">
                  {JSON.stringify(value, null, 2)}
                </pre>
              ) : (
                <span>{String(value)}</span>
              )}
            </div>
          </div>
        ))}
      </div>
    )
  }

  // Для других типов
  return <p>{String(result)}</p>
}
