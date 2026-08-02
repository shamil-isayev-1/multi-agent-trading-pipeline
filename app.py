import os, sys
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn
sys.path.insert(0, str(Path(__file__).parent))
from src.pipeline import Pipeline

app = FastAPI()

HTML = open(Path(__file__).parent / "src" / "ui.html").read() if (Path(__file__).parent / "src" / "ui.html").exists() else ""

@app.get("/", response_class=HTMLResponse)
async def index():
    return HTML

@app.post("/generate")
async def generate(request: Request):
    try:
        data = await request.json()
        idea = data.get("idea","").strip()
        instrument = data.get("instrument","MNQ").upper()
        add_logger = data.get("add_logger", False)
        if not idea:
            return JSONResponse({"error":"Trading idea is required"})
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            return JSONResponse({"error":"ANTHROPIC_API_KEY not set"})
        pipeline = Pipeline(api_key=api_key)
        result = pipeline.run(idea=idea, instrument=instrument, add_logger=add_logger)
        return JSONResponse({"success":result["success"],"decision":result["decision"],"instrument":instrument,"strategy_code":result["strategy_code"],"logger_code":result["logger_code"],"iterations":result["iterations"],"analyst_response":result["analyst_response"],"reviewer_response":result["reviewer_response"]})
    except Exception as e:
        return JSONResponse({"error":str(e)})

if __name__ == "__main__":
    port = int(os.environ.get("PORT",8000))
    print(f"\n{'='*50}\n  Multi-Agent Trading Pipeline\n  http://localhost:{port}\n{'='*50}\n")
    uvicorn.run(app, host="0.0.0.0", port=port)
