from app.pipelines.base import BasePipeline
from typing import Dict, Any, List


class SearchPipeline(BasePipeline):
    """
    Пайплайн поиска и извлечения информации согласно ТЗ:
    - Семантический поиск по базе знаний
    - Поиск по загруженным документам
    - Извлечение фактов и утверждений
    - Ответы на вопросы по документам
    - Сопоставление информации из нескольких источников
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "search"
            }
        
        try:
            search_type = options.get("type", "semantic")  # semantic, documents, facts, qa, cross_reference
            
            if search_type == "semantic":
                result = self._semantic_search(text, options)
            elif search_type == "documents":
                result = self._document_search(text, options)
            elif search_type == "facts":
                result = self._extract_facts(text, options)
            elif search_type == "qa":
                result = self._answer_question(text, options)
            elif search_type == "cross_reference":
                result = self._cross_reference(text, options)
            else:
                result = self._semantic_search(text, options)
            
            explanation = self._explain(search_type, result)
            
            return self._format_output(
                result=result,
                task="search",
                input_text=text,
                explanation=explanation,
                confidence=result.get("confidence", 0.75),
                sources=result.get("sources", [])
            )
        except Exception as e:
            return {
                "error": f"Error processing search: {str(e)}",
                "task": "search"
            }

    def _semantic_search(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Семантический поиск по базе знаний"""
        # В реальной реализации здесь будет векторный поиск по базе знаний
        # Для MVP используем простую логику
        
        knowledge_base = options.get("knowledge_base", [])
        
        # Простой поиск по ключевым словам
        text_lower = text.lower()
        results = []
        
        for item in knowledge_base[:10]:  # Ограничиваем результаты
            item_text = str(item).lower()
            # Простая метрика релевантности
            common_words = set(text_lower.split()) & set(item_text.split())
            if common_words:
                relevance = len(common_words) / max(len(text_lower.split()), 1)
                results.append({
                    "content": str(item)[:200],
                    "relevance": round(relevance, 4)
                })
        
        # Сортируем по релевантности
        results.sort(key=lambda x: x["relevance"], reverse=True)
        
        return {
            "results": results[:5],  # Топ-5 результатов
            "total_found": len(results),
            "type": "semantic"
        }

    def _document_search(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Поиск по загруженным документам"""
        documents = options.get("documents", [])
        
        # Простой поиск по документам
        text_lower = text.lower()
        matches = []
        
        for i, doc in enumerate(documents):
            doc_text = str(doc).lower()
            if any(word in doc_text for word in text_lower.split()):
                matches.append({
                    "document_id": i + 1,
                    "excerpt": str(doc)[:200],
                    "relevance": 0.7
                })
        
        return {
            "matches": matches,
            "total_matches": len(matches),
            "type": "documents"
        }

    def _extract_facts(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Извлечение фактов и утверждений"""
        # Простая эвристика для извлечения фактов
        sentences = text.split('.')
        facts = []
        
        # Ищем утверждения (предложения без вопросов)
        for sentence in sentences:
            if sentence.strip() and '?' not in sentence:
                if len(sentence.split()) > 5:  # Минимальная длина факта
                    facts.append({
                        "fact": sentence.strip(),
                        "confidence": 0.7
                    })
        
        return {
            "facts": facts[:10],  # Ограничиваем количество фактов
            "total_facts": len(facts),
            "type": "facts"
        }

    def _answer_question(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Ответы на вопросы по документам"""
        documents = options.get("documents", [])
        
        # Простой поиск ответа в документах
        question_lower = text.lower()
        answer = None
        
        for doc in documents:
            doc_text = str(doc).lower()
            # Ищем предложения, содержащие ключевые слова вопроса
            sentences = str(doc).split('.')
            for sentence in sentences:
                if any(word in sentence.lower() for word in question_lower.split() if len(word) > 3):
                    answer = sentence.strip()
                    break
            if answer:
                break
        
        if not answer:
            answer = "Ответ не найден в предоставленных документах."
        
        return {
            "answer": answer,
            "sources": [{"document_id": 1, "excerpt": answer[:200]}] if answer else [],
            "type": "qa"
        }

    def _cross_reference(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Сопоставление информации из нескольких источников"""
        sources = options.get("sources", [])
        
        if len(sources) < 2:
            return {
                "error": "Need at least 2 sources for cross-reference",
                "type": "cross_reference"
            }
        
        # Простое сопоставление
        common_themes = []
        for i, source1 in enumerate(sources):
            for j, source2 in enumerate(sources[i+1:], start=i+1):
                words1 = set(str(source1).lower().split())
                words2 = set(str(source2).lower().split())
                common = words1 & words2
                if len(common) > 3:
                    common_themes.append({
                        "source1": i + 1,
                        "source2": j + 1,
                        "common_themes": list(common)[:5]
                    })
        
        return {
            "cross_references": common_themes,
            "total_references": len(common_themes),
            "type": "cross_reference"
        }

    def _explain(self, search_type: str, result: Dict[str, Any]) -> str:
        """Объяснение результата поиска"""
        type_ru = {
            "semantic": "семантический поиск",
            "documents": "поиск по документам",
            "facts": "извлечение фактов",
            "qa": "ответ на вопрос",
            "cross_reference": "сопоставление источников"
        }
        
        if search_type == "semantic":
            total = result.get("total_found", 0)
            return f"Найдено {total} релевантных результатов."
        elif search_type == "documents":
            matches = result.get("total_matches", 0)
            return f"Найдено совпадений в {matches} документах."
        elif search_type == "facts":
            facts = result.get("total_facts", 0)
            return f"Извлечено {facts} фактов и утверждений."
        elif search_type == "qa":
            return "Найден ответ на вопрос в документах."
        elif search_type == "cross_reference":
            refs = result.get("total_references", 0)
            return f"Обнаружено {refs} пересечений между источниками."
        else:
            return f"Выполнен {type_ru.get(search_type, 'поиск')}."
