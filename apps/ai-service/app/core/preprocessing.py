"""
Модуль предобработки данных согласно ТЗ:
- Очистка и нормализация текста
- Извлечение текста из документов
- OCR для изображений
"""
import re
from typing import Optional, Dict, Any
from app.schemas.ai_request import DocumentFormat, InputType


class TextPreprocessor:
    """Предобработка текстовых данных"""
    
    @staticmethod
    def clean_and_normalize(text: str) -> str:
        """
        Очистка и нормализация текста:
        - Удаление шумов
        - Лингвистическая нормализация
        """
        if not text:
            return ""
        
        # Удаление лишних пробелов
        text = re.sub(r'\s+', ' ', text)
        
        # Удаление специальных символов (сохраняем основные знаки препинания)
        text = re.sub(r'[^\w\s.,!?;:()\-]', '', text)
        
        # Нормализация пробелов вокруг знаков препинания
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)
        text = re.sub(r'([.,!?;:])\s+', r'\1 ', text)
        
        return text.strip()
    
    @staticmethod
    def remove_noise(text: str) -> str:
        """Удаление шумов из текста"""
        if not text:
            return ""
        
        # Удаление повторяющихся символов
        text = re.sub(r'(.)\1{3,}', r'\1', text)
        
        # Удаление HTML тегов (если есть)
        text = re.sub(r'<[^>]+>', '', text)
        
        return text.strip()


class DocumentProcessor:
    """Обработка документов различных форматов"""
    
    @staticmethod
    def extract_text(content: str, format: DocumentFormat) -> str:
        """
        Извлечение текста и структуры из документов
        Унификация форматов
        Определение логических блоков документа
        """
        # Базовая реализация - в реальном проекте здесь будет интеграция
        # с библиотеками типа python-docx, PyPDF2, openpyxl, BeautifulSoup
        
        if format == DocumentFormat.HTML:
            return DocumentProcessor._extract_from_html(content)
        elif format in [DocumentFormat.DOC, DocumentFormat.DOCX]:
            return DocumentProcessor._extract_from_docx(content)
        elif format in [DocumentFormat.PDF]:
            return DocumentProcessor._extract_from_pdf(content)
        elif format in [DocumentFormat.XLS, DocumentFormat.XLSX]:
            return DocumentProcessor._extract_from_xlsx(content)
        else:
            return content
    
    @staticmethod
    def _extract_from_html(content: str) -> str:
        """Извлечение текста из HTML"""
        # Базовая реализация - удаление тегов
        import re
        text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<[^>]+>', '', text)
        return TextPreprocessor.clean_and_normalize(text)
    
    @staticmethod
    def _extract_from_docx(content: str) -> str:
        """Извлечение текста из DOCX (заглушка)"""
        # В реальной реализации: использовать python-docx
        # Для MVP возвращаем как есть, предполагая что content уже текст
        return TextPreprocessor.clean_and_normalize(content)
    
    @staticmethod
    def _extract_from_pdf(content: str) -> str:
        """Извлечение текста из PDF (заглушка)"""
        # В реальной реализации: использовать PyPDF2 или pdfplumber
        return TextPreprocessor.clean_and_normalize(content)
    
    @staticmethod
    def _extract_from_xlsx(content: str) -> str:
        """Извлечение текста из XLSX (заглушка)"""
        # В реальной реализации: использовать openpyxl или pandas
        return TextPreprocessor.clean_and_normalize(content)
    
    @staticmethod
    def identify_blocks(text: str) -> Dict[str, Any]:
        """Определение логических блоков документа"""
        # Простая эвристика для определения блоков
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        
        blocks = []
        for i, para in enumerate(paragraphs):
            # Определение типа блока по эвристикам
            block_type = "paragraph"
            if len(para) < 100:
                block_type = "title"
            elif para.startswith(('•', '-', '*', '1.', '2.', '3.')):
                block_type = "list"
            
            blocks.append({
                "index": i,
                "type": block_type,
                "content": para,
                "length": len(para)
            })
        
        return {
            "blocks": blocks,
            "total_blocks": len(blocks)
        }


class ImageProcessor:
    """Обработка изображений с OCR"""
    
    @staticmethod
    def extract_text_from_image(content: str) -> str:
        """
        Оптическое распознавание текста (OCR)
        Постобработка распознанного текста
        """
        # Базовая реализация - в реальном проекте здесь будет интеграция
        # с библиотеками типа pytesseract, easyocr
        
        # Заглушка для MVP
        # Предполагаем, что content - это base64 или путь к изображению
        # В реальной реализации:
        # import pytesseract
        # from PIL import Image
        # image = Image.open(content)
        # text = pytesseract.image_to_string(image, lang='rus+eng')
        # return TextPreprocessor.clean_and_normalize(text)
        
        return TextPreprocessor.clean_and_normalize("")


class PreprocessingPipeline:
    """Главный пайплайн предобработки"""
    
    @staticmethod
    def process(input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Главный метод предобработки данных
        """
        input_type = input_data.get("input_type")
        content = input_data.get("input", "")
        format = input_data.get("format")
        
        processed_text = content
        
        if input_type == InputType.TEXT:
            processed_text = TextPreprocessor.clean_and_normalize(content)
            processed_text = TextPreprocessor.remove_noise(processed_text)
        
        elif input_type == InputType.DOCUMENT:
            if format:
                processed_text = DocumentProcessor.extract_text(content, format)
            else:
                processed_text = TextPreprocessor.clean_and_normalize(content)
        
        elif input_type == InputType.IMAGE:
            processed_text = ImageProcessor.extract_text_from_image(content)
        
        elif input_type == InputType.COLLECTION:
            # Обработка коллекции документов
            processed_text = TextPreprocessor.clean_and_normalize(content)
        
        return {
            "processed_text": processed_text,
            "original_length": len(content) if content else 0,
            "processed_length": len(processed_text),
            "blocks": DocumentProcessor.identify_blocks(processed_text) if processed_text else {}
        }
