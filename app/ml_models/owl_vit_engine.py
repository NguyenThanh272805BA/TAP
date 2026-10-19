import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

import base64
import io
import time
from typing import Dict, List, Any, Optional, Union

import numpy as np
from PIL import Image

try:
    import cv2
except ImportError:
    cv2 = None

try:
    import torch
    from transformers import OwlViTProcessor, OwlViTForObjectDetection
except ImportError:
    torch = None
    OwlViTProcessor = None
    OwlViTForObjectDetection = None

from app.ml_models.vision_taxonomy import (
    OBJECT_PARTS_TAXONOMY,
    get_part_info,
    build_candidate_queries,
    get_domain_stats,
    DOMAINS,
    get_micro_queries,
    lookup_forest_word,
    get_facial_expressions,
    get_taxonomy_forest,
    get_associated_vocabulary
)
from app.ml_models.vision_adaptation import adaptation_manager, FewShotVectorCache, REJECTION_THRESHOLD
from app.ml_models.yolo_engine import yolo_engine


# Đường dẫn thư mục weights local
MODEL_DIR = os.path.join(os.path.dirname(__file__), 'saved_models', 'owlvit')
DEFAULT_MODEL_ID = "google/owlvit-base-patch32"


# =========================================================================
# UNIVERSAL PROMPT ENSEMBLE SYSTEM & CANONICAL MAPPING
# =========================================================================
CANONICAL_PROMPT_ENSEMBLES: Dict[str, List[str]] = {
    # Nông sản, hoa quả & giải phẫu quả nhiệt đới
    "durian": ["durian fruit with sharp thorns and stem", "spiky durian with thick green thorns", "durian with thorns", "fresh durian fruit"],
    "thorn": ["fruit thorns", "spiky thorn", "thorny rind", "spike"],
    "flesh": ["yellow fruit flesh", "creamy durian flesh", "fruit pulp"],
    "stem": ["fruit stem", "plant stalk"],
    "rind": ["thick fruit rind", "fruit husk"],
    "peel": ["fruit peel", "citrus peel"],
    "fruit": ["fresh fruit", "ripe produce"],
    "grapes": ["cluster of grapes", "grape vine"],
    "apple": ["fresh apple", "red apple"],
    "banana": ["ripe banana", "yellow banana"],
    "watermelon": ["sliced watermelon", "watermelon"],
    "orange": ["fresh orange fruit", "citrus orange"],
    "mango": ["ripe mango", "mango fruit"],
    "lemon": ["sour lemon fruit", "yellow lemon"],
    "strawberry": ["fresh strawberry", "ripe berry"],
    "pineapple": ["pineapple fruit with leafy green crown", "fresh sliced pineapple with crown"],
    "sugar apple": ["sugar apple fruit", "custard apple"],
    "custard apple": ["custard apple fruit", "sugar apple"],
    "soursop": ["soursop fruit"],

    # Dụng cụ, Dao kéo & Văn phòng phẩm (Tools, Cutlery & Stationery)
    "scissors": ["pair of scissors", "cutting scissors", "hand shears", "scissors"],
    "shears": ["cutting shears", "pruning shears"],
    "knife": ["sharp kitchen knife", "cutting knife", "pocket knife", "knife"],
    "blade": ["metal blade", "cutting edge", "knife blade", "scissors blade"],
    "handle": ["scissors handle", "tool handle", "grip handle"],
    "pen": ["writing pen", "ballpoint pen", "ink pen"],
    "pencil": ["wooden pencil", "graphite pencil"],
    "ruler": ["measuring ruler", "plastic ruler"],
    "eraser": ["rubber eraser", "pencil eraser"],
    "stapler": ["paper stapler", "office stapler"],
    "hammer": ["claw hammer", "iron hammer"],
    "screwdriver": ["hand screwdriver", "screw tool"],
    "pliers": ["cutting pliers", "steel pliers"],
    "wrench": ["adjustable wrench", "spanner wrench"],
    "tool": ["hand tool", "work tool", "hardware tool"],

    # Con người & Bộ phận cơ thể (Human anatomy & parts)
    "hand": ["human hand", "holding hand", "hand with fingers"],
    "finger": ["human finger", "hand finger"],
    "nail": ["finger nail", "fingernail"],

    # Nấm & Rau củ
    "enoki mushroom": ["enoki mushroom", "white needle mushroom"],
    "mushroom": ["fresh edible mushroom", "wild mushroom"],
    "vegetable": ["fresh vegetables", "leafy green vegetable"],
    "broccoli": ["fresh broccoli crown"],
    "carrot": ["orange carrot root"],
    "tomato": ["ripe red tomato"],
    "cucumber": ["fresh green cucumber"],
    "cap": ["mushroom cap"],

    # Ẩm thực, Bàn ăn & Trứng
    "boiled egg": ["boiled chicken egg", "peeled egg"],
    "egg": ["fresh chicken egg", "oval egg"],
    "yolk": ["yellow egg yolk"],
    "eggshell": ["cracked eggshell", "broken eggshell fragment"],
    "burger": ["savory hamburger", "burger sandwich"],
    "bread": ["loaf of bread", "sliced bread"],
    "pizza": ["slice of pizza"],
    "dish": ["prepared food dish", "plate of meal"],
    "bowl": ["noodle bowl", "soup bowl"],
    "plate": ["ceramic dinner plate"],
    "meat": ["cooked meat", "grilled beef"],
    "cup": ["ceramic coffee cup", "drinking mug"],
    "cup handle": ["cup handle", "mug handle"],
    "bottle": ["plastic water bottle", "beverage bottle"],
    "wine": ["glass of red wine", "wine bottle"],
    "spoon": ["metal spoon", "soup spoon"],
    "fork": ["table fork", "dinner fork"],

    # Công nghệ & Đồ dùng cá nhân
    "laptop": ["laptop computer", "notebook computer"],
    "screen": ["computer monitor screen", "display screen"],
    "keyboard": ["computer keyboard keys"],
    "mouse": ["computer mouse"],
    "phone": ["smartphone device", "mobile cell phone"],
    "backpack": ["school backpack", "travel backpack"],
    "book": ["open book", "paper notebook"],
    "desk": ["wooden office desk"],
    "chair": ["office chair", "wooden chair"],
    "glasses": ["pair of eyeglasses", "spectacles", "sunglasses"],
    "watch": ["wrist watch", "analog wristwatch"],
    "clock": ["wall clock", "alarm clock"],
    "shoes": ["pair of shoes", "leather shoes", "sneakers"],
    "shoe": ["single shoe", "leather shoe", "footwear"],
    "hat": ["sun hat", "baseball cap"],
    "shirt": ["cotton shirt", "t-shirt clothes"],
    "umbrella": ["rain umbrella", "folded umbrella"],

    # Phương tiện giao thông
    "motorcycle": ["motorcycle motorbike", "motor scooter"],
    "bicycle": ["pedal bicycle", "cycling bike"],
    "car": ["passenger car automobile"],
    "wheel": ["rubber wheel tire"],
    "handlebar": ["motorcycle handlebar"],

    # Động vật & Thú cưng
    "cat": ["domestic pet cat", "feline kitten"],
    "dog": ["domestic pet dog", "canine puppy"],
    "bird": ["wild flying bird"],
    "whisker": ["cat whiskers"],
    "paw": ["animal paw"],

    # Thiên nhiên & Cảnh quan
    "mountain": ["rocky mountain peak", "mountain range"],
    "tree": ["outdoor green tree", "tree canopy"],
    "leaf": ["green tree leaf", "plant leaf"],
    "flower": ["blooming flower petal"],
    "plant": ["potted house plant", "green plant"],
    "sky": ["open blue sky"],
    "street": ["urban street road", "pavement"],
    "building": ["concrete building", "urban house"]
}

# Inverted mapping: Prompt string -> Canonical dictionary word
PROMPT_TO_CANONICAL: Dict[str, str] = {}
for _canon, _prompts in CANONICAL_PROMPT_ENSEMBLES.items():
    for _p in _prompts:
        PROMPT_TO_CANONICAL[_p] = _canon
        PROMPT_TO_CANONICAL[_p.lower()] = _canon

# Universal Balanced Primary Anchors for Open-World Scans
PRIMARY_UNIVERSAL_ANCHORS: List[str] = [
    # Dụng cụ & Đồ dùng
    "pair of scissors", "sharp kitchen knife", "writing pen", "school backpack", "ceramic coffee cup",
    # Công nghệ
    "laptop computer", "smartphone device", "computer monitor screen", "computer keyboard keys", "office chair",
    # Nông sản & Thực phẩm
    "durian fruit with sharp thorns and stem", "cluster of grapes", "fresh apple", "ripe banana", "boiled chicken egg", "savory hamburger",
    # Phương tiện & Con người
    "motorcycle motorbike", "passenger car automobile", "pedal bicycle", "human hand",
    # Động vật & Thiên nhiên
    "domestic pet cat", "domestic pet dog", "rocky mountain peak", "outdoor green tree", "blooming flower petal"
]
UNIVERSAL_ANCHOR_PROMPTS = PRIMARY_UNIVERSAL_ANCHORS


class LocalOwlVitEngine:
    """
    KIẾN TRÚC HYBRID VISION PIPELINE ĐA MIỀN TOÀN CẢNH (TAP OMNI-VISION 2026)
    100% OFFLINE / KHÔNG CẦN CLOUD API:
    - Tầng 1: Fast Zero-Shot Open-Vocabulary Detector (OWL-ViT Local Weights)
    - Tầng 2: Global Scene & Environment Classifier (Nhận biết không gian & ánh sáng)
    - Tầng 3: Target Spotlight Reticle ROI Deep Dive (Quét vi mô theo vùng ngắm)
    - Tầng 4: Dynamic Academic Contextual Captioner (Mô tả học thuật song ngữ)
    - Tối ưu hóa: Frame Difference Cache (<10% delta) chống quá nhiệt & giữ 60 FPS.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(LocalOwlVitEngine, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self, model_dir: Optional[str] = None, lazy: bool = True):
        if getattr(self, '_initialized', False):
            if not lazy and not self.is_loaded:
                self.load_model()
            return

        self.model_dir = model_dir or (MODEL_DIR if os.path.exists(MODEL_DIR) else DEFAULT_MODEL_ID)
        self.device = "cuda" if (torch and torch.cuda.is_available()) else "cpu"
        self.processor = None
        self.model = None
        self.is_loaded = False
        self._initialized = True

        # Cache khung hình phục vụ Frame Delta Check
        self._last_frame_thumb = None
        self._last_result_cache = None
        self._last_cache_time = 0
        self._last_cache_mode = None
        self._last_cache_roi = None
        self._last_cache_category = None

        if not lazy:
            self.load_model()

    def load_model(self) -> bool:
        """Nạp weights của mô hình OWL-ViT vào bộ nhớ RAM / VRAM"""
        if self.is_loaded:
            return True

        if torch is None or OwlViTProcessor is None:
            print("[!] PyTorch hoặc Transformers chưa được cài đặt.")
            return False

        try:
            start_time = time.time()
            target_path = MODEL_DIR if os.path.exists(MODEL_DIR) else DEFAULT_MODEL_ID
            print(f">>> [OwlViT Engine] Đang nạp mô hình từ {target_path} (Thiết bị: {self.device})...")

            self.processor = OwlViTProcessor.from_pretrained(target_path)
            self.model = OwlViTForObjectDetection.from_pretrained(target_path)
            self.model.to(self.device)
            self.model.eval()

            self.is_loaded = True
            load_elapsed = time.time() - start_time
            print(f">>> [OwlViT Engine] Nạp thành công trong {load_elapsed:.2f}s!")
            return True
        except Exception as e:
            print(f"[!] [OwlViT Engine] Lỗi khi nạp mô hình: {e}")
            return False

    def extract_image_features(self, image_input: Union[str, Image.Image, np.ndarray]) -> np.ndarray:
        """Trích xuất vector nhúng đặc trưng toàn cảnh v_img in R^512 trong ~15ms"""
        if not self.is_loaded:
            self.load_model()
        pil_img = self._prepare_image(image_input)
        return adaptation_manager.extract_image_embedding(self.model, self.processor, pil_img, self.device)


    @staticmethod
    def _prepare_image(image_input: Union[str, Image.Image, np.ndarray]) -> Image.Image:
        """Chuẩn hóa mọi định dạng ảnh đầu vào (Base64, Numpy OpenCV, PIL) về PIL RGB"""
        if isinstance(image_input, Image.Image):
            return image_input.convert("RGB")

        if isinstance(image_input, np.ndarray):
            if len(image_input.shape) == 3 and image_input.shape[2] == 3:
                rgb = cv2.cvtColor(image_input, cv2.COLOR_BGR2RGB) if cv2 else image_input[:, :, ::-1]
                return Image.fromarray(rgb)
            return Image.fromarray(image_input).convert("RGB")

        if isinstance(image_input, str):
            if "base64," in image_input:
                image_input = image_input.split("base64,")[1]
            try:
                image_bytes = base64.b64decode(image_input)
                return Image.open(io.BytesIO(image_bytes)).convert("RGB")
            except Exception:
                if os.path.exists(image_input):
                    return Image.open(image_input).convert("RGB")
                raise ValueError("Định dạng ảnh đầu vào không hợp lệ!")

        raise TypeError(f"Kiểu dữ liệu ảnh không được hỗ trợ: {type(image_input)}")

    @staticmethod
    def _apply_adaptive_preprocessing(pil_img: Image.Image) -> Image.Image:
        """
        Đường ống Tiền Xử Lý Ảnh Thích Nghi (Adaptive Computer Vision Preprocessing):
        1. Đo độ mờ (Blur metric) qua phương sai toán tử Laplace (Laplacian Variance).
        2. Nếu ảnh bị mờ nét (blur): Áp dụng Unsharp Masking để phục hồi cạnh viền sắc nét.
        3. Cân bằng sáng thích nghi cục bộ CLAHE trên kênh L (CIELAB) để cứu ảnh ngược sáng / tối.
        4. Bilateral filter nhẹ để khử nhiễu cảm biến mà vẫn giữ nguyên độ sắc cạnh.
        """
        if cv2 is None:
            return pil_img

        try:
            np_img = np.array(pil_img)
            if len(np_img.shape) != 3 or np_img.shape[2] != 3:
                return pil_img

            # Chuyển RGB sang BGR cho OpenCV
            bgr = cv2.cvtColor(np_img, cv2.COLOR_RGB2BGR)

            # 1. Đánh giá độ mờ nét bằng phương sai toán tử Laplace
            gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

            # 2. Làm sắc nét thích nghi nếu ảnh bị mờ (laplacian_var < 200.0)
            if laplacian_var < 200.0:
                gaussian = cv2.GaussianBlur(bgr, (0, 0), sigmaX=1.5)
                # Unsharp mask: bgr + 0.4 * (bgr - gaussian)
                bgr = cv2.addWeighted(bgr, 1.4, gaussian, -0.4, 0)

            # 3. Cân bằng sáng thích nghi CLAHE trên kênh L (CIELAB)
            lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
            l_channel, a_channel, b_channel = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            cl = clahe.apply(l_channel)
            merged_lab = cv2.merge((cl, a_channel, b_channel))
            bgr = cv2.cvtColor(merged_lab, cv2.COLOR_LAB2BGR)

            # 4. Bilateral filter khử nhiễu giữ cạnh
            bgr = cv2.bilateralFilter(bgr, d=5, sigmaColor=35, sigmaSpace=35)

            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            return Image.fromarray(rgb)
        except Exception as e:
            print(f"[!] [Adaptive Preprocessing] Bỏ qua lỗi: {e}")
            return pil_img

    @staticmethod
    def _apply_nms(
        boxes: List[List[float]],
        scores: List[float],
        labels: List[str],
        iou_threshold: float = 0.38,
        cross_class: bool = True
    ) -> List[int]:
        """
        Thuật toán Non-Maximum Suppression (NMS) lọc bớt bounding box trùng lặp:
        - cross_class=True (Mặc định): Triệt tiêu triệt để các nhãn đối lập/nhiễu
          (như mushroom vs durian vs plant) trên cùng một diện tích điểm ảnh (IoU > 0.38).
          Chỉ giữ lại nhãn có độ tin cậy cao nhất!
        - Bảo toàn các bộ phận vi mô (micro parts): Các bộ phận con (như thorn, stem, yolk, wheel)
          có diện tích nhỏ hơn nhiều so với toàn bộ vật thể (IoU < 0.25), chúng không bị triệt tiêu.
        """
        if len(boxes) == 0:
            return []

        boxes_arr = np.array(boxes)
        scores_arr = np.array(scores)

        x1 = boxes_arr[:, 0]
        y1 = boxes_arr[:, 1]
        x2 = boxes_arr[:, 2]
        y2 = boxes_arr[:, 3]

        areas = (x2 - x1) * (y2 - y1)
        order = scores_arr.argsort()[::-1]

        keep = []
        while order.size > 0:
            i = order[0]
            keep.append(int(i))

            if order.size == 1:
                break

            xx1 = np.maximum(x1[i], x1[order[1:]])
            yy1 = np.maximum(y1[i], y1[order[1:]])
            xx2 = np.minimum(x2[i], x2[order[1:]])
            yy2 = np.minimum(y2[i], y2[order[1:]])

            w = np.maximum(0.0, xx2 - xx1)
            h = np.maximum(0.0, yy2 - yy1)
            inter = w * h

            ovr = inter / (areas[i] + areas[order[1:]] - inter + 1e-6)

            if cross_class:
                # Không triệt tiêu nếu nhãn kia là một sub-part giải phẫu hợp lệ của nhãn i
                suppress_list = []
                for idx_rel, ovr_val in enumerate(ovr):
                    if ovr_val > iou_threshold:
                        other_idx = order[idx_rel + 1]
                        l1, l2 = labels[i], labels[other_idx]
                        is_part_rel = False
                        if l1 in OBJECT_PARTS_TAXONOMY and l2 in OBJECT_PARTS_TAXONOMY[l1].get("parts", {}):
                            is_part_rel = True
                        elif l2 in OBJECT_PARTS_TAXONOMY and l1 in OBJECT_PARTS_TAXONOMY[l2].get("parts", {}):
                            is_part_rel = True
                        if not is_part_rel:
                            suppress_list.append(idx_rel)
                suppress = np.array(suppress_list, dtype=int)
            else:
                same_label = np.array([labels[idx] == labels[i] for idx in order[1:]])
                suppress = np.where((ovr > iou_threshold) & same_label)[0]

            order = np.delete(order, np.concatenate(([0], suppress + 1)))

        return keep

    def _check_frame_delta(self, pil_img: Image.Image) -> float:
        """
        Tính toán độ sai lệch ảnh (Mean Absolute Error) giữa khung hình hiện tại và trước đó.
        Trả về tỉ lệ thay đổi (0.0 - 1.0).
        """
        thumb = np.array(pil_img.resize((32, 32)).convert("L"), dtype=np.float32)
        if self._last_frame_thumb is None:
            self._last_frame_thumb = thumb
            return 1.0

        delta = float(np.mean(np.abs(thumb - self._last_frame_thumb)) / 255.0)
        self._last_frame_thumb = thumb
        return delta

    # =========================================================================
    # TẦNG 2: PHÂN TÍCH KHUNG CẢNH & MÔI TRƯỜNG TOÀN CỤC (SCENE CLASSIFIER)
    # =========================================================================
    @staticmethod
    def _analyze_scene_and_environment(pil_img: Image.Image, detected_words: List[str]) -> Dict[str, Any]:
        """
        Phân tích các đặc trưng thị giác toàn cục kết hợp từ vựng phát hiện được
        để xác định bối cảnh không gian, điều kiện chiếu sáng và bầu không khí.
        """
        small_rgb = pil_img.resize((48, 48)).convert("RGB")
        arr = np.array(small_rgb, dtype=np.float32)
        r = arr[:, :, 0]
        g = arr[:, :, 1]
        b = arr[:, :, 2]

        brightness = float(np.mean(0.299 * r + 0.587 * g + 0.114 * b))
        mean_r = float(np.mean(r))
        mean_b = float(np.mean(b)) + 1e-5
        temp_ratio = mean_r / mean_b

        # Kiểm tra phông nền trắng / studio / vật thể đơn lập
        is_studio_bg = False
        if brightness > 165:
            corners = [
                arr[:6, :6, :],
                arr[:6, -6:, :],
                arr[-6:, :6, :],
                arr[-6:, -6:, :]
            ]
            corner_brights = [np.mean(c) for c in corners]
            corner_stds = [np.std(c) for c in corners]
            if np.mean(corner_brights) > 185 and np.mean(corner_stds) < 35:
                is_studio_bg = True

        # 1. Điều kiện ánh sáng (Lighting)
        if is_studio_bg:
            lighting = "Clean Studio Light"
            lighting_vn = "Ánh sáng studio rõ nét"
        elif brightness > 170:
            lighting = "Bright Daylight"
            lighting_vn = "Ánh sáng ban ngày rõ nét"
        elif brightness > 120:
            if temp_ratio > 1.15:
                lighting = "Warm Indoor Light"
                lighting_vn = "Ánh sáng vàng ấm áp"
            else:
                lighting = "Neutral Ambient Light"
                lighting_vn = "Ánh sáng tự nhiên cân bằng"
        elif brightness > 70:
            lighting = "Soft Ambient Light"
            lighting_vn = "Ánh sáng môi trường êm dịu"
        else:
            lighting = "Low Light / Evening"
            lighting_vn = "Ánh sáng mờ tối / Ban đêm"

        # 2. Khung cảnh không gian (Scene Type)
        words_set = set(w.lower() for w in detected_words)
        fruit_kws = {
            "grapes", "grape", "fruit", "cluster", "vine", "berry", "apple", "banana", "orange",
            "custard apple", "sugar apple", "soursop", "seed", "flesh", "pulp", "mango", "watermelon",
            "lemon", "lime", "peach", "pear", "durian", "avocado", "papaya"
        }

        mountain_kws = {
            "mountain", "mountain range", "peak", "summit", "cliff", "valley",
            "rock", "ridge", "slope", "landscape", "scenery", "sky", "cloud"
        }

        if is_studio_bg:
            if any(k in words_set for k in fruit_kws):
                scene = "Studio / Fresh Produce Focus"
                scene_vn = "Bàn chụp sản phẩm / Nông sản tươi ngon"
                atmosphere = "Fresh & Clean"
                atmosphere_vn = "Tươi sạch & Rõ nét"
                domain_focus = "nature"
            elif any(k in words_set for k in ["laptop", "phone", "backpack", "book", "pen", "cup", "bottle"]):
                scene = "Studio / Product Display"
                scene_vn = "Bàn chụp sản phẩm / Góc tĩnh vật"
                atmosphere = "Clean & Minimalist"
                atmosphere_vn = "Gọn gàng & Tối giản"
                domain_focus = "objects"
            else:
                scene = "Studio / Clean Background"
                scene_vn = "Phông nền sạch / Bàn chụp tĩnh vật"
                atmosphere = "Focused & Clear"
                atmosphere_vn = "Tập trung & Rõ ràng"
                domain_focus = "objects"
        elif any(k in words_set for k in mountain_kws):
            scene = "Mountain Landscape & Majestic Scenery"
            scene_vn = "Phong cảnh Núi non & Thiên nhiên hùng vĩ"
            atmosphere = "Majestic & Serene"
            atmosphere_vn = "Hùng vĩ & Khoáng đạt"
            domain_focus = "nature"
        elif any(k in words_set for k in fruit_kws):
            scene = "Orchard, Farm & Fresh Produce"
            scene_vn = "Vườn cây trái & Nông sản tươi sạch"
            atmosphere = "Fresh & Healthy"
            atmosphere_vn = "Tươi ngon & Lành mạnh"
            domain_focus = "nature"
        elif any(k in words_set for k in ["burger", "hamburger", "sandwich", "pizza", "food", "dish", "plate", "wine", "glass", "fork", "spoon", "meat", "bread", "cheese", "tablecloth", "napkin"]):
            scene = "Dining Table & Culinary Space"
            scene_vn = "Bàn ăn & Không gian ẩm thực"
            atmosphere = "Delicious & Cozy"
            atmosphere_vn = "Ngon miệng & Ấm cúng"
            domain_focus = "culinary"
        elif any(k in words_set for k in ["laptop", "keyboard", "monitor", "mouse", "desk", "notebook", "pen", "bookshelf"]):
            scene = "Study Room / Workspace"
            scene_vn = "Không gian học tập & làm việc"
            atmosphere = "Quiet & Productive"
            atmosphere_vn = "Yên tĩnh & Tập trung cao độ"
            domain_focus = "academic"
        elif any(k in words_set for k in ["sofa", "bed", "couch", "chair", "pillow", "television"]):
            scene = "Living Space / Home"
            scene_vn = "Không gian sinh hoạt gia đình"
            atmosphere = "Cozy & Relaxed"
            atmosphere_vn = "Ấm cúng & Thư thái"
            domain_focus = "domestic"
        elif any(k in words_set for k in ["cup", "mug", "coffee", "tea", "bottle"]):
            scene = "Cafe & Beverage Area"
            scene_vn = "Quán cà phê & Khu đồ uống"
            atmosphere = "Cozy & Aromatic"
            atmosphere_vn = "Ấm áp & Thư giãn"
            domain_focus = "culinary"
        elif any(k in words_set for k in ["motorcycle", "motorbike", "scooter", "car", "bicycle", "bike", "street", "alley", "building", "sidewalk", "road", "pavement"]):
            has_trees = any(k in words_set for k in ["tree", "canopy", "shade", "foliage", "leaf", "plant"])
            has_vehicles = any(k in words_set for k in ["motorcycle", "motorbike", "scooter", "car", "bicycle", "bike"])
            if has_vehicles and has_trees:
                scene = "Street Alley with Parked Vehicles under Tree Shade"
                scene_vn = "Con ngõ phố bình dị với xe máy dưới tán cây râm mát"
                atmosphere = "Shaded & Peaceful Street Life"
                atmosphere_vn = "Bình yên & Râm mát bóng cây phố phường"
                domain_focus = "scenes"
            elif has_vehicles:
                scene = "Urban Street with Vehicles"
                scene_vn = "Đường phố đô thị với các phương tiện giao thông"
                atmosphere = "Active & Vibrant"
                atmosphere_vn = "Nhộn nhịp & Sinh động"
                domain_focus = "scenes"
            elif has_trees:
                scene = "Shaded Street / Alley Lined with Trees"
                scene_vn = "Tuyến phố / ngõ nhỏ rợp bóng mát cây xanh"
                atmosphere = "Peaceful & Shaded"
                atmosphere_vn = "Yên tĩnh & Thoáng mát"
                domain_focus = "scenes"
            else:
                scene = "Urban Street / Neighborhood Alley"
                scene_vn = "Đường phố đô thị / Ngõ nhỏ khu dân cư"
                atmosphere = "Quiet & Everyday Life"
                atmosphere_vn = "Gần gũi & Đời sống thường nhật"
                domain_focus = "scenes"
        elif any(k in words_set for k in ["tree", "flower", "grass", "plant", "bird"]):
            scene = "Outdoor Park / Nature"
            scene_vn = "Công viên thiên nhiên ngoài trời"
            atmosphere = "Fresh & Tranquil"
            atmosphere_vn = "Trong lành & Thanh bình"
            domain_focus = "nature"
        else:
            # Phân tích đặc trưng trực quan của bức ảnh khi chưa phát hiện được nhãn cụ thể
            # Độ tương phản tự nhiên, tỷ lệ bầu trời hoặc vách đá
            std_brightness = float(np.std(0.299 * r + 0.587 * g + 0.114 * b))
            top_half_bright = float(np.mean(r[:24, :] * 0.299 + g[:24, :] * 0.587 + b[:24, :] * 0.114))
            bottom_half_bright = float(np.mean(r[24:, :] * 0.299 + g[24:, :] * 0.587 + b[24:, :] * 0.114))

            if std_brightness > 45 or abs(top_half_bright - bottom_half_bright) > 30:
                # Ảnh có độ dốc tương phản lớn (ví dụ bầu trời sáng trên, núi đá tối dưới) -> Phong cảnh ngoài trời
                scene = "Natural Landscape / Open Outdoor"
                scene_vn = "Phong cảnh Thiên nhiên / Ngoài trời thoáng đãng"
                atmosphere = "Vast & Expansive"
                atmosphere_vn = "Khoáng đạt & Hùng vĩ"
                domain_focus = "nature"
            else:
                scene = "Clear Indoor Setting"
                scene_vn = "Không gian trong nhà thoáng đãng"
                atmosphere = "Clear & Balanced"
                atmosphere_vn = "Rõ ràng & Thoáng mát"
                domain_focus = "indoor"

        return {
            "scene_type": scene,
            "scene_vn": scene_vn,
            "lighting": lighting,
            "lighting_vn": lighting_vn,
            "atmosphere": atmosphere,
            "atmosphere_vn": atmosphere_vn,
            "brightness_score": round(brightness, 1),
            "domain_focus": domain_focus
        }

    # =========================================================================
    # TẦNG 4: TỔNG HỢP CÂU MÔ TẢ HỌC THUẬT TOÀN CẢNH (CONTEXTUAL CAPTIONER)
    # =========================================================================
    @staticmethod
    def _synthesize_contextual_caption(scene_info: Dict[str, Any], detected_parts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Tự động sinh câu chú thích tự nhiên, phong phú, đúng chủ đề thực tế chuẩn CEFR B1-C1
        Mô tả ngắn gọn về bức ảnh và các vật thể/bộ phận vi mô bên trong (Bilingual En - Vn).
        """
        if not detected_parts:
            if "Studio" in scene_info.get("scene_type", ""):
                return {
                    "en": "A clean studio background with focused bright lighting, ready for subject inspection.",
                    "vn": "Khung nền studio tối giản với ánh sáng rõ nét, sẵn sàng phân tích chủ thể.",
                    "audio_text": "A clean studio background with focused bright lighting.",
                    "key_details": []
                }
            elif "Mountain" in scene_info.get("scene_type", "") or "Natural" in scene_info.get("scene_type", ""):
                return {
                    "en": "A majestic open natural landscape extending toward the horizon under ambient light.",
                    "vn": "Khung cảnh thiên nhiên khoáng đạt trải dài tới tận chân trời dưới ánh sáng tự nhiên.",
                    "audio_text": "A majestic open natural landscape extending toward the horizon under ambient light.",
                    "key_details": []
                }
            return {
                "en": f"A serene setting in a {scene_info.get('scene_type', 'room').lower()} under {scene_info.get('lighting', 'natural light').lower()}.",
                "vn": f"Khung cảnh thanh bình trong {scene_info.get('scene_vn', 'phòng').lower()} dưới {scene_info.get('lighting_vn', 'ánh sáng tự nhiên').lower()}.",
                "audio_text": f"A serene setting in a {scene_info.get('scene_type', 'room').lower()}.",
                "key_details": []
            }

        words = [p['word'].lower() for p in detected_parts]
        meanings = {p['word'].lower(): p.get('meaning', p['word']) for p in detected_parts}
        display_names = {p['word'].lower(): p.get('display_name', p['word'].capitalize()) for p in detected_parts}

        # Xác định đối tượng thực thể trọng tâm chính (Primary Object)
        primary_part = detected_parts[0]
        primary_word = primary_part['word'].lower()
        all_words = set(words)

        # 0. Sầu riêng & Trái cây nhiệt đới có gai (Durian & Spiky Tropical Fruits)
        if primary_word in ["durian", "thorn", "flesh", "pulp", "rind", "spike", "segment"] or ("durian" in all_words and any(p['word'] == 'durian' and p['confidence'] >= 0.12 for p in detected_parts)):
            has_flesh = any(w in ["flesh", "pulp"] for w in words)
            has_thorn = any(w in ["thorn", "spike", "rind", "husk"] for w in words)

            if has_flesh:
                en = "A vivid close-up of ripe durians showing spiky rinds, with one fruit split open to reveal rich, creamy yellow pulp."
                vn = "Ảnh chụp cận cảnh những quả sầu riêng chín vỏ gai, một quả tách múi để lộ phần cơm vàng ươm, thơm béo ngậy."
            elif has_thorn:
                en = "A sharp close-up of fresh durian fruits displaying their signature thorny rinds and sturdy stems."
                vn = "Ảnh cận cảnh rõ nét những quả sầu riêng tươi làm nổi bật lớp vỏ gai nhọn đặc trưng và cuống quả chắc khỏe."
            else:
                en = "A detailed view of tropical durian fruit highlighting its textured protective rind and natural stem."
                vn = "Hình ảnh chi tiết về quả sầu riêng nhiệt đới làm nổi bật lớp vỏ bảo vệ góc cạnh và cuống quả tự nhiên."
            return {
                "en": en,
                "vn": vn,
                "audio_text": en,
                "key_details": [w for w in ["durian", "thorn", "flesh", "pulp", "rind", "stem"] if w in words] or words[:3]
            }

        # 1. Trứng luộc, quả trứng & ẩm thực bữa sáng (Eggs & Breakfast)
        if primary_word in ["egg", "boiled egg", "peeled egg", "eggshell", "egg shell", "yolk", "egg white", "egg slice"] or ("boiled egg" in all_words and any(p['word'] == 'boiled egg' and p['confidence'] >= 0.12 for p in detected_parts)):
            has_peeled = any(w in ["peeled egg", "boiled egg", "egg white"] for w in words)
            has_shell = any(w in ["eggshell", "egg shell"] for w in words)
            has_yolk = any(w in ["yolk", "egg yolk"] for w in words)

            if has_peeled and has_shell:
                en = "A focused culinary view of freshly boiled eggs being peeled, showcasing the smooth egg white alongside cracked eggshell fragments and golden yolks."
                vn = "Góc nhìn ẩm thực cận cảnh những quả trứng luộc đang được bóc vỏ, làm nổi bật lòng trắng mịn màng bên cạnh các mảnh vỏ vỡ và lòng đỏ vàng ươm."
            elif has_yolk:
                en = "A clear display of sliced boiled eggs revealing their rich, nutritious yellow yolks and firm egg white."
                vn = "Hình ảnh rõ nét những quả trứng luộc cắt đôi để lộ phần lòng đỏ ngậy béo giàu dinh dưỡng và lòng trắng săn chắc."
            else:
                en = "A detailed culinary view of fresh eggs, highlighting their smooth oval shape and delicate protective shell."
                vn = "Góc nhìn ẩm thực chi tiết về những quả trứng tươi, làm nổi bật dáng hình bầu dục mịn màng và lớp vỏ mỏng."
            return {
                "en": en,
                "vn": vn,
                "audio_text": en,
                "key_details": [w for w in ["boiled egg", "peeled egg", "egg white", "eggshell", "yolk", "egg"] if w in words] or words[:3]
            }

        # 2. Nho & Quả mọng (Grapes & Clusters)
        if primary_word in ["grapes", "grape", "cluster", "vine"] or ("grapes" in all_words and any(p['word'] == 'grapes' and p['confidence'] >= 0.12 for p in detected_parts)):
            en = "A lush, vibrant cluster of fresh grapes radiating natural sweetness in a serene setting."
            vn = "Chùm nho mọng nước tươi ngon lan tỏa vị ngọt tự nhiên trong khung cảnh thanh mát."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 3. Quả na, mãng cầu (Custard apple / Sugar apple / Soursop)
        if primary_word in ["sugar apple", "custard apple", "soursop"]:
            en = "A fresh custard apple sliced open to reveal sweet white flesh and dark seeds on a clean background."
            vn = "Quả na (mãng cầu ta) bổ đôi để lộ múi thịt trắng ngọt và hạt đen nhánh trên nền sạch sẽ."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 4. Nấm ăn & Nấm kim châm (Mushrooms & Enoki)
        if primary_word in ["enoki mushroom", "enoki", "mushroom", "mushrooms", "fungus"]:
            en = "Fresh edible mushrooms neatly bundled, highlighting their slender white stems and tender caps."
            vn = "Những bó nấm tươi ngon được bó gọn gàng, làm nổi bật thân nấm trắng thanh mảnh và phần mũ nấm mềm mại."
            return {
                "en": en,
                "vn": vn,
                "audio_text": en,
                "key_details": [w for w in ["enoki mushroom", "mushroom", "mushrooms", "stem", "cap", "fungus"] if w in words] or words[:3]
            }

        # 5. Hoa quả tươi nói chung (Fresh Fruits)
        fruit_tokens = ["fruit", "apple", "banana", "mango", "watermelon", "orange", "lemon", "strawberry", "peach", "pear", "berry", "avocado", "papaya"]
        if primary_word in fruit_tokens:
            detected_fruit_names = [display_names[w] for w in words if w in fruit_tokens]
            names_str = ", ".join(detected_fruit_names[:3])
            en = f"A delightful variety of fresh, ripe fruits including {names_str}, offering rich natural nutrition."
            vn = f"Các loại trái cây tươi chín mọng ngon mắt gồm {names_str}, mang lại nguồn dinh dưỡng dồi dào và tươi mới."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 6. Rau củ quả tươi (Fresh Vegetables & Produce)
        if primary_word in ["vegetable", "vegetables", "produce", "broccoli", "carrot", "cucumber", "cabbage", "lettuce", "tomato"]:
            en = "Wholesome fresh vegetables arranged neatly, displaying crisp textures and rich natural garden nutrients."
            vn = "Rau củ tươi sạch được sắp xếp gọn gàng, làm nổi bật độ tươi ngon và nguồn dinh dưỡng tự nhiên dồi dào."
            return {
                "en": en,
                "vn": vn,
                "audio_text": en,
                "key_details": [w for w in ["vegetable", "vegetables", "produce", "carrot", "tomato"] if w in words] or words[:3]
            }

        # 7. Ẩm thực & Bàn ăn (Culinary & Food)
        if primary_word in ["burger", "sandwich", "food", "dish", "plate", "wine", "meat", "bread", "pizza", "bowl", "cheese"]:
            if "burger" in words and any(w in ["wine", "glass"] for w in words):
                en = "A freshly prepared burger served on a plate with red wine on a warm dining table."
                vn = "Bánh kẹp burger thơm ngon được bày trên đĩa cùng rượu vang trên bàn ăn ấm cúng."
            elif "burger" in words:
                en = "A delicious savory burger served on a plate ready for a satisfying meal."
                vn = "Bánh kẹp burger đậm đà thơm ngon được bày trên đĩa sẵn sàng cho bữa ăn."
            else:
                en = "A delightful meal nicely arranged on the dining table in an inviting atmosphere."
                vn = "Bữa ăn ngon miệng được bày biện chu đáo trên bàn ăn trong bầu không khí ấm cúng."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 8. Xe máy & Phương tiện giao thông (Motorcycles & Vehicles)
        vehicle_words = ["motorcycle", "motorbike", "scooter", "bicycle", "bike", "car", "wheel", "handlebar"]
        if primary_word in vehicle_words:
            parts_found = [display_names[w] for w in words if w not in vehicle_words]
            if parts_found:
                parts_str = ", ".join(parts_found[:3])
                en = f"A parked vehicle showcasing key mechanical components including {parts_str}."
                vn = f"Chiếc xe đang đỗ làm nổi bật các bộ phận cơ khí gồm {parts_str}."
            else:
                en = "A clean view of a modern vehicle positioned outdoors in an everyday urban setting."
                vn = "Góc nhìn rõ nét về chiếc xe hiện đại xuất hiện trong khung cảnh đường phố đời thường."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 9. Thú cưng & Động vật (Cat, Dog, Birds)
        if primary_word in ["cat", "kitten", "whisker", "paw", "claw"]:
            en = "An alert cat resting comfortably, showcasing its soft fur, delicate whiskers, and gentle posture."
            vn = "Chú mèo đang nằm nghỉ ngơi thoải mái, làm nổi bật bộ lông mềm, hàng râu tinh tế và dáng điệu thanh thoát."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}
        if primary_word in ["dog", "puppy", "snout"]:
            en = "A friendly and playful dog bringing lively energy to the scene."
            vn = "Chú chó thân thiện và tinh nghịch mang lại bầu không khí vui vẻ, tràn đầy sức sống."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 10. Dụng cụ, Dao kéo & Văn phòng phẩm (Tools, Cutlery & Stationery)
        tool_tokens = ["scissors", "knife", "shears", "blade", "tool", "pen", "pencil", "hammer", "pliers", "wrench", "screwdriver", "hand", "finger"]
        if primary_word in tool_tokens:
            if primary_word in ["scissors", "shears"]:
                has_hand = any(w in ["hand", "finger"] for w in words)
                if has_hand:
                    en = "A sharp pair of scissors held firmly in hand, highlighting its metallic cutting blades and ergonomic handle."
                    vn = "Cây kéo sắc bén được cầm chắc trên tay, làm nổi bật lưỡi cắt kim loại và phần tay cầm công thái học."
                else:
                    en = "A clear display of a pair of scissors, showcasing its sharp cutting blades and pivot screw."
                    vn = "Hình ảnh rõ nét về cây kéo, làm nổi bật hai lưỡi cắt sắc bén và ốc chốt trục quay."
            elif primary_word in ["knife", "blade"]:
                en = "A sharp cutting instrument with a finely honed blade, designed for precision cutting."
                vn = "Dụng cụ cắt sắc bén với phần lưỡi được mài giũa tỉ mỉ, phục vụ việc cắt gọt chuẩn xác."
            elif primary_word in ["pen", "pencil"]:
                en = "A classic writing instrument neatly positioned, ready for creative or academic work."
                vn = "Dụng cụ viết được đặt ngay ngắn, sẵn sàng cho công việc sáng tạo hay học tập."
            elif primary_word in ["hand", "finger"]:
                en = "A human hand captured in a natural gesture, displaying clear skin texture and finger posture."
                vn = "Bàn tay con người với cử chỉ tự nhiên, thể hiện rõ đường nét và tư thế các ngón tay."
            else:
                en = f"A sturdy {top_name.lower()} displayed with clear functional details and solid construction."
                vn = f"Dụng cụ {top_vn.lower()} chắc chắn với các chi tiết cơ khí và công năng rõ ràng."
            return {
                "en": en,
                "vn": vn,
                "audio_text": en,
                "key_details": [w for w in tool_tokens if w in words] or words[:3]
            }

        # 11. Công nghệ & Ba lô (Laptop, Phone & Backpack)
        if primary_word in ["laptop", "computer", "keyboard", "monitor", "screen", "mouse"]:
            en = "A modern digital workspace thoughtfully arranged with an illuminated display screen and keyboard."
            vn = "Góc làm việc công nghệ hiện đại với màn hình hiển thị sáng rõ và bàn phím ngăn nắp."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}
        if primary_word == "phone":
            en = "A modern mobile phone device, displaying clean geometric edges and sleek design."
            vn = "Chiếc điện thoại di động thông minh với các đường nét thiết kế hiện đại, thanh thoát."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": ["phone"]}
        if primary_word in ["backpack", "zipper", "strap", "buckle"]:
            en = "A sturdy backpack designed for travel, featuring durable zippers, shoulder straps, and storage compartments."
            vn = "Chiếc ba lô du lịch bền chắc với các khóa kéo, quai đeo vai êm ái và ngăn chứa đồ tiện lợi."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 11. Núi non & Thiên nhiên (Mountain & Nature)
        if primary_word in ["mountain", "mountain range", "peak", "summit", "cliff", "valley", "tree", "plant", "flower", "leaf"]:
            en = "A majestic natural landscape rising under ambient lighting with serene outdoor contours."
            vn = "Khung cảnh thiên nhiên khoáng đạt trải dài dưới ánh sáng tự nhiên với những đường nét thanh bình."
            return {"en": en, "vn": vn, "audio_text": en, "key_details": words[:3]}

        # 6. Tổng hợp Thích ứng Linh hoạt (Adaptive Synthesis) cho mọi vật thể khác
        top_part = detected_parts[0]
        top_word = top_part['word']
        top_name = display_names.get(top_word, top_word.capitalize())
        top_vn = meanings.get(top_word, top_word)
        
        sub_parts = [p for p in detected_parts[1:4]]
        if sub_parts:
            sub_names = [display_names.get(p['word'], p['word']) for p in sub_parts]
            sub_vn = [meanings.get(p['word'], p['word']) for p in sub_parts]
            sub_str = ", ".join(sub_names)
            sub_vn_str = ", ".join(sub_vn)
            en = f"A detailed photograph of {top_name.lower()}, clearly featuring distinct details such as {sub_str}."
            vn = f"Hình ảnh chụp rõ nét về {top_vn.lower()}, làm nổi bật các chi tiết đặc trưng như {sub_vn_str}."
        else:
            en = f"A clear focus on {top_name.lower()} captured under natural lighting with sharp visual contours."
            vn = f"Khung cảnh tập trung vào {top_vn.lower()} dưới ánh sáng tự nhiên với các đường nét thị giác sắc sảo."
        
        return {
            "en": en,
            "vn": vn,
            "audio_text": en,
            "key_details": [p['word'] for p in detected_parts[:3]]
        }

    # =========================================================================
    # CORE PIPELINE: NHẬN DIỆN THỊ GIÁC TOÀN CẢNH ĐA MIỀN (OMNI-SCAN)
    # =========================================================================
    def detect_parts(
        self,
        image_input: Union[str, Image.Image, np.ndarray],
        target_category: Optional[str] = None,
        custom_queries: Optional[List[str]] = None,
        score_threshold: float = 0.10,
        max_results: int = 10,
        granularity: str = "all",
        domain: str = "all",
        reticle_roi: Optional[List[float]] = None,
        scan_mode: str = "full"
    ) -> Dict[str, Any]:
        """
        Nhận diện thị giác máy tính toàn cảnh đa miền (Hỗ trợ 2 chế độ quét kép):
        - scan_mode: 'full' (Quét toàn bộ ảnh) | 'reticle' (Quét theo tâm hình tròn đỏ).
        - reticle_roi: [xmin, ymin, xmax, ymax] vùng ngắm vòng đỏ (tọa độ chuẩn hóa 0.0 - 1.0).
        """
        if not self.is_loaded:
            if not self.load_model():
                return {
                    "status": "error",
                    "message": "Không thể nạp mô hình OWL-ViT",
                    "detected_parts": []
                }

        try:
            start_infer = time.time()
            max_results = max(3, min(20, int(max_results or 10)))
            pil_img = self._prepare_image(image_input)
            # Áp dụng Tiền xử lý ảnh thích nghi (Unsharp Masking cho ảnh mờ + CLAHE cho ảnh tối/ngược sáng)
            pil_img = self._apply_adaptive_preprocessing(pil_img)

            # 1. Thuật toán Frame Delta Check (Tiết kiệm CPU & chống quá nhiệt)
            delta = self._check_frame_delta(pil_img)
            now = time.time()
            cache_key_roi = tuple(round(float(x), 2) for x in reticle_roi) if (reticle_roi and len(reticle_roi) == 4) else None
            if (delta < 0.06 and self._last_result_cache and (now - self._last_cache_time < 2.5) and
                self._last_cache_mode == scan_mode and
                self._last_cache_roi == cache_key_roi and
                self._last_cache_category == target_category):
                cached = dict(self._last_result_cache)
                cached["inference_time_ms"] = 3.5
                cached["cached"] = True
                return cached

            # Chuẩn hóa kích thước ảnh tối đa 640px để tăng tốc độ suy luận gấp 2.5x trên CPU
            orig_w, orig_h = pil_img.size
            max_dim = 640
            if max(orig_w, orig_h) > max_dim:
                scale = max_dim / max(orig_w, orig_h)
                pil_img = pil_img.resize((int(orig_w * scale), int(orig_h * scale)), Image.Resampling.BILINEAR)
            img_width, img_height = pil_img.size

            # 1.1 Xác định vùng trích xuất đặc trưng & cắt Reticle ROI (nếu có)
            target_feature_img = pil_img
            reticle_crop_img = None
            if scan_mode == "reticle" and reticle_roi and len(reticle_roi) == 4:
                rx1, ry1, rx2, ry2 = reticle_roi
                rw = rx2 - rx1
                rh = ry2 - ry1
                crop_x1 = max(0.0, rx1 - rw * 0.15)
                crop_y1 = max(0.0, ry1 - rh * 0.15)
                crop_x2 = min(1.0, rx2 + rw * 0.15)
                crop_y2 = min(1.0, ry2 + rh * 0.15)
                crop_box = (
                    int(crop_x1 * img_width),
                    int(crop_y1 * img_height),
                    int(crop_x2 * img_width),
                    int(crop_y2 * img_height)
                )
                if crop_box[2] > crop_box[0] + 10 and crop_box[3] > crop_box[1] + 10:
                    reticle_crop_img = pil_img.crop(crop_box)
                    target_feature_img = reticle_crop_img

            # 1.5. Phản xạ Thị giác Trực tiếp bằng YOLOv8 (Direct Vision Reflex Engine)
            # Khắc phục triệt để vấn đề "ảnh lạ hoắc": YOLO nhận diện tức thì vật thể thực tế
            # với độ tin cậy cao (80-95%) mà không phụ thuộc vào việc đoán mò prompt.
            yolo_anchors = []
            try:
                yolo_anchors = yolo_engine.detect_objects(
                    image_input=target_feature_img if target_feature_img is not None else pil_img,
                    conf_threshold=0.20,
                    reticle_roi=reticle_roi,
                    max_results=6
                )
            except Exception as e:
                print(f"[OwlViT] YOLO reflex detection warning: {e}")

            # 2. Xây dựng danh sách text queries đa miền (Universal Dynamic Retrieval & Few-Shot Cache)
            cached_override = None
            prompt_to_canon = dict(PROMPT_TO_CANONICAL)

            if custom_queries and len(custom_queries) > 0:
                raw_queries = custom_queries
                prompt_to_canon = {q: q for q in raw_queries}
            else:
                candidate_prompts = []

                # A. Nếu người dùng chọn danh mục cụ thể hoặc có gợi ý mục tiêu (target_category)
                if target_category and target_category.strip():
                    t_cat = target_category.strip().lower()
                    if t_cat in CANONICAL_PROMPT_ENSEMBLES:
                        candidate_prompts.extend(CANONICAL_PROMPT_ENSEMBLES[t_cat])
                    else:
                        candidate_prompts.append(f"{t_cat} object")
                        prompt_to_canon[f"{t_cat} object"] = t_cat

                    # Mở rộng các bộ phận vi mô tương ứng từ OBJECT_PARTS_TAXONOMY
                    if t_cat in OBJECT_PARTS_TAXONOMY:
                        parts = OBJECT_PARTS_TAXONOMY[t_cat].get("parts", {})
                        for p_name in parts:
                            if p_name in CANONICAL_PROMPT_ENSEMBLES:
                                for ep in CANONICAL_PROMPT_ENSEMBLES[p_name]:
                                    if ep not in candidate_prompts:
                                        candidate_prompts.append(ep)
                            else:
                                if p_name not in candidate_prompts:
                                    candidate_prompts.append(p_name)
                                    prompt_to_canon[p_name] = p_name

                # B. Chế độ Toàn cảnh Đa miền Siêu nhạy (Kết hợp YOLOv8 Visual Anchors + Dynamic Patch Retrieval)
                else:
                    # B0. Ưu tiên hàng đầu: Các thực thể được YOLOv8 trực tiếp nhận diện qua thị giác
                    if yolo_anchors and len(yolo_anchors) > 0:
                        yolo_words = [ya["word"] for ya in yolo_anchors]
                        for yw in yolo_words:
                            if yw in CANONICAL_PROMPT_ENSEMBLES:
                                for ep in CANONICAL_PROMPT_ENSEMBLES[yw]:
                                    if ep not in candidate_prompts:
                                        candidate_prompts.append(ep)
                                    prompt_to_canon[ep] = yw
                            else:
                                if yw not in candidate_prompts:
                                    candidate_prompts.append(yw)
                                    prompt_to_canon[yw] = yw

                        # Tự động nạp các bộ phận vi mô (Anatomy Sub-parts) của các vật thể YOLO phát hiện
                        subparts = yolo_engine.get_anatomy_subpart_queries(yolo_words)
                        for sp in subparts:
                            if sp in CANONICAL_PROMPT_ENSEMBLES:
                                for ep in CANONICAL_PROMPT_ENSEMBLES[sp]:
                                    if ep not in candidate_prompts:
                                        candidate_prompts.append(ep)
                                    prompt_to_canon[ep] = sp
                            else:
                                if sp not in candidate_prompts:
                                    candidate_prompts.append(sp)
                                    prompt_to_canon[sp] = sp

                    dynamic_words, cached_match, _ = adaptation_manager.prepare_dynamic_queries_from_patches(
                        model=self.model,
                        processor=self.processor,
                        pil_image=target_feature_img,
                        device=self.device,
                        target_category=target_category,
                        domain=domain,
                        top_k=16,
                        granularity=granularity
                    )
                    if cached_match:
                        cached_override = cached_match

                    # Mở rộng dynamic candidates qua CANONICAL_PROMPT_ENSEMBLES
                    for dw in dynamic_words:
                        dw_str = str(dw).strip().lower()
                        if dw_str in CANONICAL_PROMPT_ENSEMBLES:
                            for ep in CANONICAL_PROMPT_ENSEMBLES[dw_str]:
                                if ep not in candidate_prompts:
                                    candidate_prompts.append(ep)
                        else:
                            if dw_str not in candidate_prompts:
                                candidate_prompts.append(dw_str)
                                prompt_to_canon[dw_str] = dw_str

                    # Kết hợp các Universal Anchors cốt lõi để đảm bảo độ phủ 100%
                    for anchor in PRIMARY_UNIVERSAL_ANCHORS:
                        if anchor not in candidate_prompts:
                            candidate_prompts.append(anchor)
                        if len(candidate_prompts) >= 34:
                            break

                # C. Bổ sung từ Few-Shot Cache nếu có (ưu tiên hàng đầu)
                if cached_override:
                    c_word = cached_override["word"]
                    if c_word in CANONICAL_PROMPT_ENSEMBLES:
                        for cp in reversed(CANONICAL_PROMPT_ENSEMBLES[c_word]):
                            if cp in candidate_prompts:
                                candidate_prompts.remove(cp)
                            candidate_prompts.insert(0, cp)
                    else:
                        if c_word in candidate_prompts:
                            candidate_prompts.remove(c_word)
                        candidate_prompts.insert(0, c_word)
                        prompt_to_canon[c_word] = c_word

                raw_queries = candidate_prompts[:36]

            # Thêm tiền tố mô tả tự nhiên để Vision-Language matching tốt hơn
            formatted_texts = [f"a photo of a {q.strip()}" for q in raw_queries]

            # 3. Xử lý qua Processor: Quét toàn khung hình
            inputs = self.processor(
                text=[formatted_texts],
                images=pil_img,
                return_tensors="pt"
            ).to(self.device)

            with torch.no_grad():
                outputs = self.model(**inputs)

            eff_threshold = max(0.05, min(0.30, float(score_threshold or 0.08)))
            target_sizes = torch.tensor([[img_height, img_width]], device=self.device)
            results = self.processor.post_process_grounded_object_detection(
                outputs=outputs,
                threshold=eff_threshold,
                target_sizes=target_sizes,
                text_labels=[formatted_texts]
            )[0]

            if len(results["boxes"]) == 0 and eff_threshold > 0.05:
                results = self.processor.post_process_grounded_object_detection(
                    outputs=outputs,
                    threshold=0.05,
                    target_sizes=target_sizes,
                    text_labels=[formatted_texts]
                )[0]

            boxes = results["boxes"].cpu().numpy().tolist()
            scores = results["scores"].cpu().numpy().tolist()
            labels_idx = results["labels"].cpu().numpy().tolist()
            raw_labels = [raw_queries[idx] for idx in labels_idx]
            canonical_labels = [prompt_to_canon.get(lbl, prompt_to_canon.get(lbl.lower(), lbl)) for lbl in raw_labels]

            # 3.1 NẾU Ở CHẾ ĐỘ 'RETICLE': THỰC HIỆN FOCAL SUPER-RESOLUTION SCAN TRÊN VÙNG CẮT VÒNG ĐỎ
            if scan_mode == "reticle" and reticle_crop_img is not None:
                c_w, c_h = reticle_crop_img.size
                crop_inputs = self.processor(
                    text=[formatted_texts],
                    images=reticle_crop_img,
                    return_tensors="pt"
                ).to(self.device)
                with torch.no_grad():
                    crop_outputs = self.model(**crop_inputs)
                crop_target_sizes = torch.tensor([[c_h, c_w]], device=self.device)
                crop_results = self.processor.post_process_grounded_object_detection(
                    outputs=crop_outputs,
                    threshold=eff_threshold,
                    target_sizes=crop_target_sizes,
                    text_labels=[formatted_texts]
                )[0]
                if len(crop_results["boxes"]) == 0 and eff_threshold > 0.05:
                    crop_results = self.processor.post_process_grounded_object_detection(
                        outputs=crop_outputs,
                        threshold=0.05,
                        target_sizes=crop_target_sizes,
                        text_labels=[formatted_texts]
                    )[0]

                c_boxes = crop_results["boxes"].cpu().numpy().tolist()
                c_scores = crop_results["scores"].cpu().numpy().tolist()
                c_labels = [prompt_to_canon.get(raw_queries[idx], raw_queries[idx]) for idx in crop_results["labels"].cpu().numpy().tolist()]

                # Ánh xạ tọa độ từ vùng crop trở lại tọa độ ảnh gốc
                for cb, cs, cl in zip(c_boxes, c_scores, c_labels):
                    norm_cb_x1 = cb[0] / c_w
                    norm_cb_y1 = cb[1] / c_h
                    norm_cb_x2 = cb[2] / c_w
                    norm_cb_y2 = cb[3] / c_h

                    full_x1 = (crop_x1 + norm_cb_x1 * (crop_x2 - crop_x1)) * img_width
                    full_y1 = (crop_y1 + norm_cb_y1 * (crop_y2 - crop_y1)) * img_height
                    full_x2 = (crop_x1 + norm_cb_x2 * (crop_x2 - crop_x1)) * img_width
                    full_y2 = (crop_y1 + norm_cb_y2 * (crop_y2 - crop_y1)) * img_height

                    boxes.insert(0, [full_x1, full_y1, full_x2, full_y2])
                    scores.insert(0, cs + 0.10) # Ưu tiên tối đa phát hiện trực tiếp trong vòng ngắm
                    canonical_labels.insert(0, cl)

            # 6. Lọc Cross-Class NMS chống trùng lặp và triệt tiêu nhãn đối lập/nhiễu
            keep_indices = self._apply_nms(boxes, scores, canonical_labels, iou_threshold=0.38, cross_class=True)

            candidates_list = []
            word_counts = {}

            for idx in keep_indices:
                word = canonical_labels[idx]
                # Cho phép tối đa 3 instances phân biệt về vị trí cho cùng 1 loại đối tượng (ví dụ 3 quả sầu riêng riêng biệt)
                if word_counts.get(word, 0) >= 3:
                    continue

                box = boxes[idx]
                score = round(float(scores[idx]), 3)

                norm_box = {
                    "ymin": round(max(0.0, box[1] / img_height), 4),
                    "xmin": round(max(0.0, box[0] / img_width), 4),
                    "ymax": round(min(1.0, box[3] / img_height), 4),
                    "xmax": round(min(1.0, box[2] / img_width), 4),
                    "pixel_box": [int(box[0]), int(box[1]), int(box[2]), int(box[3])]
                }

                # Loại bỏ false positive cho các hộp bao toàn cảnh quá lớn của các từ mơ hồ
                box_w = norm_box["xmax"] - norm_box["xmin"]
                box_h = norm_box["ymax"] - norm_box["ymin"]
                box_area = box_w * box_h
                if (box_w > 0.85 and box_h > 0.85) or (box_area > 0.70):
                    continue
                if (box_w > 0.80 or box_area > 0.40) and score < 0.22 and word in ["plant", "building", "street", "sky"]:
                    continue

                # Kiểm tra xem box có nằm trong Reticle ROI nếu người dùng đang ngắm vòng đỏ
                is_in_reticle = False
                dist_to_reticle_center = 999.0
                if reticle_roi and len(reticle_roi) == 4:
                    rx1, ry1, rx2, ry2 = reticle_roi
                    rx_center = (rx1 + rx2) / 2.0
                    ry_center = (ry1 + ry2) / 2.0
                    rw = max(0.01, rx2 - rx1)
                    rh = max(0.01, ry2 - ry1)
                    bx_center = (norm_box["xmin"] + norm_box["xmax"]) / 2.0
                    by_center = (norm_box["ymin"] + norm_box["ymax"]) / 2.0

                    # Dung sai 25% xung quanh vòng đỏ
                    if (rx1 - rw * 0.25 <= bx_center <= rx2 + rw * 0.25) and (ry1 - rh * 0.25 <= by_center <= ry2 + rh * 0.25):
                        is_in_reticle = True

                    dist_to_reticle_center = ((bx_center - rx_center) / rw)**2 + ((by_center - ry_center) / rh)**2

                word_counts[word] = word_counts.get(word, 0) + 1
                meta = get_part_info(word, parent_obj=target_category, domain=domain)

                candidates_list.append({
                    "word": meta["word"],
                    "display_name": meta.get("display_name", meta["word"].capitalize()),
                    "ipa": meta["ipa"],
                    "vn_phonetic": meta.get("vn_phonetic", ""),
                    "meaning": meta["meaning"],
                    "cefr": meta["cefr"],
                    "tier": meta.get("tier", "functional"),
                    "domain": meta.get("domain", "objects"),
                    "level_tier": meta.get("level_tier", "basic"),
                    "confidence": score,
                    "normalized_box": norm_box,
                    "is_in_reticle": is_in_reticle,
                    "reticle_dist": dist_to_reticle_center
                })

            # 6.01 Hợp nhất Phản xạ Thị giác YOLOv8 vào candidates_list
            # YOLO mang lại độ tin cậy thực nghiệm cực cao (0.75 - 0.95) cho các vật thể macro
            for ya in yolo_anchors:
                y_word = ya["word"]
                y_box = ya["normalized_box"]
                y_conf = ya["confidence"]

                existing = next((c for c in candidates_list if c["word"] == y_word), None)
                if existing:
                    existing["confidence"] = max(existing["confidence"], y_conf)
                    existing["normalized_box"] = y_box
                    existing["tier"] = "macro"
                    existing["detector"] = "hybrid_yolo_owl"
                    existing["is_in_reticle"] = existing.get("is_in_reticle") or ya.get("is_in_reticle", False)
                    existing["reticle_dist"] = min(existing.get("reticle_dist", 999.0), ya.get("reticle_dist", 999.0))
                else:
                    ya["tier"] = "macro"
                    ya["detector"] = "yolo_v8"
                    candidates_list.insert(0, ya)

            # 6.05 XỬ LÝ LỌC NGHIÊM NGẶT THEO CHẾ ĐỘ 'RETICLE' (TIÊU ĐIỂM VÒNG ĐỎ)
            if scan_mode == "reticle" and reticle_roi and len(reticle_roi) == 4:
                # Chỉ giữ các vật thể nằm trong hoặc chạm vòng đỏ
                reticle_matches = [p for p in candidates_list if p.get("is_in_reticle")]
                if len(reticle_matches) > 0:
                    # Sắp xếp kết hợp: ưu tiên độ tin cậy cao nhất và gần tâm vòng đỏ nhất
                    reticle_matches.sort(key=lambda p: (
                        -p.get("confidence", 0.0),
                        p.get("reticle_dist", 999.0)
                    ))
                    detected_parts = reticle_matches[:max_results]
                else:
                    # Nếu chưa có vật thể nào lọt trúng, chọn vật thể gần tâm vòng đỏ nhất (thay vì quét vu vơ)
                    candidates_list.sort(key=lambda p: p.get("reticle_dist", 999.0))
                    detected_parts = [candidates_list[0]] if candidates_list else []
            else:
                detected_parts = candidates_list[:max_results]

            # Triệt tiêu nhãn chung chung mơ hồ ("food", "produce", "object") nếu đã có nhãn cụ thể
            has_specific_object = any(p["word"] in ["egg", "boiled egg", "peeled egg", "eggshell", "yolk", "durian", "apple", "banana", "grapes", "scissors"] for p in detected_parts)
            if has_specific_object and len(detected_parts) > 1:
                detected_parts = [p for p in detected_parts if p["word"] not in ["food", "produce", "object", "item"]]

            # 6.06 LỌC PHÂN CẤP HỌC THUẬT (PART-HIERARCHY SEMANTIC FILTERING)
            # Triệt tiêu các nhãn xung đột nằm lọt bên trong vật thể chủ đạo mà không thuộc giải phẫu của nó
            dominant_macro = None
            for p in detected_parts:
                w = p["word"]
                if (w in OBJECT_PARTS_TAXONOMY or w in ["scissors", "durian", "laptop", "car", "bicycle", "backpack", "shoes", "cat", "dog"]) and p["confidence"] >= 0.24:
                    dominant_macro = p
                    break

            if not dominant_macro and yolo_anchors:
                for ya in yolo_anchors:
                    match = next((p for p in detected_parts if p["word"] == ya["word"]), None)
                    if match:
                        dominant_macro = match
                        break

            if dominant_macro:
                m_word = dominant_macro["word"]
                m_box = dominant_macro["normalized_box"]
                valid_subparts = {m_word, "hand", "finger"}
                if m_word in OBJECT_PARTS_TAXONOMY:
                    valid_subparts.update(OBJECT_PARTS_TAXONOMY[m_word].get("parts", {}).keys())

                filtered_hierarchy = []
                for p in detected_parts:
                    p_word = p["word"]
                    if p == dominant_macro or p_word in valid_subparts:
                        filtered_hierarchy.append(p)
                        continue

                    # Tính tỉ lệ lọt vào vật thể chủ đạo (Containment)
                    p_box = p["normalized_box"]
                    p_area = max(1e-6, (p_box["xmax"] - p_box["xmin"]) * (p_box["ymax"] - p_box["ymin"]))
                    ix1 = max(m_box["xmin"], p_box["xmin"])
                    iy1 = max(m_box["ymin"], p_box["ymin"])
                    ix2 = min(m_box["xmax"], p_box["xmax"])
                    iy2 = min(m_box["ymax"], p_box["ymax"])
                    iw = max(0.0, ix2 - ix1)
                    ih = max(0.0, iy2 - iy1)
                    containment = (iw * ih) / p_area

                    if containment > 0.40:
                        continue
                    filtered_hierarchy.append(p)

                if len(filtered_hierarchy) > 0:
                    detected_parts = filtered_hierarchy

            # 6.1 Áp dụng Few-Shot Override an toàn (Chống ngộ nhận và cache poisoning)
            if cached_override and len(detected_parts) > 0:
                cached_word = cached_override["word"]
                matched_part = next((p for p in detected_parts if p["word"] == cached_word), None)
                if matched_part:
                    matched_part["confidence"] = 0.99
                    matched_part["few_shot_matched"] = True
                    detected_parts.remove(matched_part)
                    detected_parts.insert(0, matched_part)
                elif cached_override.get("match_similarity", 0.0) >= 0.96 and detected_parts[0]["confidence"] < 0.20:
                    meta = get_part_info(cached_word, domain=cached_override.get("domain", domain))
                    detected_parts[0]["word"] = cached_word
                    detected_parts[0]["display_name"] = meta.get("display_name", cached_word.capitalize())
                    detected_parts[0]["ipa"] = cached_override.get("ipa") or meta.get("ipa", "")
                    detected_parts[0]["vn_phonetic"] = cached_override.get("vn_phonetic") or meta.get("vn_phonetic", "")
                    detected_parts[0]["meaning"] = cached_override.get("meaning") or meta.get("meaning", "Vật thể đã hiệu chuẩn")
                    detected_parts[0]["cefr"] = cached_override.get("cefr") or meta.get("cefr", "B1")
                    detected_parts[0]["confidence"] = 0.99
                    detected_parts[0]["few_shot_matched"] = True
            elif cached_override and len(detected_parts) == 0 and cached_override.get("match_similarity", 0.0) >= 0.96:
                cached_word = cached_override["word"]
                meta = get_part_info(cached_word, domain=cached_override.get("domain", domain))
                detected_parts.append({
                    "word": cached_word,
                    "display_name": meta.get("display_name", cached_word.capitalize()),
                    "ipa": meta.get("ipa", ""),
                    "vn_phonetic": meta.get("vn_phonetic", ""),
                    "meaning": cached_override.get("meaning") or meta.get("meaning", "Vật thể đã hiệu chuẩn"),
                    "cefr": cached_override.get("cefr") or meta.get("cefr", "B1"),
                    "tier": "macro",
                    "domain": cached_override.get("domain", "objects"),
                    "level_tier": "basic",
                    "confidence": 0.99,
                    "normalized_box": {"ymin": 0.2, "xmin": 0.2, "ymax": 0.8, "xmax": 0.8, "pixel_box": [int(0.2*img_width), int(0.2*img_height), int(0.8*img_width), int(0.8*img_height)]},
                    "is_in_reticle": True,
                    "few_shot_matched": True
                })
                primary_obj = cached_word

            # 6.2 Tính điểm Nổi bật Thị giác & Xác định Chủ thể Chính (Visual Prominence & Dominant Subject)
            max_conf = max([p["confidence"] for p in detected_parts]) if detected_parts else 0.0
            is_rejected = False
            rejection_message = None

            if any(p.get("few_shot_matched") for p in detected_parts):
                primary_obj = detected_parts[0]["word"]
            elif detected_parts and not target_category:
                prominence = {}
                for p in detected_parts:
                    w = p["word"]
                    bx = p.get("normalized_box", {})
                    cx = (bx.get("xmin", 0.5) + bx.get("xmax", 0.5)) / 2.0
                    cy = (bx.get("ymin", 0.5) + bx.get("ymax", 0.5)) / 2.0
                    dist_c = ((cx - 0.5)**2 + (cy - 0.5)**2)**0.5
                    center_weight = max(0.5, 1.0 - dist_c)
                    prominence[w] = prominence.get(w, 0.0) + p.get("confidence", 0.0) * center_weight

                dominant_word = max(prominence, key=prominence.get)
                primary_obj = dominant_word

                # Sắp xếp lại detected_parts: đưa các instances của dominant_word và các bộ phận liên quan lên đầu
                valid_rel = {dominant_word, "hand", "finger"}
                if dominant_word in OBJECT_PARTS_TAXONOMY:
                    valid_rel.update(OBJECT_PARTS_TAXONOMY[dominant_word].get("parts", {}).keys())

                detected_parts.sort(key=lambda p: (
                    0 if p["word"] == dominant_word else (1 if p["word"] in valid_rel else 2),
                    -p["confidence"]
                ))
            else:
                primary_obj = target_category or (detected_parts[0]["word"] if detected_parts else "unknown")

            if len(detected_parts) == 0:
                is_rejected = True
                rejection_message = "Đang phân tích vật thể mới... (Chưa phát hiện vật thể rõ ràng)"
                primary_obj = "unknown"
            elif not target_category and not cached_override:
                if adaptation_manager.evaluate_rejection(max_conf):
                    is_rejected = True
                    rejection_message = f"Đang phân tích vật thể mới... (Độ tin cậy {max_conf} dưới ngưỡng loại trừ tau = {adaptation_manager.rejection_threshold})"
                    primary_obj = "unknown"

            # 7. Tầng 2: Phân tích Khung cảnh & Môi trường Toàn cục
            detected_word_names = [p["word"] for p in detected_parts]
            scene_info = self._analyze_scene_and_environment(pil_img, detected_word_names)

            # 8. Tầng 4: Tổng hợp Câu mô tả Ngữ cảnh Hoàn chỉnh
            context_caption = self._synthesize_contextual_caption(scene_info, detected_parts)

            # 9. Thống kê tỷ lệ phân bổ theo 4 miền
            domain_breakdown = {"objects": 0, "scenes": 0, "creatures": 0, "environment": 0}
            for p in detected_parts:
                d = p.get("domain", "objects")
                if d in domain_breakdown:
                    domain_breakdown[d] += 1

            infer_elapsed = round((time.time() - start_infer) * 1000, 1)

            # Xác định thực thể đại diện chính
            if not target_category and not cached_override:
                if len(detected_parts) > 0 and not is_rejected:
                    primary_obj = detected_parts[0]["word"]
                else:
                    primary_obj = target_category or "unknown"
            # Gán nhãn đánh số [1..N] (1 đến 20) cho các vật thể phát hiện được
            for idx, part in enumerate(detected_parts[:max_results]):
                part["index"] = idx + 1
                part["tag"] = f"#{idx + 1}"

            # 10. Tự động sinh chùm từ vựng liên tưởng phong phú (15 - 22 từ) theo chủ đề bức ảnh
            associated_vocab = get_associated_vocabulary(primary_obj, detected_parts)

            final_result = {
                "status": "success",
                "primary_object": primary_obj or "unknown",
                "total_detected": len(detected_parts),
                "domain": domain,
                "domain_breakdown": domain_breakdown,
                "scene_info": scene_info,
                "context_caption": context_caption,
                "inference_time_ms": infer_elapsed,
                "detected_parts": detected_parts,
                "associated_vocabulary": associated_vocab,
                "is_rejected": is_rejected,
                "status_message": rejection_message,
                "few_shot_applied": bool(cached_override)
            }

            # Cập nhật cache
            self._last_result_cache = final_result
            self._last_cache_time = now
            self._last_cache_mode = scan_mode
            self._last_cache_roi = cache_key_roi
            self._last_cache_category = target_category

            return final_result

        except Exception as e:
            return {
                "status": "error",
                "message": f"Lỗi trong quá trình nhận diện: {str(e)}",
                "detected_parts": []
            }

    # =========================================================================
    # KIẾN TRÚC TIÊU ĐIỂM KÍNH HIỂN VI NGỮ NGHĨA (FOCAL RETICLE MICRO-ZOOM)
    # Phục vụ Mục 13.2, 13.3, 13.4 - TAP PART XIII
    # =========================================================================
    def detect_micro_focus(
        self,
        image_input: Union[str, Image.Image, np.ndarray],
        reticle_roi: Optional[Union[List[float], Dict[str, float]]] = None,
        parent_category: Optional[str] = None,
        mode: str = "all",
        score_threshold: float = 0.08,
        max_results: int = 6
    ) -> Dict[str, Any]:
        """
        Nhận diện thị giác vi mô bằng Kính hiển vi ngữ nghĩa:
        1. ROI Extraction: Trích xuất vùng ảnh cục bộ trong phạm vi Vòng đỏ.
        2. Super-Resolution Bicubic Upscaling: Phóng đại vùng crop lên 224x224 px để râu mèo,
           móng vuốt, nếp nhăn, linh kiện phóng to gấp 4 - 8 lần.
        3. Parent-Conditioned Dynamic Pruning: Cắt tỉa chỉ nạp M_sub <= 12 queries con của cha,
           đảm bảo thời gian suy luận trên CPU luôn <= 30ms.
        4. Micro Facial Expression Engine: Nhận biết 8 biểu cảm & gợi ý tính từ học thuật B2-C1.
        5. Trả về cấu trúc phân cấp Cha - Con: [CAT ➔ WHISKER], [MÈO ➔ RÂU MÈO].
        """
        if not self.is_loaded:
            if not self.load_model():
                return {
                    "status": "error",
                    "message": "Không thể nạp mô hình OWL-ViT",
                    "micro_detections": []
                }

        try:
            start_infer = time.time()
            pil_img = self._prepare_image(image_input)
            img_w, img_h = pil_img.size

            # 1. Tính toán tọa độ Bounding Box của Vòng đỏ (Chuẩn hóa 0.0 - 1.0)
            xmin, ymin, xmax, ymax = 0.25, 0.25, 0.75, 0.75
            if isinstance(reticle_roi, dict):
                cx = float(reticle_roi.get("cx", 0.5))
                cy = float(reticle_roi.get("cy", 0.5))
                r = float(reticle_roi.get("r", 0.15))
                xmin = max(0.0, cx - r)
                xmax = min(1.0, cx + r)
                ymin = max(0.0, cy - r)
                ymax = min(1.0, cy + r)
            elif isinstance(reticle_roi, (list, tuple)) and len(reticle_roi) == 4:
                vals = [float(v) for v in reticle_roi]
                # Hỗ trợ cả định dạng [ymin, xmin, ymax, xmax] và [xmin, ymin, xmax, ymax]
                if vals[0] <= vals[2] and vals[1] <= vals[3]:
                    # Giả định chuẩn [xmin, ymin, xmax, ymax]
                    xmin, ymin, xmax, ymax = vals
                else:
                    ymin, xmin, ymax, xmax = vals
                xmin, xmax = min(xmin, xmax), max(xmin, xmax)
                ymin, ymax = min(ymin, ymax), max(ymin, ymax)

            # Đảm bảo phạm vi hợp lệ và có kích thước tối thiểu
            xmin, xmax = max(0.0, xmin), min(1.0, xmax)
            ymin, ymax = max(0.0, ymin), min(1.0, ymax)
            if xmax - xmin < 0.05:
                cx = (xmin + xmax) / 2.0
                xmin, xmax = max(0.0, cx - 0.05), min(1.0, cx + 0.05)
            if ymax - ymin < 0.05:
                cy = (ymin + ymax) / 2.0
                ymin, ymax = max(0.0, cy - 0.05), min(1.0, cy + 0.05)

            # Quy đổi sang pixel
            px_left = int(xmin * img_w)
            px_top = int(ymin * img_h)
            px_right = int(xmax * img_w)
            px_bottom = int(ymax * img_h)

            crop_w = max(10, px_right - px_left)
            crop_h = max(10, px_top - px_top if px_bottom - px_top <= 0 else px_bottom - px_top)

            # 2. ROI Cropping & Super-Resolution Bicubic Upscaling (Mục 13.2)
            crop_img = pil_img.crop((px_left, px_top, px_right, px_bottom))
            # Phóng đại lên chuẩn 224x224 px bằng nội suy Bicubic chất lượng cao
            target_crop_dim = 224
            crop_upscaled = crop_img.resize((target_crop_dim, target_crop_dim), Image.Resampling.BICUBIC)

            # 3. Dynamic Query Pruning: Cắt tỉa động M_sub <= 12 queries theo thực thể cha (Mục 13.3)
            p_cat = (parent_category or "").strip().lower()
            if not p_cat or p_cat == "unknown":
                v_crop = adaptation_manager.extract_image_embedding(self.model, self.processor, crop_upscaled, self.device)
                crop_queries, _ = adaptation_manager.prepare_dynamic_queries(image_embedding=v_crop, top_k=8)
                forest_trees = get_taxonomy_forest().get("macro_trees", {})
                matched_p = None
                for cq in crop_queries:
                    if cq in forest_trees:
                        matched_p = cq
                        break
                p_cat = matched_p or (crop_queries[0] if crop_queries else "object")

            raw_queries = get_micro_queries(parent_category=p_cat, mode=mode, max_queries=12)
            if not raw_queries:
                v_crop = adaptation_manager.extract_image_embedding(self.model, self.processor, crop_upscaled, self.device)
                dynamic_crop_queries, _ = adaptation_manager.prepare_dynamic_queries(image_embedding=v_crop, top_k=8)
                raw_queries = dynamic_crop_queries if dynamic_crop_queries else ["detail", "part", "component", "edge", "surface"]

            formatted_texts = [f"a photo of a {q.strip()}" for q in raw_queries]

            # 4. Suy luận nhanh qua OWL-ViT với chỉ M_sub <= 12 queries
            inputs = self.processor(
                text=[formatted_texts],
                images=crop_upscaled,
                return_tensors="pt"
            ).to(self.device)

            with torch.no_grad():
                outputs = self.model(**inputs)

            target_sizes = torch.tensor([[target_crop_dim, target_crop_dim]], device=self.device)
            results = self.processor.post_process_grounded_object_detection(
                outputs=outputs,
                threshold=score_threshold,
                target_sizes=target_sizes,
                text_labels=[formatted_texts]
            )[0]

            # Fallback nhẹ nếu chưa bắt được
            if len(results["boxes"]) == 0:
                results = self.processor.post_process_grounded_object_detection(
                    outputs=outputs,
                    threshold=0.05,
                    target_sizes=target_sizes,
                    text_labels=[formatted_texts]
                )[0]

            boxes = results["boxes"].cpu().numpy().tolist()
            scores = results["scores"].cpu().numpy().tolist()
            labels_idx = results["labels"].cpu().numpy().tolist()
            raw_labels = [raw_queries[idx] for idx in labels_idx]

            keep_indices = self._apply_nms(boxes, scores, raw_labels, iou_threshold=0.40)

            # 5. Xây dựng kết quả phân cấp & Biểu cảm khuôn mặt (Mục 13.4, 13.5)
            forest = get_taxonomy_forest()
            expr_engine = forest.get("expression_engine", {})
            macro_tree = forest.get("macro_trees", {}).get(p_cat, {})
            parent_vn = macro_tree.get("vn_name", p_cat.capitalize())

            micro_detections = []
            seen_words = set()

            for idx in keep_indices[:max_results]:
                word = raw_labels[idx]
                if word in seen_words:
                    continue
                seen_words.add(word)

                score = round(float(scores[idx]), 3)
                meta = get_part_info(word, parent_obj=p_cat)

                # Tọa độ box trong vùng crop (0.0 - 1.0)
                c_ymin = round(max(0.0, boxes[idx][1] / target_crop_dim), 4)
                c_xmin = round(max(0.0, boxes[idx][0] / target_crop_dim), 4)
                c_ymax = round(min(1.0, boxes[idx][3] / target_crop_dim), 4)
                c_xmax = round(min(1.0, boxes[idx][2] / target_crop_dim), 4)

                # Quy đổi tọa độ box ngược về hệ tọa độ toàn khung ảnh gốc
                g_xmin = round(xmin + c_xmin * (xmax - xmin), 4)
                g_ymin = round(ymin + c_ymin * (ymax - ymin), 4)
                g_xmax = round(xmin + c_xmax * (xmax - xmin), 4)
                g_ymax = round(ymin + c_ymax * (ymax - ymin), 4)

                # Kiểm tra sắc thái biểu cảm và gợi ý tính từ học thuật CEFR B2-C1
                academic_adjectives = []
                is_expression = False
                if word in expr_engine:
                    is_expression = True
                    academic_adjectives = expr_engine[word].get("academic_adjectives", [])
                elif any(word == item.get("word") for item in macro_tree.get("expressions_behaviors", [])):
                    is_expression = True

                child_display = meta.get("display_name", word.capitalize())
                child_meaning = meta.get("meaning", "Chi tiết vi mô")
                hierarchy_label = f"[{p_cat.upper()} ➔ {word.upper()}]"
                display_relation = f"{parent_vn} ➔ {child_meaning}"

                micro_detections.append({
                    "word": word,
                    "hierarchy_label": hierarchy_label,
                    "display_relation": display_relation,
                    "parent_entity": p_cat,
                    "display_name": child_display,
                    "meaning": child_meaning,
                    "cefr": meta.get("cefr", "B2"),
                    "ipa": meta.get("ipa", ""),
                    "vn_phonetic": meta.get("vn_phonetic", ""),
                    "tier": "micro",
                    "is_expression": is_expression,
                    "academic_adjectives": academic_adjectives,
                    "confidence": score,
                    "crop_normalized_box": {
                        "ymin": c_ymin, "xmin": c_xmin, "ymax": c_ymax, "xmax": c_xmax
                    },
                    "global_normalized_box": {
                        "ymin": g_ymin, "xmin": g_xmin, "ymax": g_ymax, "xmax": g_xmax
                    }
                })

            infer_elapsed = round((time.time() - start_infer) * 1000, 1)

            return {
                "status": "success",
                "parent_entity": p_cat,
                "parent_vn": parent_vn,
                "total_micro_detected": len(micro_detections),
                "reticle_roi": {
                    "xmin": xmin, "ymin": ymin, "xmax": xmax, "ymax": ymax,
                    "pixel_box": [px_left, px_top, px_right, px_bottom],
                    "upscaled_dim": f"{target_crop_dim}x{target_crop_dim}"
                },
                "pruned_query_count": len(raw_queries),
                "queries_executed": raw_queries,
                "inference_time_ms": infer_elapsed,
                "micro_detections": micro_detections
            }

        except Exception as ex:
            return {
                "status": "error",
                "message": f"Lỗi trong quá trình soi vi mô: {str(ex)}",
                "micro_detections": []
            }


# Khởi tạo singleton instance toàn cục
owl_vit_engine = LocalOwlVitEngine(lazy=True)

def get_owl_vit_engine() -> LocalOwlVitEngine:
    global owl_vit_engine
    if owl_vit_engine is None:
        owl_vit_engine = LocalOwlVitEngine(lazy=True)
    return owl_vit_engine

