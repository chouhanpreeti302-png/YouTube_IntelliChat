from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from rag_engine import RAGService
from models import VideoRequest, ChatRequest  # <--- IMPORTED FROM MODELS.PY



# Allow frontend to talk to backend
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Is line ko dhyaan se dekhein
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG Engine
rag_service = RAGService()

@app.post("/ingest")
async def ingest_video(request: VideoRequest):
    # We access request.url because VideoRequest enforces it exists
    success, message = rag_service.process_video(request.url)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return {"message": "Video processed successfully! You can now chat."}

@app.post("/chat")
async def chat(request: ChatRequest):
    # We access request.question because ChatRequest enforces it exists
    response = rag_service.get_response(request.question)
    return {"response": response}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)