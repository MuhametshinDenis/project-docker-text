from app.services.model_service import model_service
from app.pipelines.base import BasePipeline
from typing import Dict, Any


class SentimentPipeline(BasePipeline):
    """Пайплайн анализа тональности и эмоций согласно ТЗ"""
    CONFIDENCE_THRESHOLD = 0.7

    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """
        Анализ тональности и эмоций:
        - Определение тональности текста
        - Определение эмоциональной окраски
        - Оценка интенсивности эмоций
        """
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "sentiment"
            }
        
        try:
            raw = model_service.sentiment(text)[0]
            label = raw["label"].lower()
            score = raw["score"]
            
            # Нормализация результата
            if score < self.CONFIDENCE_THRESHOLD:
                normalized = "uncertain"
            else:
                normalized = "positive" if label == "positive" else "negative"
            
            # Оценка интенсивности эмоций
            intensity = self._calculate_intensity(score, normalized)
            
            # Определение эмоциональной окраски
            emotional_color = self._determine_emotional_color(normalized, intensity)
            
            explanation = self._explain(normalized, score, intensity)
            
            return self._format_output(
                result={
                    "label": normalized,
                    "raw_label": raw["label"],
                    "intensity": intensity,
                    "emotional_color": emotional_color
                },
                task="sentiment",
                input_text=text,
                explanation=explanation,
                confidence=score
            )
        except Exception as e:
            return {
                "error": f"Error processing sentiment: {str(e)}",
                "task": "sentiment"
            }

    def _calculate_intensity(self, score: float, label: str) -> str:
        """Оценка интенсивности эмоций"""
        if label == "uncertain":
            return "low"
        
        if score >= 0.9:
            return "very_high"
        elif score >= 0.8:
            return "high"
        elif score >= 0.7:
            return "medium"
        else:
            return "low"

    def _determine_emotional_color(self, label: str, intensity: str) -> str:
        """Определение эмоциональной окраски"""
        if label == "positive":
            if intensity in ["very_high", "high"]:
                return "very_positive"
            else:
                return "moderately_positive"
        elif label == "negative":
            if intensity in ["very_high", "high"]:
                return "very_negative"
            else:
                return "moderately_negative"
        else:
            return "neutral"

    def _explain(self, label: str, score: float, intensity: str) -> str:
        """Объяснение результата анализа"""
        if label == "uncertain":
            return (
                f"Уверенность модели ниже порога надежности ({round(score * 100, 2)}%). "
                "Результат может быть неточным."
            )
        
        intensity_ru = {
            "very_high": "очень высокая",
            "high": "высокая",
            "medium": "средняя",
            "low": "низкая"
        }
        
        label_ru = "позитивная" if label == "positive" else "негативная"
        
        return (
            f"Модель классифицировала текст как {label_ru} тональность "
            f"с {intensity_ru.get(intensity, 'неопределенной')} интенсивностью "
            f"(уверенность: {round(score * 100, 2)}%)."
        )
