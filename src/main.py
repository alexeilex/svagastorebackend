from fastapi import FastAPI
from pathlib import Path
import sys
from typing import Dict, Any, Optional
import os

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.app.api.v1.routers import router as api_router

def create_app() -> FastAPI:
    app = FastAPI(title="RuStore Application Store")
    
    app.include_router(api_router, prefix="/api/v1")
    
    return app

app = create_app()

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
