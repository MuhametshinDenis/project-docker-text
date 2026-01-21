from transformers import pipeline

class ModelService:
    sentiment = pipeline(
        "sentiment-analysis",
        model="distilbert-base-uncased-finetuned-sst-2-english"
    )

    summarizer = pipeline(
        "summarization",
        model="facebook/bart-large-cnn"
    )

model_service = ModelService()
