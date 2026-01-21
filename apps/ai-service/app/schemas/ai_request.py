from pydantic import BaseModel
from typing import Dict, Any, Optional, List, Union
from enum import Enum


class InputType(str, Enum):
    """Типы входных данных"""
    TEXT = "text"
    DOCUMENT = "document"
    IMAGE = "image"
    STRUCTURED = "structured"
    COLLECTION = "collection"


class DocumentFormat(str, Enum):
    """Форматы документов"""
    PDF = "pdf"
    DOC = "doc"
    DOCX = "docx"
    XLS = "xls"
    XLSX = "xlsx"
    HTML = "html"


class OutputFormat(str, Enum):
    """Форматы выходных данных"""
    TEXT = "text"
    TABLE = "table"
    JSON = "json"
    REPORT = "report"


class InputData(BaseModel):
    """Модель входных данных"""
    type: InputType
    content: Optional[str] = None  # Текст или base64 для изображений/документов
    format: Optional[DocumentFormat] = None  # Формат документа
    metadata: Optional[Dict[str, Any]] = {}  # Дополнительные метаданные


class AIRequest(BaseModel):
    """Модель запроса к ИИ-сервису"""
    task: str
    input: Union[str, InputData, List[InputData]]  # Поддержка разных типов входных данных
    options: Dict[str, Any] = {}
    
    class Config:
        use_enum_values = True