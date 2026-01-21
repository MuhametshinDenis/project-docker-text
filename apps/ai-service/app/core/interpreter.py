from langdetect import detect, DetectorFactory
from typing import Dict, List, Any, Optional
from app.schemas.ai_request import InputData, InputType

DetectorFactory.seed = 0


class RequestInterpreter:
    """Интерпретатор запросов для анализа и классификации задач"""
    
    SUPPORTED_TASKS = [
        "classification",
        "semantic_analysis",
        "search",
        "rag",
        "generation",
        "summarization",
        "transformation",
        "sentiment",
        "structured_output"
    ]
    
    TASK_KEYWORDS = {
        "classification": ["классифицировать", "классификация", "классифицируй", "классифицируйте", "категория", "категоризировать", "classify", "category", "categorize"],
        "semantic_analysis": ["анализ", "анализировать", "проанализировать", "семантика", "семантический", "смысл", "semantic", "analyze", "analysis"],
        "search": ["найти", "найди", "найдите", "поиск", "искать", "search", "find", "look for"],
        "rag": ["rag", "контекст", "документ", "document", "по документам", "из документов"],
        "generation": ["сгенерировать", "генерировать", "создать", "создай", "создайте", "generate", "create"],
        "summarization": ["суммаризация", "суммаризацию", "суммаризировать", "суммаризируй", "суммаризируйте", "кратко", "краткое", "краткий", "резюме", "summary", "summarize", "summarization"],
        "transformation": ["переформулировать", "переформулируй", "переформулируйте", "изменить", "измени", "измените", "transform", "rephrase", "reformulate"],
        "sentiment": ["тональность", "эмоция", "эмоции", "эмоциональный", "sentiment", "emotion", "emotional"],
        "structured_output": ["таблица", "таблицу", "json", "структура", "структурировать", "structured", "table", "структурированный"]
    }

    def __init__(self, request_json: Dict):
        self.request = request_json
        self.errors: List[str] = []
        self.language: Optional[str] = None
        self.task: Optional[str] = None
        self.input_text: Optional[str] = None
        self.input_type: Optional[str] = None
        self.intent: Optional[str] = None
        self.entities: List[str] = []
        self.needs_clarification: bool = False
        self.clarification_questions: List[str] = []

    def analyze(self) -> Dict[str, Any]:
        """
        Полный анализ запроса согласно ТЗ:
        - Определение языка запроса
        - Классификация типа задачи
        - Выделение намерения пользователя
        - Извлечение ключевых сущностей
        - Проверка корректности и полноты запроса
        """
        self._check_input()
        self._detect_language()
        self._check_task()
        self._extract_intent()
        self._extract_entities()
        self._validate_completeness()
        
        return {
            "task": self.task,
            "input": self.input_text,
            "input_type": self.input_type,
            "language": self.language,
            "intent": self.intent,
            "entities": self.entities,
            "needs_clarification": self.needs_clarification,
            "clarification_questions": self.clarification_questions,
            "errors": self.errors
        }

    def _check_input(self):
        """Проверка и нормализация входных данных"""
        if "input" not in self.request:
            self.errors.append("Missing input field")
            return
        
        input_data = self.request["input"]
        
        # Поддержка разных типов входных данных
        if isinstance(input_data, str):
            # Простой текстовый ввод (обратная совместимость)
            self.input_text = input_data.strip()
            self.input_type = InputType.TEXT
        elif isinstance(input_data, dict):
            # Структурированный ввод через InputData
            input_obj = InputData(**input_data)
            self.input_type = input_obj.type
            self.input_text = input_obj.content or ""
            if not self.input_text.strip():
                self.errors.append("Input content is empty")
        elif isinstance(input_data, list):
            # Коллекция документов
            self.input_type = InputType.COLLECTION
            texts = []
            for item in input_data:
                if isinstance(item, dict):
                    input_obj = InputData(**item)
                    if input_obj.content:
                        texts.append(input_obj.content)
            self.input_text = "\n\n".join(texts)
            if not self.input_text.strip():
                self.errors.append("Collection input is empty")
        else:
            self.errors.append("Invalid input format")

    def _detect_language(self):
        """Определение языка запроса"""
        if self.input_text:
            try:
                self.language = detect(self.input_text)
            except Exception:
                self.language = "unknown"
                # Не добавляем ошибку, так как язык может быть не критичен

    def _check_task(self):
        """Классификация типа задачи"""
        task = self.request.get("task")
        # Проверяем на None, пустую строку или строку только из пробелов
        if not task or (isinstance(task, str) and not task.strip()):
            # Попытка автоматического определения задачи по ключевым словам
            task = self._infer_task_from_input()
            if not task:
                self.errors.append("Missing task field and could not infer from input")
                return
        
        if task not in self.SUPPORTED_TASKS:
            self.errors.append(f"Unsupported task: {task}. Supported: {', '.join(self.SUPPORTED_TASKS)}")
        else:
            self.task = task

    def _infer_task_from_input(self) -> Optional[str]:
        """Автоматическое определение задачи по ключевым словам во входном тексте"""
        if not self.input_text:
            return None
        
        text_lower = self.input_text.lower()
        task_scores = {}
        
        # Разбиваем текст на слова для более точного поиска
        words = text_lower.split()
        
        for task, keywords in self.TASK_KEYWORDS.items():
            score = 0
            # Проверяем точное вхождение ключевых слов в текст
            for keyword in keywords:
                # Проверяем как точное совпадение слова, так и вхождение в текст
                if keyword in text_lower:
                    # Если ключевое слово найдено как отдельное слово, даем больше баллов
                    if keyword in words:
                        score += 2
                    else:
                        score += 1
            
            if score > 0:
                task_scores[task] = score
        
        if task_scores:
            # Возвращаем задачу с наибольшим количеством совпадений
            return max(task_scores.items(), key=lambda x: x[1])[0]
        return None

    def _extract_intent(self):
        """Выделение намерения пользователя"""
        if not self.input_text:
            return
        
        # Простая эвристика для определения намерения
        text_lower = self.input_text.lower()
        
        question_words = ["что", "как", "почему", "когда", "где", "кто", "what", "how", "why", "when", "where", "who"]
        if any(word in text_lower for word in question_words):
            self.intent = "question"
        elif any(word in text_lower for word in ["создать", "сгенерировать", "create", "generate"]):
            self.intent = "generation"
        elif any(word in text_lower for word in ["анализ", "analyze", "проанализировать"]):
            self.intent = "analysis"
        elif any(word in text_lower for word in ["найти", "поиск", "search", "find"]):
            self.intent = "search"
        else:
            self.intent = "general"

    def _extract_entities(self):
        """Извлечение ключевых сущностей (базовая реализация)"""
        if not self.input_text:
            return
        
        # Простая эвристика для извлечения сущностей
        # В реальной реализации здесь можно использовать NER модели
        text_lower = self.input_text.lower()
        
        # Поиск потенциальных именованных сущностей (слова с заглавной буквы)
        words = self.input_text.split()
        for word in words:
            if len(word) > 2 and word[0].isupper() and word[1:].islower():
                if word.lower() not in self.entities:
                    self.entities.append(word.lower())

    def _validate_completeness(self):
        """Проверка корректности и полноты запроса"""
        if not self.task:
            return
        
        # Проверка специфичных требований для разных задач
        if self.task == "rag" and self.input_type != InputType.DOCUMENT and self.input_type != InputType.COLLECTION:
            self.needs_clarification = True
            self.clarification_questions.append("Для RAG требуется документ. Пожалуйста, укажите документ.")
        
        if self.task == "search" and len(self.input_text or "") < 10:
            self.needs_clarification = True
            self.clarification_questions.append("Запрос слишком короткий. Уточните, что именно нужно найти.")
        
        if self.task == "classification" and not self.input_text:
            self.needs_clarification = True
            self.clarification_questions.append("Для классификации требуется текст. Пожалуйста, предоставьте текст для классификации.")
