from app.pipelines.base import BasePipeline
from typing import Dict, Any, List


class SemanticAnalysisPipeline(BasePipeline):
    """
    Пайплайн семантического анализа согласно ТЗ:
    - Понимание контекста
    - Выделение тем и подтем
    - Определение смысловых связей
    - Семантическое сравнение текстов
    - Контекстное сопоставление данных
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "semantic_analysis"
            }
        
        try:
            analysis_type = options.get("type", "topics")  # topics, relations, comparison, context
            
            if analysis_type == "topics":
                result = self._extract_topics(text, options)
            elif analysis_type == "relations":
                result = self._identify_relations(text, options)
            elif analysis_type == "comparison":
                result = self._semantic_comparison(text, options)
            elif analysis_type == "context":
                result = self._analyze_context(text, options)
            else:
                result = self._extract_topics(text, options)
            
            explanation = self._explain(analysis_type, result)
            
            return self._format_output(
                result=result,
                task="semantic_analysis",
                input_text=text,
                explanation=explanation,
                confidence=result.get("confidence", 0.75)
            )
        except Exception as e:
            return {
                "error": f"Error processing semantic analysis: {str(e)}",
                "task": "semantic_analysis"
            }

    def _extract_topics(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Выделение тем и подтем"""
        # Базовая реализация - в реальном проекте здесь будет модель для извлечения тем
        # Используем простую эвристику на основе частоты слов
        
        words = text.lower().split()
        # Удаляем стоп-слова
        stop_words = {"и", "в", "на", "с", "по", "для", "от", "к", "а", "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for"}
        meaningful_words = [w for w in words if len(w) > 3 and w not in stop_words]
        
        # Подсчет частоты
        word_freq = {}
        for word in meaningful_words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # Топ-5 тем
        top_topics = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "topics": [{"topic": topic, "frequency": freq} for topic, freq in top_topics],
            "total_topics": len(top_topics),
            "type": "topics"
        }

    def _identify_relations(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Определение смысловых связей"""
        # Простая эвристика для определения связей между словами
        # В реальной реализации здесь будет модель для извлечения отношений
        
        sentences = text.split('.')
        relations = []
        
        # Ищем паттерны связей (субъект-объект-действие)
        relation_keywords = {
            "причина": ["потому что", "из-за", "вследствие", "because", "due to"],
            "следствие": ["поэтому", "в результате", "thus", "therefore", "as a result"],
            "противопоставление": ["но", "однако", "хотя", "but", "however", "although"]
        }
        
        text_lower = text.lower()
        for rel_type, keywords in relation_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                relations.append({
                    "type": rel_type,
                    "confidence": 0.7
                })
        
        return {
            "relations": relations,
            "total_relations": len(relations),
            "type": "relations"
        }

    def _semantic_comparison(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Семантическое сравнение текстов"""
        # Предполагаем, что в options есть второй текст для сравнения
        compare_text = options.get("compare_with", "")
        
        if not compare_text:
            return {
                "error": "No text provided for comparison",
                "type": "comparison"
            }
        
        # Простая метрика схожести на основе общих слов
        words1 = set(text.lower().split())
        words2 = set(compare_text.lower().split())
        
        common_words = words1.intersection(words2)
        total_unique_words = len(words1.union(words2))
        
        similarity = len(common_words) / max(total_unique_words, 1)
        
        return {
            "similarity": round(similarity, 4),
            "common_words_count": len(common_words),
            "total_unique_words": total_unique_words,
            "type": "comparison"
        }

    def _analyze_context(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Анализ контекста"""
        # Определение основных характеристик контекста
        
        sentences = text.split('.')
        avg_sentence_length = sum(len(s.split()) for s in sentences) / max(len(sentences), 1)
        
        # Определение тональности контекста
        positive_words = ["хорошо", "отлично", "прекрасно", "good", "excellent", "great"]
        negative_words = ["плохо", "ужасно", "проблема", "bad", "terrible", "problem"]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        context_tone = "neutral"
        if positive_count > negative_count:
            context_tone = "positive"
        elif negative_count > positive_count:
            context_tone = "negative"
        
        return {
            "context_tone": context_tone,
            "average_sentence_length": round(avg_sentence_length, 2),
            "sentences_count": len(sentences),
            "type": "context"
        }

    def _explain(self, analysis_type: str, result: Dict[str, Any]) -> str:
        """Объяснение результата семантического анализа"""
        type_ru = {
            "topics": "извлечение тем",
            "relations": "определение смысловых связей",
            "comparison": "семантическое сравнение",
            "context": "анализ контекста"
        }
        
        if analysis_type == "topics":
            topics_count = result.get("total_topics", 0)
            return f"Выделено {topics_count} основных тем в тексте."
        elif analysis_type == "relations":
            relations_count = result.get("total_relations", 0)
            return f"Обнаружено {relations_count} смысловых связей."
        elif analysis_type == "comparison":
            similarity = result.get("similarity", 0)
            return f"Семантическая схожесть текстов: {similarity:.2%}."
        elif analysis_type == "context":
            tone = result.get("context_tone", "neutral")
            tone_ru = {"positive": "позитивный", "negative": "негативный", "neutral": "нейтральный"}
            return f"Тон контекста: {tone_ru.get(tone, 'неопределенный')}."
        else:
            return f"Выполнен {type_ru.get(analysis_type, 'семантический анализ')}."
