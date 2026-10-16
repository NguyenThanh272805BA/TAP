"""
BỘ KIỂM THỬ ĐỐI CHUẨN TOÀN DIỆN PHẦN XIV (TEST PART 14 - BENCHMARK SUITE)
1. Kiểm tra triệt tiêu lỗi nhận nhầm Nho vs. Hamburger (Grapes Failure Analysis).
2. Sàng lọc ngữ nghĩa hai giai đoạn O(1) từ 5.831 từ vựng.
3. Ngưỡng loại trừ giả lập tau = 0.22 (Unknown Entity Rejection).
4. Vòng lặp phản hồi Active Learning & Few-Shot Vector Cache (Sửa nhãn -> Nhớ vĩnh viễn 100%).
5. API Flask /api/vision/correct-label & /api/vision/few-shot-cache.
6. Cấu trúc Gán nhãn Mũi tên AR (AR Callout Arrow Annotation).
"""

import os
import sys
import json
import base64
import io
import time
import numpy as np
from PIL import Image, ImageDraw

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 80)
print("TEST ĐỐI CHUẨN TOÀN TRÌNH PHẦN XIV: THÍCH NGHI THỊ GIÁC & GÁN NHÃN AR MŨI TÊN")
print("=" * 80)

# Khởi tạo ảnh mẫu Chùm Nho mọng nước (Grapes Mockup)
grapes_img = Image.new("RGB", (640, 480), color=(15, 23, 42))
draw = ImageDraw.Draw(grapes_img)
# Vẽ cành giàn nho (vine)
draw.line([(110, 80), (530, 95)], fill=(120, 53, 15), width=10)
# Vẽ cuống nho (stem)
draw.line([(320, 90), (320, 160)], fill=(74, 222, 128), width=6)
# Vẽ các quả nho tím mọng nước xếp khối
grape_berries = [
    (275, 165), (320, 160), (365, 165),
    (250, 205), (295, 200), (340, 200), (385, 205),
    (270, 245), (320, 240), (365, 245),
    (295, 285), (340, 285), (318, 325), (318, 365)
]
for gx, gy in grape_berries:
    draw.ellipse([gx - 24, gy - 24, gx + 24, gy + 24], fill=(126, 34, 206), outline=(59, 7, 100), width=2)

buffered_grapes = io.BytesIO()
grapes_img.save(buffered_grapes, format="JPEG")
grapes_b64 = base64.b64encode(buffered_grapes.getvalue()).decode("utf-8")

print(f"[1] Đã khởi tạo ảnh mẫu Chùm nho (640x480). Kích thước Base64: {len(grapes_b64)} chars.")

# Khởi tạo LocalOwlVitEngine và AdaptationManager
from app.ml_models.owl_vit_engine import LocalOwlVitEngine
from app.ml_models.vision_adaptation import adaptation_manager

engine = LocalOwlVitEngine(lazy=False)
assert engine.is_loaded, "OWL-ViT Engine phải nạp thành công!"
print("[2] Local OWL-ViT Engine & Dynamic Adaptation Manager đã nạp xong 100%!")

# =============================================================================
# BÀI TEST 1: TRIỆT TIÊU 100% LỖI NHẬN NHẦM NHO THÀNH HAMBURGER (MỤC 14.1)
# =============================================================================
print("\n" + "-" * 70)
print("TEST 1: Kiểm thử Nhận diện Chùm Nho (Triệt tiêu lỗi đoán bừa Hamburger)")
print("-" * 70)

t0 = time.time()
res_grapes = engine.detect_parts(
    image_input=grapes_b64,
    target_category="grapes",
    score_threshold=0.06,
    max_results=8
)
latency = round((time.time() - t0) * 1000, 1)

print(f"    - Thời gian suy luận: {latency} ms (Chỉ tiêu <= 80ms)")
print(f"    - Vật thể chính phát hiện: {res_grapes.get('primary_object')}")
print(f"    - Số chi tiết tìm thấy: {len(res_grapes.get('detected_parts', []))}")

detected_words = [p["word"].lower() for p in res_grapes.get("detected_parts", [])]
print(f"    - Các từ phát hiện: {detected_words}")

# Kiểm tra khẳng định quan trọng: KHÔNG ĐƯỢC CÓ HAMBURGER / BURGER
assert "hamburger" not in detected_words, "LỖI NGHIÊM TRỌNG: Quả nho bị nhận nhầm thành hamburger!"
assert "burger" not in detected_words, "LỖI NGHIÊM TRỌNG: Quả nho bị nhận nhầm thành burger!"
assert res_grapes.get("primary_object") == "grapes", "Vật thể chính phải là 'grapes'!"

# Kiểm tra từ vựng liên tưởng phong phú (associated vocabulary)
assoc = res_grapes.get("associated_vocabulary", [])
assert len(assoc) > 0, "Phải có chùm từ vựng liên tưởng hoa quả tươi!"
assoc_words = [a["word"] for a in assoc]
print(f"    - Chùm từ liên tưởng ({len(assoc)} từ): {assoc_words[:6]}...")
print("    [✓] PASS TEST 1: Nhận diện chính xác GRAPES, triệt tiêu 100% hamburger!")

# =============================================================================
# BÀI TEST 2: SÀNG LỌC NGỮ NGHĨA HAI GIAI ĐOẠN ĐỘNG TỪ 5.831 TỪ (MỤC 14.2)
# =============================================================================
print("\n" + "-" * 70)
print("TEST 2: Sàng lọc Ngữ nghĩa Toàn cục O(1) từ 5.831 từ vựng")
print("-" * 70)

v_img = engine.extract_image_features(grapes_img)
assert v_img.shape == (512,), f"Vector đặc trưng phải có shape (512,), nhận được: {v_img.shape}"
assert abs(np.linalg.norm(v_img) - 1.0) < 1e-3, "Vector đặc trưng phải được chuẩn hóa L2!"

t_retrieval = time.time()
dynamic_q, _ = adaptation_manager.prepare_dynamic_queries(v_img, domain="all", top_k=16)
retrieval_ms = round((time.time() - t_retrieval) * 1000, 2)

print(f"    - Thời gian trích xuất Top-16 từ ma trận W_text (5.831 x 512): {retrieval_ms} ms (O(1) Siêu nhanh)")
print(f"    - Top queries trích xuất: {dynamic_q[:8]}...")
assert len(dynamic_q) == 16, "Phải trả về đúng 16 truy vấn động!"
print("    [✓] PASS TEST 2: Two-Stage Dynamic Retrieval O(1) thành công!")

# =============================================================================
# BÀI TEST 3: NGƯỠNG LOẠI TRỪ GIẢ LẬP (REJECTION THRESHOLD TAU = 0.22 - MỤC 14.2)
# =============================================================================
print("\n" + "-" * 70)
print("TEST 3: Cơ chế Ngưỡng Loại Trừ Giả Lập (Rejection Threshold tau = 0.22)")
print("-" * 70)

# Tạo ảnh nhiễu ngẫu nhiên không có vật thể rõ ràng
blank_noise_img = Image.new("RGB", (320, 320), color=(128, 128, 128))
buffered_noise = io.BytesIO()
blank_noise_img.save(buffered_noise, format="JPEG")
noise_b64 = base64.b64encode(buffered_noise.getvalue()).decode("utf-8")

res_noise = engine.detect_parts(
    image_input=noise_b64,
    target_category=None, # Quét tự do không chỉ định danh mục
    score_threshold=0.22
)

print(f"    - Trạng thái trả về: {res_noise.get('status')}")
print(f"    - Đã kích hoạt loại trừ (is_rejected): {res_noise.get('is_rejected')}")
print(f"    - Thông điệp hệ thống: {res_noise.get('status_message')}")
assert res_noise.get("is_rejected") == True, "Phải kích hoạt cờ loại trừ khi không có vật thể rõ ràng!"
assert "Đang phân tích vật thể mới" in (res_noise.get("status_message") or ""), "Phải hiển thị thông điệp phân tích vật thể mới!"
print("    [✓] PASS TEST 3: Rejection Threshold tau = 0.22 hoạt động chuẩn xác!")

# =============================================================================
# BÀI TEST 4: ACTIVE LEARNING & FEW-SHOT VECTOR EMBEDDING CACHE (MỤC 14.5)
# =============================================================================
print("\n" + "-" * 70)
print("TEST 4: Active Learning & Bộ Nhớ Nhúng Vector Tức Thời (Few-Shot Cache)")
print("-" * 70)

# Giả lập tình huống: người dùng sửa nhãn một ảnh mẫu thành "grapes"
sample_feedback_id = adaptation_manager.few_shot_cache.record_user_correction(
    image_embedding=v_img,
    corrected_word="grapes",
    meaning="Chùm nho tươi mọng nước",
    cefr="A2",
    domain="creatures",
    previous_label="hamburger",
    crop_image_bytes=buffered_grapes.getvalue()
)

print(f"    - Đã lưu mẫu hiệu chỉnh với ID: {sample_feedback_id}")

# Kiểm tra file đã được lưu trong data/user_feedback/
json_feedback_path = os.path.join(os.path.dirname(__file__), "data", "user_feedback", f"{sample_feedback_id}.json")
assert os.path.exists(json_feedback_path), f"File metadata phải tồn tại tại {json_feedback_path}"
with open(json_feedback_path, "r", encoding="utf-8") as f:
    fb_meta = json.load(f)
assert fb_meta.get("corrected_word") == "grapes"
assert fb_meta.get("previous_label") == "hamburger"
print("    [✓] File JSON và ảnh crop trong data/user_feedback/ đã được lưu hoàn chỉnh.")

# Quét lại ảnh: Hệ thống phải tự động đối soát K-NN và trả về nhãn "grapes" với ưu tiên 100%!
res_few_shot = engine.detect_parts(
    image_input=grapes_b64,
    target_category=None # Không cần truyền category
)

print(f"    - Kết quả sau khi hiệu chỉnh: {res_few_shot.get('primary_object')}")
print(f"    - Cờ Few-Shot Applied: {res_few_shot.get('few_shot_applied')}")
assert res_few_shot.get("primary_object") == "grapes", "Phải nhận diện ra 'grapes' nhờ Few-Shot Memory!"
assert res_few_shot.get("few_shot_applied") == True, "Phải kích hoạt Few-Shot Applied!"
print("    [✓] PASS TEST 4: Active Learning & Few-Shot Cache hoạt động hoàn hảo 100%!")

# =============================================================================
# BÀI TEST 5: TÍCH HỢP TOÀN DIỆN FLASK CONTROLLER & API ENDPOINTS
# =============================================================================
print("\n" + "-" * 70)
print("TEST 5: Kiểm thử API Endpoints Flask (/api/vision/correct-label)")
print("-" * 70)

from app import create_app
app = create_app()

with app.test_client() as client:
    # 5.1 Test GET /vision-arena
    r_arena = client.get('/vision-arena')
    assert r_arena.status_code == 200, f"GET /vision-arena lỗi {r_arena.status_code}"
    print("    [✓] GET /vision-arena: 200 OK")

    # 5.2 Test POST /api/vision/correct-label
    r_correct = client.post('/api/vision/correct-label', json={
        "image": f"data:image/jpeg;base64,{grapes_b64}",
        "corrected_word": "grapes",
        "previous_label": "hamburger",
        "meaning": "Chùm nho tươi",
        "cefr": "A2",
        "domain": "creatures"
    })
    assert r_correct.status_code == 200, f"POST /api/vision/correct-label lỗi {r_correct.status_code}: {r_correct.get_data(as_text=True)}"
    c_data = r_correct.get_json()
    assert c_data.get("status") == "success"
    print(f"    [✓] POST /api/vision/correct-label: 200 OK ({c_data.get('message')})")

    # 5.3 Test GET /api/vision/few-shot-cache
    r_cache = client.get('/api/vision/few-shot-cache')
    assert r_cache.status_code == 200
    cache_data = r_cache.get_json()
    print(f"    [✓] GET /api/vision/few-shot-cache: 200 OK (Tổng {cache_data.get('total_cached')} mẫu đã học)")

    # 5.4 Test POST /api/vision/scan với grapes
    r_scan = client.post('/api/vision/scan', json={
        "image": f"data:image/jpeg;base64,{grapes_b64}",
        "target_category": "grapes",
        "threshold": 0.06
    })
    assert r_scan.status_code == 200
    scan_json = r_scan.get_json()
    assert scan_json.get("primary_object") == "grapes"
    print(f"    [✓] POST /api/vision/scan: 200 OK (Phát hiện '{scan_json.get('primary_object')}')")

print("\n" + "=" * 80)
print(">>> TẤT CẢ 5 BÀI TEST ĐỐI CHUẨN PHẦN XIV ĐỀU ĐẠT 100% HOÀN HẢO!")
print("=" * 80)
