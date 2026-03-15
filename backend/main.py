import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="CommunityBridge AI API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class CommunityRequest(BaseModel):
    user_request: str
    mode: Optional[str] = "help"
    language: Optional[str] = "English"
    location: Optional[str] = "our community"
    image_needed: Optional[bool] = True

@app.get("/health")
def health():
    return {"status": "ok", "project": "communitybridge-ai"}

@app.post("/generate")
async def generate(req: CommunityRequest):
    if len(req.user_request) < 10:
        raise HTTPException(400, "Request too short")
    from utils.stream import community_stream
    return StreamingResponse(
        community_stream(
            user_request=req.user_request,
            mode=req.mode,
            language=req.language,
            location=req.location,
            image_needed=req.image_needed
        ),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )
