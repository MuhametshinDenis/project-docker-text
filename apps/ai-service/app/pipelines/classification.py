from app.pipelines.base import BasePipeline
from typing import Dict, Any, List
from app.services.model_service import model_service


class ClassificationPipeline(BasePipeline):
    """
    Пайплайн классификации и категоризации согласно ТЗ:
    - Классификация документов и запросов
    - Мультиклассовая категоризация
    - Назначение тегов
    - Определение предметной области
    - Определение уровня сложности информации
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "classification"
            }
        
        try:
            classification_type = options.get("type", "category")  # category, tags, domain, complexity
            
            if classification_type == "category":
                result = self._categorize(text, options)
            elif classification_type == "tags":
                result = self._assign_tags(text, options)
            elif classification_type == "domain":
                result = self._identify_domain(text, options)
            elif classification_type == "complexity":
                result = self._assess_complexity(text, options)
            else:
                result = self._categorize(text, options)
            
            explanation = self._explain(classification_type, result)
            
            return self._format_output(
                result=result,
                task="classification",
                input_text=text,
                explanation=explanation,
                confidence=result.get("confidence", 0.8)
            )
        except Exception as e:
            return {
                "error": f"Error processing classification: {str(e)}",
                "task": "classification"
            }

    def _categorize(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Классификация по категориям"""
        # Базовая реализация - в реальном проекте здесь будет модель классификации
        # Используем простую эвристику для демонстрации
        
        categories = {
            "technical": ["код", "программирование", "технология", "алгоритм", "code", "programming", "technology"],
            "business": ["бизнес", "продажи", "маркетинг", "business", "sales", "marketing"],
            "scientific": ["исследование", "наука", "эксперимент", "research", "science", "experiment"],
            "general": []
        }
        
        text_lower = text.lower()
        scores = {}
        
        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                scores[category] = score
        
        if scores:
            primary_category = max(scores.items(), key=lambda x: x[1])[0]
            confidence = min(scores[primary_category] / len(text.split()) * 10, 1.0)
        else:
            primary_category = "general"
            confidence = 0.5
        
        return {
            "category": primary_category,
            "confidence": round(confidence, 4),
            "type": "category"
        }

    def _assign_tags(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Назначение тегов"""
        # Простая эвристика для извлечения тегов
        # В реальной реализации здесь будет модель для извлечения тегов
        
        common_tags = {
            "важно": ["важно", "критично", "important", "critical"],
            "срочно": ["срочно", "urgent", "asap"],
            "вопрос": ["вопрос", "question", "?"],
            "ответ": ["ответ", "answer", "решение", "solution"]
        }
        
        text_lower = text.lower()
        tags = []
        
        for tag, keywords in common_tags.items():
            if any(keyword in text_lower for keyword in keywords):
                tags.append(tag)
        
        return {
            "tags": tags,
            "total_tags": len(tags),
            "type": "tags"
        }

    def _identify_domain(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Определение предметной области"""
        domains = {
            "IT": ["программирование", "код", "алгоритм", "программное обеспечение", "code", "programming", "software"],
            "медицина": ["лечение", "болезнь", "пациент", "медицинский", "treatment", "disease", "patient", "medical"],
            "финансы": ["деньги", "банк", "кредит", "инвестиции", "money", "bank", "credit", "investment"],
            "образование": ["обучение", "студент", "университет", "курс", "education", "student", "university", "course"]
        }
        
        text_lower = text.lower()
        domain_scores = {}
        
        for domain, keywords in domains.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                domain_scores[domain] = score
        
        if domain_scores:
            primary_domain = max(domain_scores.items(), key=lambda x: x[1])[0]
            confidence = min(domain_scores[primary_domain] / len(text.split()) * 10, 1.0)
        else:
            primary_domain = "general"
            confidence = 0.3
        
        return {
            "domain": primary_domain,
            "confidence": round(confidence, 4),
            "type": "domain"
        }

    def _assess_complexity(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Определение уровня сложности информации"""
        # Простая эвристика на основе длины предложений, количества технических терминов и т.д.
        
        sentences = text.split('.')
        avg_sentence_length = sum(len(s.split()) for s in sentences) / max(len(sentences), 1)
        
        technical_terms = ["алгоритм", "структура", "функция", "метод", "класс", "algorithm", "structure", "function", "method", "class"]
        technical_count = sum(1 for term in technical_terms if term.lower() in text.lower())
        
        if avg_sentence_length > 20 or technical_count > 3:
            complexity = "high"
        elif avg_sentence_length > 10 or technical_count > 1:
            complexity = "medium"
        else:
            complexity = "low"
        
        return {
            "complexity": complexity,
            "average_sentence_length": round(avg_sentence_length, 2),
            "technical_terms_count": technical_count,
            "type": "complexity"
        }

    def _explain(self, classification_type: str, result: Dict[str, Any]) -> str:
        """Объяснение результата классификации"""
        type_ru = {
            "category": "категоризация",
            "tags": "назначение тегов",
            "domain": "определение предметной области",
            "complexity": "оценка сложности"
        }
        
        if classification_type == "category":
            return f"Текст классифицирован как '{result.get('category')}' с уверенностью {result.get('confidence', 0):.2%}."
        elif classification_type == "tags":
            tags = result.get("tags", [])
            return f"Назначено {len(tags)} тегов: {', '.join(tags) if tags else 'нет'}."
        elif classification_type == "domain":
            return f"Определена предметная область: '{result.get('domain')}' с уверенностью {result.get('confidence', 0):.2%}."
        elif classification_type == "complexity":
            complexity_ru = {"high": "высокая", "medium": "средняя", "low": "низкая"}
            return f"Уровень сложности информации: {complexity_ru.get(result.get('complexity'), 'неопределенный')}."
        else:
            return f"Выполнена {type_ru.get(classification_type, 'классификация')}."
