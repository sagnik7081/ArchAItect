import subprocess
import tempfile
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from app.core.security import get_current_user

router = APIRouter()

@router.post("/export/png")
def export_png(mermaid_code: str, user=Depends(get_current_user)):
    with tempfile.NamedTemporaryFile(suffix=".mmd", delete=False) as mmd:
        mmd.write(mermaid_code.encode())

    png_path = mmd.name.replace(".mmd", ".png")

    subprocess.run([
        "mmdc",
        "-i", mmd.name,
        "-o", png_path
    ], check=True)

    return FileResponse(png_path, filename="architecture.png")
