from app.pipelines.base import BasePipeline
from typing import Dict, Any, List
from app.schemas.ai_request import OutputFormat


class StructuredOutputPipeline(BasePipeline):
    """
    Пайплайн генерации структурированных данных согласно ТЗ:
    - Формирование таблиц
    - Генерация списков и иерархий
    - Формирование JSON-структур
    - Преобразование текста в формальные структуры
    """
    
    def run(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        if not self._validate_input(text):
            return {
                "error": "Empty or invalid input text",
                "task": "structured_output"
            }
        
        try:
            output_format = options.get("format", "json")  # json, table, list, hierarchy
            
            if output_format == "json":
                result = self._generate_json(text, options)
            elif output_format == "table":
                result = self._generate_table(text, options)
            elif output_format == "list":
                result = self._generate_list(text, options)
            elif output_format == "hierarchy":
                result = self._generate_hierarchy(text, options)
            else:
                result = self._generate_json(text, options)
            
            explanation = self._explain(output_format, result)
            
            return self._format_output(
                result=result,
                task="structured_output",
                input_text=text,
                explanation=explanation,
                confidence=0.85
            )
        except Exception as e:
            return {
                "error": f"Error processing structured output: {str(e)}",
                "task": "structured_output"
            }

    def _generate_json(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Формирование JSON-структуры"""
        # Извлекаем ключевые элементы из текста
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        # Формируем структурированный JSON
        structured_data = {
            "title": sentences[0][:50] if sentences else "",
            "items": [],
            "metadata": {
                "total_sentences": len(sentences),
                "total_length": len(text)
            }
        }
        
        for i, sentence in enumerate(sentences[:10]):  # Ограничиваем количество
            structured_data["items"].append({
                "id": i + 1,
                "content": sentence,
                "length": len(sentence)
            })
        
        return {
            "format": "json",
            "data": structured_data,
            "type": "json"
        }

    def _generate_table(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Формирование таблицы"""
        # Извлекаем данные для таблицы
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        # Формируем таблицу
        headers = ["№", "Содержание", "Длина"]
        rows = []
        
        for i, sentence in enumerate(sentences[:10]):  # Ограничиваем количество строк
            rows.append({
                "id": i + 1,
                "content": sentence,
                "length": len(sentence)
            })
        
        return {
            "format": "table",
            "headers": headers,
            "rows": rows,
            "total_rows": len(rows),
            "type": "table"
        }

    def _generate_list(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Генерация списка"""
        # Извлекаем элементы списка
        # Ищем маркеры списка или разбиваем по предложениям
        list_items = []
        
        # Проверяем наличие маркеров списка
        if any(marker in text for marker in ['•', '-', '*', '1.', '2.', '3.']):
            # Разбиваем по маркерам
            import re
            items = re.split(r'[•\-\*]|\d+\.', text)
            list_items = [item.strip() for item in items if item.strip()][:10]
        else:
            # Разбиваем по предложениям
            sentences = [s.strip() for s in text.split('.') if s.strip()]
            list_items = sentences[:10]
        
        return {
            "format": "list",
            "items": [{"id": i + 1, "content": item} for i, item in enumerate(list_items)],
            "total_items": len(list_items),
            "type": "list"
        }

    def _generate_hierarchy(self, text: str, options: Dict[str, Any]) -> Dict[str, Any]:
        """Генерация иерархии"""
        # Формируем иерархическую структуру
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        
        hierarchy = {
            "root": {
                "title": sentences[0][:50] if sentences else "Root",
                "children": []
            }
        }
        
        # Формируем дочерние элементы
        for i, sentence in enumerate(sentences[1:6]):  # Ограничиваем глубину
            hierarchy["root"]["children"].append({
                "id": i + 1,
                "title": sentence[:50],
                "content": sentence,
                "children": []
            })
        
        return {
            "format": "hierarchy",
            "data": hierarchy,
            "levels": 2,
            "type": "hierarchy"
        }

    def _explain(self, output_format: str, result: Dict[str, Any]) -> str:
        """Объяснение результата структурированного вывода"""
        format_ru = {
            "json": "JSON-структура",
            "table": "таблица",
            "list": "список",
            "hierarchy": "иерархия"
        }
        
        if output_format == "table":
            rows = result.get("total_rows", 0)
            return f"Сформирована таблица с {rows} строками."
        elif output_format == "list":
            items = result.get("total_items", 0)
            return f"Сформирован список из {items} элементов."
        elif output_format == "hierarchy":
            levels = result.get("levels", 0)
            return f"Сформирована иерархическая структура с {levels} уровнями."
        else:
            return f"Сформирована {format_ru.get(output_format, 'структурированная')} форма данных."
