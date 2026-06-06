import tempfile
import os
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path

from backend.ocr.extractor import GachaOCR
from backend.utils.data_manager import GachaDataManager, CatalogManager
from backend.models import PoolType

# Initialize FastAPI app
app = FastAPI(title="Gacha Record", version="1.0.0")

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend static files
frontend_path = Path(__file__).parent.parent / "frontend"
app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")

# Initialize OCR
ocr = GachaOCR()
data_manager = GachaDataManager()

# In-memory session storage (will be replaced by browser session if needed)
session_data = {}


class UploadResponse(BaseModel):
    success: bool
    message: str
    records_count: int = 0


class ExportResponse(BaseModel):
    success: bool
    data: dict = None
    message: str = ""


@app.get("/")
async def root():
    """Serve the main frontend page"""
    return FileResponse(frontend_path / "index.html")


@app.post("/api/upload")
async def upload_screenshots(
    pool_type: PoolType,
    files: list[UploadFile] = File(...)
):
    """
    Upload and process gacha screenshots
    """
    try:
        if not files:
            raise HTTPException(status_code=400, detail="No files uploaded")

        # Save uploaded files temporarily
        temp_dir = tempfile.mkdtemp()
        temp_paths = []

        for file in files:
            if not file.filename:
                continue

            # Only accept image files
            if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                continue

            file_path = Path(temp_dir) / file.filename
            content = await file.read()
            file_path.write_bytes(content)
            temp_paths.append(str(file_path))

        # Process images with OCR
        records = ocr.process_image_batch(temp_paths, pool_type)

        # Clean up temp files
        for path in temp_paths:
            try:
                os.remove(path)
            except:
                pass
        os.rmdir(temp_dir)

        if not records:
            return UploadResponse(
                success=False,
                message="No pull records extracted from images",
                records_count=0
            )

        # Store records in session
        if pool_type not in session_data:
            session_data[pool_type] = []
        session_data[pool_type].extend(records)

        return UploadResponse(
            success=True,
            message=f"Successfully extracted {len(records)} pull records",
            records_count=len(records)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/append-json")
async def append_json(
    pool_type: PoolType,
    file: UploadFile = File(...)
):
    """
    Append existing JSON records with new ones
    """
    try:
        content = await file.read()
        json_str = content.decode('utf-8')

        # Parse uploaded JSON
        existing_pools = data_manager.import_json(json_str)
        existing_records = existing_pools[pool_type].records

        # Merge with current session records
        if pool_type in session_data:
            merged = data_manager.merge_records(existing_records, session_data[pool_type])
            session_data[pool_type] = merged

        return {
            "success": True,
            "message": f"Merged records for {pool_type} pool",
            "total_records": len(session_data.get(pool_type, []))
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/export")
async def export_data():
    """
    Export all session pull records as JSON
    """
    try:
        # Create pool data from session
        pools = data_manager.create_empty_pools()
        for pool_type in ["limited", "standard", "arc"]:
            if pool_type in session_data:
                pools[pool_type].records = session_data[pool_type]
                pools[pool_type].total_pulls = len(session_data[pool_type])

        json_data = data_manager.export_json(pools)
        data_dict = data_manager.records_to_dict(pools)

        return ExportResponse(
            success=True,
            data=data_dict,
            message="Export successful"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/clear-session")
async def clear_session(pool_type: PoolType = None):
    """
    Clear session data for specific pool or all pools
    """
    try:
        if pool_type:
            if pool_type in session_data:
                del session_data[pool_type]
        else:
            session_data.clear()

        return {
            "success": True,
            "message": "Session cleared successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/session-status")
async def session_status():
    """
    Get current session status
    """
    return {
        "limited": len(session_data.get("limited", [])),
        "standard": len(session_data.get("standard", [])),
        "arc": len(session_data.get("arc", [])),
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Gacha Record API is running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5173)
