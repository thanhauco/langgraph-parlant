from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.agents.orchestrator import Orchestrator
import uuid

router = APIRouter()
orchestrator = Orchestrator()

class ChatRequest(BaseModel):
    message: str
    session_id: str = str(uuid.uuid4())

class ChatResponse(BaseModel):
    response: str
    session_id: str
    validation_status: str
    intent: str

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        result = await orchestrator.run(request.message, request.session_id)
        return ChatResponse(
            response=result["response"],
            session_id=request.session_id,
            validation_status="Success" if result["validation"]["valid"] else "Corrected",
            intent=result["intent"]
        )
    except Exception as e:
        print(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health():
    return {"status": "healthy"}
