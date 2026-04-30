import os
import numpy as np
from app.utils.image_io import load_image

DEFAULT_MODEL_PATH = os.getenv('MONAI_PRETRAINED_MODEL', 'models/monai_unet.pth')


def _load_torch_monai():
    try:
        import torch
        from monai.networks.nets import UNet
        from monai.transforms import Compose, AddChannel, ScaleIntensity, EnsureType
    except ImportError as exc:
        raise ImportError(
            'MONAI and torch are required for segmentation. Install torch and monai, or provide a pretrained model path.'
        ) from exc
    return torch, UNet, Compose, AddChannel, ScaleIntensity, EnsureType


def create_unet_model(spatial_dims: int = 2, in_channels: int = 1, out_channels: int = 1):
    _, UNet, _, _, _, _ = _load_torch_monai()
    return UNet(
        spatial_dims=spatial_dims,
        in_channels=in_channels,
        out_channels=out_channels,
        channels=(16, 32, 64, 128, 256),
        strides=(2, 2, 2, 2),
        num_res_units=2,
    )


def build_segmentation_tensor(image: np.ndarray):
    torch, _, Compose, AddChannel, ScaleIntensity, EnsureType = _load_torch_monai()
    transform = Compose([
        AddChannel(),
        ScaleIntensity(),
        EnsureType(),
    ])
    tensor = transform(image)
    if tensor.ndim == 3:
        tensor = tensor.unsqueeze(0)
    return tensor


def _fallback_threshold_mask(image: np.ndarray) -> np.ndarray:
    if image.ndim > 2:
        if image.shape[-1] in (3, 4):
            image = np.mean(image[..., :3], axis=-1)
        else:
            image = np.mean(image, axis=0)
    image = image.astype(np.float32)
    threshold = np.mean(image)
    mask = (image > threshold).astype(np.uint8) * 255
    return mask


def segment_image(path: str, model_path: str | None = None, output_dir: str = 'reports') -> dict:
    os.makedirs(output_dir, exist_ok=True)
    image = load_image(path)
    mask_path = os.path.join(output_dir, f'{os.path.basename(path)}_mask.png')
    model_loaded = False
    selected_model = model_path or DEFAULT_MODEL_PATH

    if selected_model and os.path.exists(selected_model):
        torch, _, _, _, _, _ = _load_torch_monai()
        tensor = build_segmentation_tensor(image)
        model = create_unet_model()
        model.load_state_dict(torch.load(selected_model, map_location='cpu'))
        model.eval()
        with torch.no_grad():
            output = model(tensor)
            if output.ndim == 4:
                output = output[0, 0]
            mask = torch.sigmoid(output).cpu().numpy()
            mask = (mask > 0.5).astype(np.uint8) * 255
        model_loaded = True
    else:
        mask = _fallback_threshold_mask(image)

    from PIL import Image
    Image.fromarray(mask.astype(np.uint8)).save(mask_path)
    coverage = float(np.mean(mask > 0))
    status = 'segmented' if model_loaded else 'segmented_with_fallback_threshold'
    return {
        'status': status,
        'mask_path': mask_path,
        'coverage': coverage,
        'shape': mask.shape,
        'model_used': selected_model if model_loaded else None,
    }
