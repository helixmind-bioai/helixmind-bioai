import os
import cv2
import numpy as np
import pydicom
import nibabel as nib
from typing import List

VIDEO_EXTENSIONS = {'.mp4', '.avi', '.mov', '.mkv'}


def load_image(path: str):
    ext = os.path.splitext(path)[1].lower()
    if ext in {'.nii', '.nii.gz'}:
        img_data = nib.load(path).get_fdata()
        if img_data.ndim == 2:
            img = img_data
        elif img_data.ndim == 3:
            slice_idx = img_data.shape[2] // 2
            img = img_data[:, :, slice_idx]
        elif img_data.ndim == 4:
            time_idx = img_data.shape[3] // 2
            slice_idx = img_data.shape[2] // 2
            img = img_data[:, :, slice_idx, time_idx]
        else:
            raise ValueError('Unsupported NIfTI dimensions')
        img = (img - img.min()) / (img.max() - img.min()) * 255
        return img.astype(np.uint8)
    elif ext == '.dcm':
        ds = pydicom.dcmread(path)
        img = ds.pixel_array.astype(np.float32)
        if img.ndim == 3 and img.shape[2] == 3:
            img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        elif img.ndim != 2:
            raise ValueError('Unsupported DICOM dimensions')
        img = (img - img.min()) / (img.max() - img.min()) * 255
        return img.astype(np.uint8)
    elif ext in VIDEO_EXTENSIONS:
        frames = load_video_frames(path, max_frames=1)
        if not frames:
            raise ValueError('Unable to read video')
        return frames[0]
    else:
        img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError('Unsupported image format')
        return img


def load_video_frames(path: str, max_frames: int = 30):
    cap = cv2.VideoCapture(path)
    frames = []
    count = 0
    while count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        frames.append(gray)
        count += 1
    cap.release()
    return frames
