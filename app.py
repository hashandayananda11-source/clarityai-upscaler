import os, uuid, subprocess, shutil
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

BASE = Path(__file__).parent
UPLOADS = BASE / "work" / "uploads"
OUTPUTS = BASE / "work" / "outputs"
UPLOADS.mkdir(parents=True, exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

# Configure these paths after installing FFmpeg and Real-ESRGAN ncnn Vulkan.
FFMPEG = os.getenv("FFMPEG", "ffmpeg")
REALESRGAN = os.getenv("REALESRGAN", "realesrgan-ncnn-vulkan")
MODEL = os.getenv("REALESRGAN_MODEL", "realesrgan-x4plus")

app = FastAPI(title="AI Video Upscaler 1080p")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")

@app.get("/")
def home():
    return FileResponse(BASE / "static" / "index.html")

@app.post("/api/upscale")
async def upscale(video: UploadFile = File(...)):
    allowed = {".mp4", ".mov", ".mkv", ".webm"}
    suffix = Path(video.filename or "").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, "Upload MP4, MOV, MKV, or WEBM video.")
    job = uuid.uuid4().hex
    src = UPLOADS / f"{job}{suffix}"
    frames = BASE / "work" / job / "frames"
    enhanced = BASE / "work" / job / "enhanced"
    frames.mkdir(parents=True)
    enhanced.mkdir(parents=True)
    out = OUTPUTS / f"{job}_1080p.mp4"

    with src.open("wb") as f:
        shutil.copyfileobj(video.file, f)

    try:
        # Extract frames. Keep source frame rate; audio is reattached at the end.
        subprocess.run([FFMPEG, "-y", "-i", str(src), "-vsync", "0",
                        str(frames / "%08d.png")], check=True, capture_output=True)
        # AI enhancement per frame using Real-ESRGAN ncnn Vulkan.
        subprocess.run([REALESRGAN, "-i", str(frames), "-o", str(enhanced),
                        "-n", MODEL, "-f", "png"], check=True, capture_output=True)
        # Fit enhanced frames to 1920x1080, preserve aspect ratio with black padding.
        subprocess.run([FFMPEG, "-y", "-framerate", "30", "-i",
                        str(enhanced / "%08d.png"), "-i", str(src),
                        "-map", "0:v:0", "-map", "1:a?", "-vf",
                        "scale=1920:1080:force_original_aspect_ratio=decrease,"
                        "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-c:a", "aac", "-shortest", str(out)],
                       check=True, capture_output=True)
    except FileNotFoundError as e:
        raise HTTPException(503, f"Missing dependency: {e}. Install FFmpeg and Real-ESRGAN ncnn Vulkan.")
    except subprocess.CalledProcessError as e:
        detail = (e.stderr or b"Processing failed").decode(errors="ignore")[-1800:]
        raise HTTPException(500, detail)
    finally:
        shutil.rmtree(BASE / "work" / job, ignore_errors=True)
        src.unlink(missing_ok=True)

    return {"download_url": f"/api/download/{out.name}", "filename": out.name}

@app.get("/api/download/{filename}")
def download(filename: str):
    path = OUTPUTS / Path(filename).name
    if not path.exists():
        raise HTTPException(404, "Output not found or expired.")
    return FileResponse(path, media_type="video/mp4", filename=path.name)
