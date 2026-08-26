# src/api/routers/upload.py
from fastapi import APIRouter, UploadFile, File, HTTPException
import zipfile, tempfile, os, shutil

router = APIRouter(prefix="/upload", tags=["repos"])

@router.post("/zip")
async def upload_repo_zip(file: UploadFile = File(...)):
    if not file.filename.endswith(".zip"):
        raise HTTPException(400, "Upload a .zip file")

    with tempfile.TemporaryDirectory() as td:
        zip_path = os.path.join(td, file.filename)
        with open(zip_path, "wb") as f:
            f.write(await file.read())
        with zipfile.ZipFile(zip_path) as z:
            z.extractall(td)

        repo_name = os.path.splitext(file.filename)[0]
        dest_root = os.path.join("data", "repos")
        os.makedirs(dest_root, exist_ok=True)
        repo_dir = os.path.join(dest_root, repo_name)

        if os.path.exists(repo_dir):
            shutil.rmtree(repo_dir)
        shutil.copytree(td, repo_dir, dirs_exist_ok=True)

    return {"ok": True, "path": repo_dir}
