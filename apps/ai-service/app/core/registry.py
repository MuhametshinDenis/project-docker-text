from app.pipelines.sentiment import SentimentPipeline
from app.pipelines.summarization import SummarizationPipeline
from app.pipelines.classification import ClassificationPipeline
from app.pipelines.semantic_analysis import SemanticAnalysisPipeline
from app.pipelines.generation import GenerationPipeline
from app.pipelines.transformation import TransformationPipeline
from app.pipelines.search import SearchPipeline
from app.pipelines.rag import RAGPipeline
from app.pipelines.structured_output import StructuredOutputPipeline

# Регистрация всех пайплайнов согласно ТЗ и архитектуре
PIPELINES = {
    "sentiment": SentimentPipeline(),
    "summarization": SummarizationPipeline(),
    "classification": ClassificationPipeline(),
    "semantic_analysis": SemanticAnalysisPipeline(),
    "generation": GenerationPipeline(),
    "transformation": TransformationPipeline(),
    "search": SearchPipeline(),
    "rag": RAGPipeline(),
    "structured_output": StructuredOutputPipeline()
}
