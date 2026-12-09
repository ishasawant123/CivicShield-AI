import io
import json
import os
import threading

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE, "models", "infrastructure_model.pt")
LABELS_PATH = os.path.join(BASE, "models", "labels.json")

MIN_CONFIDENCE = 0.60          # below this we say "not sure"
_lock = threading.Lock()
_state = {"model": None, "labels": None}


def _load():
    """Load the trained model once. Returns True if it is ready."""
    if _state["model"] is not None:
        return True
    with _lock:
        if _state["model"] is not None:
            return True
        if not (os.path.exists(MODEL_PATH) and os.path.exists(LABELS_PATH)):
            return False
        try:
            import torch
            model = torch.jit.load(MODEL_PATH, map_location="cpu").eval()
            with open(LABELS_PATH, encoding="utf-8") as f:
                labels = json.load(f)
        except Exception:
            return False
        _state["model"], _state["labels"] = model, labels
        return True


def classify(image_bytes):
    """
    Returns {"available": False} if no trained model exists, otherwise
    {"available": True, "predictions": [(label, probability), ...]} (top 3).
    """
    if not _load():
        return {"available": False}

    import numpy as np
    import torch
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = 50_000_000
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB").resize((224, 224))
    except Exception:
        return {"available": True, "predictions": [], "error": "unreadable"}

    arr = np.asarray(img, dtype=np.float32) / 255.0
    mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    arr = (arr - mean) / std
    tensor = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0)

    with torch.no_grad():
        probs = torch.softmax(_state["model"](tensor), dim=1)[0]

    top = torch.topk(probs, k=min(3, len(_state["labels"])))
    preds = [(_state["labels"][int(i)], float(p)) for p, i in zip(top.values, top.indices)]
    return {"available": True, "predictions": preds}