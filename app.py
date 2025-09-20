import os
import json
import uuid
import shutil
import asyncio
import tempfile
import zipfile
import time
from datetime import datetime
from typing import Dict, List, Optional, Literal, Any
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Models
class AppConfig(BaseModel):
    ollama_url: str
    model: str
    temperature: float = 0.1
    num_ctx: int = 4096
    concurrency: int = 1
    max_chars: int = 400_000
    prompt_path: str = "prompt.txt"
    output_dir: str = "results"

class FileTask(BaseModel):
    rel_path: str
    abs_path: str
    status: Literal["queued", "processing", "done", "error", "skipped"] = "queued"
    error: Optional[str] = None
    duration_ms: Optional[int] = None

class JobStatus(BaseModel):
    job_id: str
    start_time: str
    files_total: int = 0
    files_processed: int = 0
    files_success: int = 0
    files_failed: int = 0
    files_skipped: int = 0
    status: Literal["running", "completed", "failed"] = "running"
    tasks: List[FileTask] = []

# Global state
CONFIG_PATH = "config.json"
JOBS: Dict[str, JobStatus] = {}
DEFAULT_CONFIG = AppConfig(
    ollama_url="http://localhost:11434",
    model="qwen2.5-coder:3b"
)

# Initialize FastAPI
app = FastAPI(title="VB Codebase Formalizer")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper functions
def load_config() -> AppConfig:
    """Load configuration from file or return default"""
    try:
        with open(CONFIG_PATH, "r") as f:
            return AppConfig(**json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_CONFIG

def save_config(config: AppConfig) -> None:
    """Save configuration to file"""
    with open(CONFIG_PATH, "w") as f:
        json.dump(config.model_dump(), f, indent=2)

def load_prompt_template(path: str) -> str:
    """Load prompt template from file"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            if "<<<CODE>>>" not in content:
                raise ValueError("Prompt template must contain <<<CODE>>> placeholder")
            return content
    except FileNotFoundError:
        raise ValueError(f"Prompt template file not found: {path}")

async def call_ollama(config: AppConfig, prompt: str) -> str:
    """Call Ollama API to generate formalized code"""
    async with httpx.AsyncClient(timeout=300) as client:
        response = await client.post(
            f"{config.ollama_url}/api/generate",
            json={
                "model": config.model,
                "prompt": prompt,
                "options": {
                    "temperature": config.temperature,
                    "num_ctx": config.num_ctx
                },
                "stream": False
            }
        )
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Ollama API error: {response.text}")
        
        result = response.json()
        return result.get("response", "")

# API endpoints
@app.get("/api/ping")
async def ping(url: Optional[str] = None):
    """Test connection to Ollama server"""
    config = load_config()
    target_url = url or config.ollama_url
    
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(f"{target_url}/api/version")
            return {"status": "success", "version": response.json()}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    return load_config()

@app.post("/api/config")
async def update_config(config: AppConfig):
    """Update configuration"""
    save_config(config)
    return {"status": "success"}

# Phase 1: Folder intake and file queue endpoints
@app.post("/api/start")
async def start_job(background_tasks: BackgroundTasks, files: List[UploadFile] = File(...)):
    """Start a new formalization job with uploaded files"""
    config = load_config()
    job_id = str(uuid.uuid4())
    
    # Create job output directory
    output_dir = Path(config.output_dir) / job_id
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create job status
    job_status = JobStatus(
        job_id=job_id,
        start_time=datetime.now().isoformat(),
        files_total=len([f for f in files if f.filename.lower().endswith('.vb')])
    )
    
    # Process files and create tasks
    tasks = []
    for file in files:
        if not file.filename.lower().endswith('.vb'):
            continue
            
        rel_path = file.filename
        abs_path = output_dir / "input" / rel_path
        
        # Create directory structure
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save uploaded file
        content = await file.read()
        with open(abs_path, "wb") as f:
            f.write(content)
        
        # Create task
        task = FileTask(rel_path=rel_path, abs_path=str(abs_path))
        tasks.append(task)
    
    job_status.tasks = tasks
    JOBS[job_id] = job_status
    
    # Start processing in background
    background_tasks.add_task(process_job, job_id, config)
    
    return {"job_id": job_id, "files_total": job_status.files_total}

@app.get("/api/progress")
async def get_progress(job_id: str):
    """Get job progress"""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return JOBS[job_id]

@app.get("/api/download")
async def download_results(job_id: str):
    """Download job results as ZIP file"""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = JOBS[job_id]
    config = load_config()
    output_dir = Path(config.output_dir) / job_id / "output"
    
    if not output_dir.exists():
        raise HTTPException(status_code=404, detail="No results found")
    
    # Create a temporary file for the ZIP
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")
    temp_file.close()
    
    # Create ZIP file with results
    with zipfile.ZipFile(temp_file.name, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for task in job.tasks:
            if task.status == "done":
                rel_path = task.rel_path
                output_file = output_dir / rel_path
                if output_file.exists():
                    zipf.write(output_file, arcname=rel_path)
    
    return FileResponse(
        temp_file.name,
        media_type="application/zip",
        filename=f"formalized_vb_{job_id}.zip",
        background=BackgroundTasks().add_task(lambda: os.unlink(temp_file.name))
    )

@app.get("/api/report")
async def download_run_report(job_id: str):
    """Download job run report as JSON file"""
    if job_id not in JOBS:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = JOBS[job_id]
    config = load_config()
    
    # Create comprehensive report
    report = {
        "job_id": job_id,
        "start_time": job.start_time,
        "completion_time": datetime.now().isoformat() if job.status != "running" else None,
        "status": job.status,
        "configuration": {
            "ollama_url": config.ollama_url,
            "model": config.model,
            "temperature": config.temperature,
            "num_ctx": config.num_ctx,
            "max_chars": config.max_chars
        },
        "summary": {
            "files_total": job.files_total,
            "files_processed": job.files_processed,
            "files_success": job.files_success,
            "files_failed": job.files_failed,
            "files_skipped": job.files_skipped
        },
        "tasks": [
            {
                "file": task.rel_path,
                "status": task.status,
                "error": task.error,
                "duration_ms": task.duration_ms
            }
            for task in job.tasks
        ]
    }
    
    # Create temporary JSON file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json", mode='w')
    json.dump(report, temp_file, indent=2, ensure_ascii=False)
    temp_file.close()
    
    return FileResponse(
        temp_file.name,
        media_type="application/json",
        filename=f"vb_formalization_report_{job_id}.json",
        background=BackgroundTasks().add_task(lambda: os.unlink(temp_file.name))
    )

async def process_job(job_id: str, config: AppConfig):
    """Process all files in the job"""
    if job_id not in JOBS:
        return
    
    job = JOBS[job_id]
    output_dir = Path(config.output_dir) / job_id / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load prompt template
    try:
        prompt_template = load_prompt_template(config.prompt_path)
    except ValueError as e:
        job.status = "failed"
        job.tasks[0].error = f"Error loading prompt template: {str(e)}"
        return
    
    # Create log file
    log_file = Path(config.output_dir) / job_id / "run.log"
    with open(log_file, "w", encoding="utf-8") as f:
        f.write(f"Job started: {job.start_time}\n")
        f.write(f"Model: {config.model}\n")
        f.write(f"Ollama URL: {config.ollama_url}\n")
        f.write(f"Files to process: {job.files_total}\n\n")
    
    # Process each file
    for task in job.tasks:
        # Update status
        task.status = "processing"
        job.files_processed += 1
        
        try:
            # Read file content
            with open(task.abs_path, "r", encoding="utf-8", errors="replace") as f:
                code_content = f.read()
            
            # Log processing start
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(f"Processing: {task.rel_path}\n")
            
            # Check file size
            if len(code_content) > config.max_chars:
                task.status = "skipped"
                task.error = f"File too large: {len(code_content)} chars (max: {config.max_chars})"
                job.files_skipped += 1
                
                # Log skip
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(f"  SKIPPED: {task.error}\n")
                continue
            
            # Process file with Ollama
            start_time = time.time()
            
            # Create prompt by replacing placeholder
            prompt = prompt_template.replace("<<<CODE>>>", code_content)
            
            # Call Ollama API
            try:
                formalized_code = await call_ollama(config, prompt)
                
                # Extract code from response if needed (in case model adds explanations)
                formalized_code = extract_vb_code(formalized_code)
                
                # Save formalized code
                output_file = output_dir / task.rel_path
                output_file.parent.mkdir(parents=True, exist_ok=True)
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(formalized_code)
                
                # Update task status
                task.status = "done"
                task.duration_ms = int((time.time() - start_time) * 1000)
                job.files_success += 1
                
                # Log success
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(f"  SUCCESS: {task.duration_ms}ms\n")
                
            except Exception as e:
                # Handle Ollama API errors
                task.status = "error"
                task.error = f"Ollama API error: {str(e)}"
                job.files_failed += 1
                
                # Log error
                with open(log_file, "a", encoding="utf-8") as f:
                    f.write(f"  ERROR: {str(e)}\n")
            
        except Exception as e:
            # Handle file processing errors
            task.status = "error"
            task.error = str(e)
            job.files_failed += 1
            
            # Log error
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(f"  ERROR: {str(e)}\n")
    
    # Update job status
    job.status = "completed"
    
    # Log completion
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"\nJob completed: {datetime.now().isoformat()}\n")
        f.write(f"Total files: {job.files_total}\n")
        f.write(f"Successful: {job.files_success}\n")
        f.write(f"Failed: {job.files_failed}\n")
        f.write(f"Skipped: {job.files_skipped}\n")

def extract_vb_code(text):
    """Extract VB code from model response, handling potential markdown code blocks"""
    # Check if the response contains code blocks
    if "```vb" in text.lower() or "```visual basic" in text.lower():
        # Find all code blocks
        import re
        code_blocks = re.findall(r"```(?:vb|visual basic)(.*?)```", text, re.DOTALL | re.IGNORECASE)
        if code_blocks:
            # Use the largest code block
            return max(code_blocks, key=len).strip()
    
    # If no code blocks found or extraction failed, return the original text
    # This handles cases where the model directly returns code without markdown
    return text

# Serve static files
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=7861, reload=True)
