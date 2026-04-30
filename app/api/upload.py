from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil
import os
from app.db import SessionLocal
from app.models import UploadRecord

router = APIRouter()

UPLOAD_DIR = 'uploads'
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.nii', '.nii.gz', '.dcm', '.mp4', '.avi', '.mov', '.mkv'}

@router.post('/upload')
async def upload_file(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Formato não suportado: {ext}. Suportados: {', '.join(ALLOWED_EXTENSIONS)}")

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, 'wb') as buffer:
        shutil.copyfileobj(file.file, buffer)

    session = SessionLocal()
    try:
        upload_type = 'video' if ext in {'.mp4', '.avi', '.mov', '.mkv'} else 'image'
        record = UploadRecord(filename=file.filename, path=file_path, file_type=upload_type)
        session.add(record)
        session.commit()
        session.refresh(record)
    except Exception:
        session.rollback()
        raise HTTPException(status_code=500, detail='Erro ao salvar metadados de upload')
    finally:
        session.close()

    return {'filename': file.filename, 'status': 'uploaded', 'type': upload_type, 'record_id': record.id}