"""
Базовый класс для всех пайплайнов обработки
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BasePipeline(ABC):
    """Базовый класс для всех пайплайнов"""
    
    @abstractmethod
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """
        Основной метод выполнения пайплайна
        
        Args:
            text: Обработанный текст для анализа
            options: Опции запроса
            
        Returns:
            Словарь с результатами обработки
        """
        pass
    
    def _validate_input(self, text: str) -> bool:
        """Валидация входных данных"""
        return bool(text and text.strip())
    
    def _format_output(
        self,
        result: Any,
        task: str,
        input_text: str,
        explanation: Optional[str] = None,
        confidence: Optional[float] = None,
        sources: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Форматирование выходных данных согласно ТЗ:
        - Оценка уверенности ответа
        - Объяснение логики ответа
        - Указание источников информации
        """
        output = {
            "task": task,
            "input": input_text[:200] + "..." if len(input_text) > 200 else input_text,
            "result": result
        }
        
        if explanation:
            output["explanation"] = explanation
        
        if confidence is not None:
            output["confidence"] = round(confidence, 4)
        
        if sources:
            output["sources"] = sources
        
        return output
