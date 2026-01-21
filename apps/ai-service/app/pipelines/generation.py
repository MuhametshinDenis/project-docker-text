from app.pipelines.base import BasePipeline
from typing import Dict, Any
from app.services.model_service import model_service


class GenerationPipeline(BasePipeline):
    """
    Пайплайн генерации ответов согласно ТЗ:
    - Ответы на пользовательские вопросы
    - Контекстные ответы с учётом истории диалога
    - Генерация альтернативных вариантов ответа
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "generation"
            }
        
        try:
            generation_type = options.get("type", "answer")  # answer, contextual, alternatives
            
            if generation_type == "answer":
                result = self._generate_answer(text, options)
            elif generation_type == "contextual":
                result = self._generate_contextual(text, options)
            elif generation_type == "alternatives":
                result = self._generate_alternatives(text, options)
            else:
                result = self._generate_answer(text, options)
            
            explanation = self._explain(generation_type, result)
            
            return self._format_output(
                result=result,
                task="generation",
                input_text=text,
                explanation=explanation,
                confidence=result.get("confidence", 0.8)
            )
        except Exception as e:
            return {
                "error": f"Error processing generation: {str(e)}",
                "task": "generation"
            }

    def _generate_answer(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Генерация ответа на вопрос"""
        # В реальной реализации здесь будет языковая модель для генерации ответов
        # Для MVP используем простую логику
        
        max_length = options.get("max_length", 100)
        
        # Простая генерация на основе шаблонов
        if "?" in text:
            answer = f"Ответ на вопрос: {text[:50]}... (базовая генерация)"
        else:
            answer = f"Сгенерированный ответ на основе: {text[:50]}..."
        
        return {
            "answer": answer,
            "length": len(answer),
            "type": "answer"
        }

    def _generate_contextual(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Генерация контекстного ответа с учётом истории диалога"""
        history = options.get("history", [])
        
        # Учитываем историю диалога
        context = " ".join([h.get("text", "") for h in history[-3:]])  # Последние 3 сообщения
        
        if context:
            answer = f"Контекстный ответ с учётом истории: {context[:50]}... {text[:50]}..."
        else:
            answer = self._generate_answer(text, options)["answer"]
        
        return {
            "answer": answer,
            "context_used": len(history),
            "type": "contextual"
        }

    def _generate_alternatives(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Генерация альтернативных вариантов ответа"""
        count = options.get("alternatives_count", 3)
        
        alternatives = []
        for i in range(count):
            alternatives.append({
                "variant": i + 1,
                "answer": f"Альтернативный вариант {i + 1} для: {text[:50]}..."
            })
        
        return {
            "alternatives": alternatives,
            "total_alternatives": len(alternatives),
            "type": "alternatives"
        }

    def _explain(self, generation_type: str, result: Dict[str, Any]) -> str:
        """Объяснение результата генерации"""
        type_ru = {
            "answer": "генерация ответа",
            "contextual": "генерация контекстного ответа",
            "alternatives": "генерация альтернативных вариантов"
        }
        
        if generation_type == "alternatives":
            count = result.get("total_alternatives", 0)
            return f"Сгенерировано {count} альтернативных вариантов ответа."
        elif generation_type == "contextual":
            context_used = result.get("context_used", 0)
            return f"Сгенерирован контекстный ответ с учётом {context_used} предыдущих сообщений."
        else:
            return f"Выполнена {type_ru.get(generation_type, 'генерация')}."
