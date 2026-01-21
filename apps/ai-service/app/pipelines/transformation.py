from app.pipelines.base import BasePipeline
from typing import Dict, Any
from app.services.model_service import model_service


class TransformationPipeline(BasePipeline):
    """
    Пайплайн трансформации текста согласно ТЗ:
    - Переформулирование текста
    - Расширение текста
    - Сокращение текста
    - Упрощение или усложнение изложения
    - Изменение стиля и тона
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "transformation"
            }
        
        try:
            transformation_type = options.get("type", "rephrase")  # rephrase, expand, shorten, simplify, complexify, style
            
            if transformation_type == "rephrase":
                result = self._rephrase(text, options)
            elif transformation_type == "expand":
                result = self._expand(text, options)
            elif transformation_type == "shorten":
                result = self._shorten(text, options)
            elif transformation_type == "simplify":
                result = self._simplify(text, options)
            elif transformation_type == "complexify":
                result = self._complexify(text, options)
            elif transformation_type == "style":
                result = self._change_style(text, options)
            else:
                result = self._rephrase(text, options)
            
            explanation = self._explain(transformation_type, len(text), len(result.get("transformed_text", "")))
            
            return self._format_output(
                result=result,
                task="transformation",
                input_text=text,
                explanation=explanation,
                confidence=0.85
            )
        except Exception as e:
            return {
                "error": f"Error processing transformation: {str(e)}",
                "task": "transformation"
            }

    def _rephrase(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Переформулирование текста"""
        # В реальной реализации здесь будет модель для переформулирования
        # Для MVP используем простую логику
        
        # Используем суммаризацию как базовую переформулировку
        summary = model_service.summarizer(text, max_length=len(text.split()), min_length=len(text.split()) // 2)
        transformed = summary[0]["summary_text"] if isinstance(summary, list) else summary.get("summary_text", text)
        
        return {
            "transformed_text": transformed,
            "original_length": len(text),
            "transformed_length": len(transformed),
            "type": "rephrase"
        }

    def _expand(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Расширение текста"""
        # Простая логика расширения - добавляем детали
        sentences = text.split('.')
        expanded_sentences = []
        
        for sentence in sentences:
            if sentence.strip():
                expanded_sentences.append(sentence.strip())
                # Добавляем расширяющие фразы
                expanded_sentences.append("Это важный аспект, который требует детального рассмотрения.")
        
        transformed = '. '.join(expanded_sentences)
        
        return {
            "transformed_text": transformed,
            "original_length": len(text),
            "transformed_length": len(transformed),
            "expansion_ratio": round(len(transformed) / len(text), 2),
            "type": "expand"
        }

    def _shorten(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Сокращение текста"""
        max_length = options.get("max_length", len(text) // 2)
        
        summary = model_service.summarizer(text, max_length=max_length, min_length=max_length // 2)
        transformed = summary[0]["summary_text"] if isinstance(summary, list) else summary.get("summary_text", text)
        
        return {
            "transformed_text": transformed,
            "original_length": len(text),
            "transformed_length": len(transformed),
            "compression_ratio": round(len(transformed) / len(text), 2),
            "type": "shorten"
        }

    def _simplify(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Упрощение изложения"""
        # Простая логика упрощения - разбиваем длинные предложения
        sentences = text.split('.')
        simplified_sentences = []
        
        for sentence in sentences:
            if len(sentence.split()) > 15:
                # Разбиваем длинные предложения
                words = sentence.split()
                mid = len(words) // 2
                simplified_sentences.append(' '.join(words[:mid]) + '.')
                simplified_sentences.append(' '.join(words[mid:]) + '.')
            else:
                simplified_sentences.append(sentence)
        
        transformed = ' '.join(simplified_sentences)
        
        return {
            "transformed_text": transformed,
            "original_length": len(text),
            "transformed_length": len(transformed),
            "type": "simplify"
        }

    def _complexify(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Усложнение изложения"""
        # Добавляем сложные конструкции
        sentences = text.split('.')
        complexified = []
        
        for sentence in sentences:
            if sentence.strip():
                complexified.append(f"Следует отметить, что {sentence.strip().lower()}.")
        
        transformed = ' '.join(complexified)
        
        return {
            "transformed_text": transformed,
            "original_length": len(text),
            "transformed_length": len(transformed),
            "type": "complexify"
        }

    def _change_style(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Изменение стиля и тона"""
        target_style = options.get("target_style", "formal")  # formal, informal, professional, casual
        
        if target_style == "formal":
            transformed = f"Следует отметить, что {text.lower()}."
        elif target_style == "informal":
            transformed = f"Короче, {text.lower()}."
        elif target_style == "professional":
            transformed = f"В профессиональном контексте: {text}."
        else:
            transformed = text
        
        return {
            "transformed_text": transformed,
            "original_style": "neutral",
            "target_style": target_style,
            "type": "style"
        }

    def _explain(self, transformation_type: str, original_length: int, transformed_length: int) -> str:
        """Объяснение результата трансформации"""
        type_ru = {
            "rephrase": "переформулирование",
            "expand": "расширение",
            "shorten": "сокращение",
            "simplify": "упрощение",
            "complexify": "усложнение",
            "style": "изменение стиля"
        }
        
        change_ratio = round((transformed_length / original_length - 1) * 100, 1) if original_length > 0 else 0
        
        return (
            f"Выполнено {type_ru.get(transformation_type, 'преобразование')} текста. "
            f"Длина изменена на {change_ratio:+.1f}% "
            f"({original_length} → {transformed_length} символов)."
        )
