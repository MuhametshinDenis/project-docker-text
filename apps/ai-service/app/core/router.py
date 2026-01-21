from app.core.registry import PIPELINES
from app.core.interpreter import RequestInterpreter
from app.core.preprocessing import PreprocessingPipeline
from app.schemas.ai_request import InputData


def route_task(request):
    """
    Главный роутер задач согласно архитектуре:
    1. Интерпретация запроса
    2. Предобработка данных
    3. Маршрутизация на соответствующий пайплайн
    4. Возврат результата
    """
    # 1️⃣ Интерпретация запроса
    interpreter = RequestInterpreter(request.dict())
    analysis = interpreter.analyze()

    if analysis["errors"]:
        return {"errors": analysis["errors"]}

    # Проверка необходимости уточнения
    if analysis.get("needs_clarification"):
        return {
            "needs_clarification": True,
            "clarification_questions": analysis.get("clarification_questions", []),
            "analysis": analysis
        }

    task = analysis["task"]
    input_text = analysis["input"]
    input_type = analysis.get("input_type")

    # 2️⃣ Предобработка данных
    preprocessing_data = {
        "input": input_text,
        "input_type": input_type,
        "format": None
    }
    
    # Если входные данные структурированные, извлекаем формат
    if isinstance(request.input, dict):
        try:
            input_obj = InputData(**request.input)
            preprocessing_data["format"] = input_obj.format
        except Exception:
            pass  # Если не удалось распарсить, используем значения по умолчанию
    
    preprocessing_result = PreprocessingPipeline.process(preprocessing_data)
    processed_text = preprocessing_result.get("processed_text", input_text)

    # 3️⃣ Проверка пайплайна
    if task not in PIPELINES:
        return {
            "error": f"Unknown task: {task}",
            "supported_tasks": list(PIPELINES.keys())
        }

    # 4️⃣ Выполнение пайплайна
    pipeline = PIPELINES[task]
    options = request.options.copy()
    
    # Добавляем информацию о предобработке в опции
    options["preprocessing"] = {
        "original_length": preprocessing_result.get("original_length", 0),
        "processed_length": preprocessing_result.get("processed_length", 0),
        "blocks": preprocessing_result.get("blocks", {})
    }
    
    # Добавляем информацию об анализе запроса
    options["analysis"] = {
        "language": analysis.get("language"),
        "intent": analysis.get("intent"),
        "entities": analysis.get("entities", [])
    }
    
    result = pipeline.run(processed_text, options)
    
    # 5️⃣ Возврат результата с метаданными
    if "error" not in result:
        result["metadata"] = {
            "task": task,
            "input_type": input_type,
            "language": analysis.get("language"),
            "preprocessing_applied": True
        }
    
    return result
