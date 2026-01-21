from app.services.model_service import model_service
from app.pipelines.base import BasePipeline
from typing import Dict, Any


class SummarizationPipeline(BasePipeline):
    """
    Пайплайн суммаризации согласно ТЗ:
    - Краткая суммаризация
    - Детальная суммаризация
    - Структурированная суммаризация
    - Сравнительная суммаризация нескольких источников
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "summarization"
            }
        
        summary_type = options.get("type", "short")  # short, detailed, structured, comparative
        
        try:
            if summary_type == "short":
                result = self._short_summarization(text, options)
            elif summary_type == "detailed":
                result = self._detailed_summarization(text, options)
            elif summary_type == "structured":
                result = self._structured_summarization(text, options)
            elif summary_type == "comparative":
                result = self._comparative_summarization(text, options)
            else:
                result = self._short_summarization(text, options)
            
            explanation = self._explain(summary_type, len(text), len(result.get("summary", "")))
            
            return self._format_output(
                result=result,
                task="summarization",
                input_text=text,
                explanation=explanation,
                confidence=0.85  # Базовая уверенность для суммаризации
            )
        except Exception as e:
            return {
                "error": f"Error processing summarization: {str(e)}",
                "task": "summarization"
            }

    def _short_summarization(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Краткая суммаризация"""
        max_len = options.get("max_length", 50)
        min_len = options.get("min_length", 20)
        
        summary = model_service.summarizer(
            text,
            max_length=max_len,
            min_length=min_len
        )
        
        return {
            "summary": summary[0]["summary_text"] if isinstance(summary, list) else summary.get("summary_text", ""),
            "type": "short",
            "compression_ratio": round(len(text) / max(len(summary[0]["summary_text"]), 1), 2) if isinstance(summary, list) else 0
        }

    def _detailed_summarization(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Детальная суммаризация"""
        max_len = options.get("max_length", 150)
        min_len = options.get("min_length", 50)
        
        summary = model_service.summarizer(
            text,
            max_length=max_len,
            min_length=min_len
        )
        
        return {
            "summary": summary[0]["summary_text"] if isinstance(summary, list) else summary.get("summary_text", ""),
            "type": "detailed",
            "compression_ratio": round(len(text) / max(len(summary[0]["summary_text"]), 1), 2) if isinstance(summary, list) else 0
        }

    def _structured_summarization(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Структурированная суммаризация"""
        # Сначала получаем базовую суммаризацию
        summary = model_service.summarizer(
            text,
            max_length=100,
            min_length=30
        )
        
        summary_text = summary[0]["summary_text"] if isinstance(summary, list) else summary.get("summary_text", "")
        
        # Разбиваем на ключевые пункты
        sentences = summary_text.split('. ')
        key_points = [s.strip() + '.' for s in sentences if len(s.strip()) > 10][:5]
        
        return {
            "summary": summary_text,
            "type": "structured",
            "key_points": key_points,
            "total_points": len(key_points)
        }

    def _comparative_summarization(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Сравнительная суммаризация нескольких источников"""
        # Предполагаем, что текст содержит несколько документов, разделенных маркерами
        # В реальной реализации здесь будет более сложная логика
        
        documents = text.split('\n\n---\n\n') if '\n\n---\n\n' in text else [text]
        
        summaries = []
        for i, doc in enumerate(documents):
            if doc.strip():
                summary = model_service.summarizer(doc, max_length=50, min_length=20)
                summary_text = summary[0]["summary_text"] if isinstance(summary, list) else summary.get("summary_text", "")
                summaries.append({
                    "source": i + 1,
                    "summary": summary_text
                })
        
        return {
            "type": "comparative",
            "sources_count": len(summaries),
            "summaries": summaries
        }

    def _explain(self, summary_type: str, original_length: int, summary_length: int) -> str:
        """Объяснение результата суммаризации"""
        compression = round((1 - summary_length / original_length) * 100, 1) if original_length > 0 else 0
        
        type_ru = {
            "short": "краткая",
            "detailed": "детальная",
            "structured": "структурированная",
            "comparative": "сравнительная"
        }
        
        return (
            f"Выполнена {type_ru.get(summary_type, 'базовая')} суммаризация. "
            f"Исходный текст сокращен на {compression}% "
            f"({original_length} → {summary_length} символов)."
        )