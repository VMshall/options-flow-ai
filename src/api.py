from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from src.analyzer import analyze_options_flow
from typing import List, Optional
import traceback

app = FastAPI(title="Options Flow AI")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class FlowItem(BaseModel):
    strike: float
    expiry: str
    type: str  # call | put
    volume: int
    open_interest: int
    premium_usd: float
    unusual_score: Optional[float] = None


class FlowRequest(BaseModel):
    ticker: str
    flow_data: List[FlowItem]


@app.post("/analyze")
async def analyze(req: FlowRequest):
    if not req.ticker.strip():
        raise HTTPException(400, "Ticker required")
    if not req.flow_data:
        raise HTTPException(400, "Flow data required")
    try:
        flow = [f.model_dump() for f in req.flow_data]
        return analyze_options_flow(req.ticker.upper(), flow)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(500, str(e))


@app.get("/health")
def health():
    return {"status": "ok"}


app.mount("/", StaticFiles(directory="frontend", html=True), name="static")
