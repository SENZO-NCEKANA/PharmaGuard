"""
Packaging visual similarity engine.

Tries three approaches in order of quality:
  1. CLIP  (open_clip)       — best, ~350 MB download on first use
  2. ResNet50 (torchvision)  — good, ~100 MB download on first use
  3. Color histogram + SSIM  — always available, no download required
"""

import io
import logging
from typing import Any

import numpy as np

logger = logging.getLogger(__name__)

# Lazy globals for heavy models
_clip_model = None
_clip_preprocess = None
_clip_device = None

_resnet_model = None


# ---------------------------------------------------------------------------
# Embedding backends
# ---------------------------------------------------------------------------


def _get_clip():
    global _clip_model, _clip_preprocess, _clip_device
    if _clip_model is None:
        import open_clip
        import torch

        from app.core.config import settings

        device = "cuda" if settings.USE_GPU and torch.cuda.is_available() else "cpu"
        # Config stores "ViT-B/32"; open_clip uses "ViT-B-32"
        model_tag = settings.CLIP_MODEL_NAME.replace("/", "-")
        logger.info("Loading CLIP model: %s on %s", model_tag, device)
        model, _, preprocess = open_clip.create_model_and_transforms(model_tag, pretrained="openai")
        model.eval()
        _clip_model = model.to(device)
        _clip_preprocess = preprocess
        _clip_device = device
    return _clip_model, _clip_preprocess, _clip_device


def _embed_clip(image_bytes: bytes) -> np.ndarray:
    import torch
    from PIL import Image as PILImage

    model, preprocess, device = _get_clip()
    img = PILImage.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = preprocess(img).unsqueeze(0).to(device)
    with torch.no_grad():
        features = model.encode_image(tensor)
        features = features / features.norm(dim=-1, keepdim=True)
    return features.cpu().numpy()[0]


def _get_resnet():
    global _resnet_model
    if _resnet_model is None:
        import torch
        import torchvision.models as models

        logger.info("Loading ResNet50 fallback model")
        backbone = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V1)
        backbone.fc = torch.nn.Identity()
        backbone.eval()
        _resnet_model = backbone
    return _resnet_model


def _embed_resnet(image_bytes: bytes) -> np.ndarray:
    import torch
    import torchvision.transforms as T
    from PIL import Image as PILImage

    transform = T.Compose(
        [
            T.Resize(256),
            T.CenterCrop(224),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ]
    )
    model = _get_resnet()
    img = PILImage.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = transform(img).unsqueeze(0)
    with torch.no_grad():
        features = model(tensor).cpu().numpy()[0]
    norm = np.linalg.norm(features)
    return features / (norm + 1e-8)


def _embed_histogram(image_bytes: bytes) -> np.ndarray:
    """32-bin per-channel RGB histogram, L2-normalised."""
    from PIL import Image as PILImage

    img = PILImage.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((128, 128))
    arr = np.array(img, dtype=np.float32)
    bins = 32
    hist = np.concatenate(
        [np.histogram(arr[:, :, c].ravel(), bins=bins, range=(0, 256))[0] for c in range(3)]
    ).astype(np.float32)
    norm = np.linalg.norm(hist)
    return hist / (norm + 1e-8)


def _ssim_score(image_bytes1: bytes, image_bytes2: bytes) -> float:
    """Structural similarity (skimage). Returns 0 on failure."""
    try:
        from PIL import Image as PILImage
        from skimage.metrics import structural_similarity as ssim

        size = (256, 256)
        img1 = np.array(PILImage.open(io.BytesIO(image_bytes1)).convert("L").resize(size))
        img2 = np.array(PILImage.open(io.BytesIO(image_bytes2)).convert("L").resize(size))
        score = ssim(img1, img2, data_range=255)
        return float(max(0.0, score))
    except Exception as exc:
        logger.warning("SSIM computation failed: %s", exc)
        return 0.0


# ---------------------------------------------------------------------------
# Cosine similarity helper
# ---------------------------------------------------------------------------


def _cosine(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def compute_image_similarity(
    image1_bytes: bytes,
    image2_bytes: bytes,
) -> dict[str, Any]:
    """
    Compute visual similarity between two packaging images.

    Returns:
        Dict with similarity_score (0-100), risk_level, and method used.
    """
    # --- Try CLIP ---
    try:
        emb1 = _embed_clip(image1_bytes)
        emb2 = _embed_clip(image2_bytes)
        cos = _cosine(emb1, emb2)
        score = round(max(0.0, min(1.0, cos)) * 100.0, 1)
        method = "CLIP"
    except Exception as clip_err:
        logger.warning("CLIP unavailable (%s), trying ResNet50", clip_err)

        # --- Try ResNet50 ---
        try:
            emb1 = _embed_resnet(image1_bytes)
            emb2 = _embed_resnet(image2_bytes)
            cos = _cosine(emb1, emb2)
            score = round(max(0.0, min(1.0, cos)) * 100.0, 1)
            method = "ResNet50"
        except Exception as resnet_err:
            logger.warning("ResNet50 unavailable (%s), using histogram+SSIM", resnet_err)

            # --- Histogram + SSIM fallback (always works) ---
            emb1 = _embed_histogram(image1_bytes)
            emb2 = _embed_histogram(image2_bytes)
            hist_sim = _cosine(emb1, emb2)
            ssim_sim = _ssim_score(image1_bytes, image2_bytes)
            # Equal blend of both
            score = round(((hist_sim + ssim_sim) / 2.0) * 100.0, 1)
            method = "histogram+SSIM"

    if score >= 80:
        risk_level = "high"
    elif score >= 55:
        risk_level = "medium"
    else:
        risk_level = "low"

    return {
        "similarity_score": score,
        "risk_level": risk_level,
        "method": method,
    }
