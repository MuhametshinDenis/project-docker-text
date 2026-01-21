from fastapi import APIRouter

from app.core.router import route_task
from app.schemas.ai_request import AIRequest

router = APIRouter(prefix="/ai")

@router.post("/process")
def process_ai(request: AIRequest):
    return route_task(request)
