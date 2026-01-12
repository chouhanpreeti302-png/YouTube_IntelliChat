from pydantic import BaseModel

# This validates that when the frontend sends a video, 
# it actually contains a "url" text string.
class VideoRequest(BaseModel):
    url: str

# This validates that when the frontend asks a question,
# it actually contains a "question" text string.
class ChatRequest(BaseModel):
    question: str