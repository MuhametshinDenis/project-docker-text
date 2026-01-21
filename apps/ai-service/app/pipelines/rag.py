from app.pipelines.base import BasePipeline
from typing import Dict, Any, List


class RAGPipeline(BasePipeline):
    """
    Пайплайн RAG (Retrieval-Augmented Generation) согласно ТЗ:
    - Поиск релевантной информации в документах
    - Генерация ответов на основе найденной информации
    - Указание источников информации
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "rag"
            }
        
        try:
            # Этап 1: Retrieval - поиск релевантной информации
            documents = options.get("documents", [])
            if not documents:
                return {
                    "error": "No documents provided for RAG",
                    "task": "rag"
                }
            
            retrieved_context = self._retrieve(text, documents, options)
            
            # Этап 2: Augmentation - обогащение контекста
            augmented_context = self._augment(text, retrieved_context, options)
            
            # Этап 3: Generation - генерация ответа
            generated_answer = self._generate(text, augmented_context, options)
            
            result = {
                "answer": generated_answer,
                "context_used": retrieved_context.get("context", "")[:500],
                "sources": retrieved_context.get("sources", []),
                "retrieval_score": retrieved_context.get("score", 0.0),
                "type": "rag"
            }
            
            explanation = self._explain(result)
            
            return self._format_output(
                result=result,
                task="rag",
                input_text=text,
                explanation=explanation,
                confidence=retrieved_context.get("score", 0.75),
                sources=retrieved_context.get("sources", [])
            )
        except Exception as e:
            return {
                "error": f"Error processing RAG: {str(e)}",
                "task": "rag"
            }

    def _retrieve(self, query: str, documents: List[str], options: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieval: поиск релевантной информации"""
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        retrieved_docs = []
        sources = []
        
        for i, doc in enumerate(documents):
            doc_text = str(doc).lower()
            doc_words = set(doc_text.split())
            
            # Простая метрика релевантности (в реальной реализации - векторный поиск)
            common_words = query_words & doc_words
            if common_words:
                relevance = len(common_words) / max(len(query_words), 1)
                
                if relevance > 0.1:  # Порог релевантности
                    retrieved_docs.append({
                        "document_id": i + 1,
                        "content": str(doc)[:500],
                        "relevance": round(relevance, 4)
                    })
                    sources.append({
                        "source_id": i + 1,
                        "excerpt": str(doc)[:200],
                        "relevance": round(relevance, 4)
                    })
        
        # Сортируем по релевантности
        retrieved_docs.sort(key=lambda x: x["relevance"], reverse=True)
        sources.sort(key=lambda x: x["relevance"], reverse=True)
        
        # Берем топ-3 наиболее релевантных документа
        top_docs = retrieved_docs[:3]
        context = " ".join([doc["content"] for doc in top_docs])
        avg_score = sum(doc["relevance"] for doc in top_docs) / max(len(top_docs), 1)
        
        return {
            "context": context,
            "sources": sources[:3],
            "retrieved_count": len(top_docs),
            "score": round(avg_score, 4)
        }

    def _augment(self, query: str, context: Dict[str, Any], options: Dict[str, Any]) -> str:
        """Augmentation: обогащение контекста"""
        # Объединяем запрос и найденный контекст
        retrieved_text = context.get("context", "")
        
        # Формируем обогащенный контекст для генерации
        augmented = f"Запрос: {query}\n\nКонтекст из документов:\n{retrieved_text}"
        
        return augmented

    def _generate(self, query: str, augmented_context: str, options: Dict[str, Any]) -> str:
        """Generation: генерация ответа на основе контекста"""
        # В реальной реализации здесь будет языковая модель для генерации
        # Для MVP используем простую логику
        
        max_length = options.get("max_length", 200)
        
        # Простая генерация на основе контекста
        # В реальной реализации здесь будет вызов языковой модели
        answer = f"На основе предоставленных документов: {augmented_context[:max_length]}..."
        
        return answer

    def _explain(self, result: Dict[str, Any]) -> str:
        """Объяснение результата RAG"""
        sources_count = len(result.get("sources", []))
        score = result.get("retrieval_score", 0)
        
        return (
            f"Ответ сгенерирован на основе {sources_count} релевантных документов "
            f"с оценкой релевантности {score:.2%}. "
            "Источники указаны в поле 'sources'."
        )
