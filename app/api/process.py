from fastapi import APIRouter, HTTPException
import numpy as np
from app.utils.image_io import load_image
from app.db import SessionLocal
from app.models import ProcessResult, UploadRecord

router = APIRouter()


@router.get('/process')
def process_image(path: str, method: str = 'canny'):
    try:
        img = load_image(path)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    if method == 'canny':
        import cv2
        edges = cv2.Canny(img, 100, 200)
    elif method == 'sobel':
        import cv2
        sobelx = cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=5)
        sobely = cv2.Sobel(img, cv2.CV_64F, 0, 1, ksize=5)
        edges = np.sqrt(sobelx**2 + sobely**2).astype(np.uint8)
    elif method == 'prewitt':
        import cv2
        kernelx = np.array([[1,1,1],[0,0,0],[-1,-1,-1]])
        kernely = np.array([[-1,0,1],[-1,0,1],[-1,0,1]])
        prewittx = cv2.filter2D(img, -1, kernelx)
        prewitty = cv2.filter2D(img, -1, kernely)
        edges = np.sqrt(prewittx**2 + prewitty**2).astype(np.uint8)
    elif method == 'roberts':
        import cv2
        robertsx = np.array([[1,0],[0,-1]])
        robertsy = np.array([[0,1],[-1,0]])
        roberts_x = cv2.filter2D(img, -1, robertsx)
        roberts_y = cv2.filter2D(img, -1, robertsy)
        edges = np.sqrt(roberts_x**2 + roberts_y**2).astype(np.uint8)
    elif method == 'laplacian':
        import cv2
        edges = cv2.Laplacian(img, cv2.CV_64F).astype(np.uint8)
    else:
        import cv2
        edges = cv2.Canny(img, 100, 200)

    edge_count = int(np.sum(edges > 0))
    result = {
        'status': 'processed',
        'method': method,
        'shape': edges.shape,
        'edge_pixels': edge_count,
    }

    session = SessionLocal()
    try:
        upload_record = session.query(UploadRecord).filter(UploadRecord.path == path).first()
        upload_id = upload_record.id if upload_record else None
        record = ProcessResult(
            upload_id=upload_id,
            method=method,
            status='processed',
            shape=str(edges.shape),
            edge_pixels=edge_count,
            details=None,
        )
        session.add(record)
        session.commit()
    except Exception:
        session.rollback()
    finally:
        session.close()

    return result