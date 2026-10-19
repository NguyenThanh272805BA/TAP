"""
YOLO Reflex Vision Engine for Real-Time Object Recognition.
Provides instant, high-confidence (80-95%) pixel-based detection across 80 COCO classes,
serving as the primary visual anchor before fine-grained OWL-ViT micro-part grounding.
"""

import os
import sys
import time
from typing import Dict, List, Any, Optional, Union
from PIL import Image

try:
    from ultralytics import YOLO
except ImportError:
    YOLO = None

from app.ml_models.vision_taxonomy import (
    OBJECT_PARTS_TAXONOMY,
    get_part_info,
    lookup_forest_word
)

# Canonical mapping from COCO dataset labels to pedagogical English learning concepts
COCO_CANONICAL_MAP = {
    "cell phone": "phone",
    "dining table": "table",
    "potted plant": "plant",
    "couch": "sofa",
    "hair drier": "hair dryer",
    "sports ball": "ball",
    "baseball bat": "bat",
    "baseball glove": "glove",
    "tennis racket": "racket",
    "wine glass": "glass",
    "hot dog": "hotdog"
}


class YoloDetectorEngine:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(YoloDetectorEngine, cls).__new__(cls)
        return cls._instance

    def __init__(self, model_name: str = "yolov8n.pt", lazy: bool = True):
        if hasattr(self, "_initialized") and self._initialized:
            return

        self._initialized = True
        self.model = None
        self.is_loaded = False
        self.model_name = model_name

        # Locate model weights
        workspace_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
        candidates = [
            os.path.join(workspace_root, model_name),
            os.path.join(os.path.dirname(__file__), "saved_models", model_name),
            model_name
        ]
        self.model_path = next((c for c in candidates if os.path.exists(c)), model_name)

        if not lazy:
            self.load_model()

    def load_model(self) -> bool:
        if self.is_loaded and self.model is not None:
            return True

        if YOLO is None:
            print("[YoloEngine] Ultralytics package is not installed.")
            return False

        try:
            t0 = time.time()
            print(f"[YoloEngine] Loading YOLO detector from: {self.model_path}...")
            self.model = YOLO(self.model_path)
            self.is_loaded = True
            print(f"[YoloEngine] YOLO detector loaded successfully in {(time.time() - t0)*1000:.1f}ms.")
            return True
        except Exception as e:
            print(f"[YoloEngine] Failed to load YOLO: {e}")
            self.is_loaded = False
            return False

    def detect_objects(
        self,
        image_input: Union[Image.Image, str],
        conf_threshold: float = 0.20,
        reticle_roi: Optional[List[float]] = None,
        max_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Runs visual object detection on the input image.
        Returns normalized bounding boxes [ymin, xmin, ymax, xmax] with confidence and metadata.
        """
        if not self.is_loaded:
            if not self.load_model():
                return []

        try:
            if isinstance(image_input, str):
                pil_img = Image.open(image_input)
            else:
                pil_img = image_input

            if pil_img.mode != "RGB":
                pil_img = pil_img.convert("RGB")

            orig_w, orig_h = pil_img.size

            # Run inference (fast CPU 30-50ms)
            results = self.model(pil_img, conf=conf_threshold, verbose=False)

            detections = []
            for r in results:
                if not hasattr(r, "boxes") or r.boxes is None:
                    continue
                for box in r.boxes:
                    cls_id = int(box.cls[0])
                    raw_cls = r.names[cls_id]
                    conf = float(box.conf[0])
                    xyxyn = box.xyxyn[0].tolist()  # [xmin, ymin, xmax, ymax]
                    xmin, ymin, xmax, ymax = xyxyn

                    norm_box = {
                        "ymin": round(max(0.0, min(1.0, ymin)), 4),
                        "xmin": round(max(0.0, min(1.0, xmin)), 4),
                        "ymax": round(max(0.0, min(1.0, ymax)), 4),
                        "xmax": round(max(0.0, min(1.0, xmax)), 4),
                        "pixel_box": [
                            int(xmin * orig_w),
                            int(ymin * orig_h),
                            int(xmax * orig_w),
                            int(ymax * orig_h)
                        ]
                    }

                    # Filter out giant bounding boxes covering > 85% image (scene noise)
                    bw = norm_box["xmax"] - norm_box["xmin"]
                    bh = norm_box["ymax"] - norm_box["ymin"]
                    if bw > 0.95 and bh > 0.95:
                        continue

                    # Canonicalize word
                    canonical_word = COCO_CANONICAL_MAP.get(raw_cls.lower(), raw_cls.lower())

                    # Reticle distance check
                    is_in_reticle = False
                    dist_to_reticle = 999.0
                    if reticle_roi and len(reticle_roi) == 4:
                        rx1, ry1, rx2, ry2 = reticle_roi
                        rx_center = (rx1 + rx2) / 2.0
                        ry_center = (ry1 + ry2) / 2.0
                        rw = max(0.01, rx2 - rx1)
                        rh = max(0.01, ry2 - ry1)
                        bx_center = (xmin + xmax) / 2.0
                        by_center = (ymin + ymax) / 2.0

                        if (rx1 - rw * 0.25 <= bx_center <= rx2 + rw * 0.25) and (ry1 - rh * 0.25 <= by_center <= ry2 + rh * 0.25):
                            is_in_reticle = True
                        dist_to_reticle = ((bx_center - rx_center) / rw) ** 2 + ((by_center - ry_center) / rh) ** 2

                    # Enrich with pedagogical dictionary
                    meta = get_part_info(canonical_word)

                    detections.append({
                        "word": meta["word"],
                        "display_name": meta.get("display_name", meta["word"].capitalize()),
                        "ipa": meta["ipa"],
                        "vn_phonetic": meta.get("vn_phonetic", ""),
                        "meaning": meta["meaning"],
                        "cefr": meta["cefr"],
                        "tier": "macro",
                        "domain": meta.get("domain", "objects"),
                        "level_tier": meta.get("level_tier", "basic"),
                        "confidence": round(conf, 4),
                        "normalized_box": norm_box,
                        "is_in_reticle": is_in_reticle,
                        "reticle_dist": dist_to_reticle,
                        "detector": "yolo_v8"
                    })

            # Sort by reticle proximity or confidence
            if reticle_roi and any(d["is_in_reticle"] for d in detections):
                detections.sort(key=lambda d: (-int(d["is_in_reticle"]), -d["confidence"], d["reticle_dist"]))
            else:
                detections.sort(key=lambda d: -d["confidence"])

            return detections[:max_results]

        except Exception as e:
            print(f"[YoloEngine] Inference error: {e}")
            return []

    def get_anatomy_subpart_queries(self, detected_words: List[str]) -> List[str]:
        """
        Given a list of detected macro words (e.g. ['scissors', 'laptop']),
        looks up their sub-parts in OBJECT_PARTS_TAXONOMY to steer OWL-ViT micro-grounding.
        """
        subpart_queries = []
        for word in detected_words:
            w = word.strip().lower()
            if w in OBJECT_PARTS_TAXONOMY:
                parts = OBJECT_PARTS_TAXONOMY[w].get("parts", {})
                for p in parts:
                    if p not in subpart_queries and p not in detected_words:
                        subpart_queries.append(p)
        return subpart_queries


# Global singleton instance
yolo_engine = YoloDetectorEngine(lazy=True)
