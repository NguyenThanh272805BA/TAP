<div align="center">

# 🧠 TAP — Nền tảng Học Tiếng Anh Tương tác Ngữ cảnh Multi-Brain Hybrid AI

**Hệ thống học tiếng Anh toàn diện kết hợp 6 Bộ não AI Cục bộ (100% Offline CPU), Thị giác Máy tính Kép Phân tầng (YOLOv8 + OWL-ViT), Tác tử Sư phạm Master G và AI Tạo sinh Đám mây (Google Gemini)**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-INT8_Quantized-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)](https://pytorch.org/)
[![Transformers](https://img.shields.io/badge/HuggingFace-DistilBERT_%7C_OWL--ViT-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)](https://huggingface.co/)
[![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8n-00FFFF?style=for-the-badge)](https://docs.ultralytics.com/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-Multi--Key_SSE-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://ai.google.dev/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)](https://www.mysql.com/)

</div>

---

## 📑 Mục lục

1. [Tổng quan & Động lực](#-tổng-quan--động-lực)
2. [Tính năng Nổi bật](#-tính-năng-nổi-bật)
3. [Kiến trúc Hệ thống (System Architecture)](#-kiến-trúc-hệ-thống-system-architecture)
4. [Hệ thống Đa Bộ Não AI & Thuật toán Lõi](#-hệ-thống-đa-bộ-não-ai--thuật-toán-lõi)
5. [Phân hệ Thị giác Máy tính — Vision Arena 3.0](#-phân-hệ-thị-giác-máy-tính--vision-arena-30)
6. [Ngăn xếp Công nghệ (Tech Stack)](#-ngăn-xếp-công-nghệ-tech-stack)
7. [Cấu trúc Thư mục](#-cấu-trúc-thư-mục)
8. [Thiết kế Cơ sở Dữ liệu](#-thiết-kế-cơ-sở-dữ-liệu)
9. [Hệ thống Giao diện & REST API](#-hệ-thống-giao-diện--rest-api)
10. [Hướng dẫn Cài đặt & Khởi chạy](#-hướng-dẫn-cài-đặt--khởi-chạy)
11. [Kiểm thử & Đối chuẩn Hiệu năng (Benchmarks)](#-kiểm-thử--đối-chuẩn-hiệu-năng-benchmarks)
12. [Định hướng Phát triển](#-định-hướng-phát-triển)
13. [Tác giả & Tài liệu Liên quan](#-tác-giả--tài-liệu-liên-quan)

---

## 🌟 Tổng quan & Động lực

Phần lớn ứng dụng học ngoại ngữ ứng dụng AI hiện nay là các **"Cloud AI Wrapper"** — gửi mọi yêu cầu lên API đám mây (OpenAI / Gemini). Mô hình này tồn tại 3 điểm nghẽn chí mạng:
- **Độ trễ cao (2 – 4 giây/lượt):** Phá vỡ mạch phản xạ tự nhiên của người học.
- **Chi phí Token tăng tuyến tính theo quy mô:** Khó triển khai miễn phí hoặc quy mô lớn cho trường học.
- **Phụ thuộc tuyệt đối vào Internet:** Mất mạng hoặc hết quota API là ứng dụng tê liệt hoàn toàn.

**TAP** giải quyết bài toán trên bằng **Kiến trúc Multi-Brain Hybrid AI** (tương tự cơ chế xe lai xăng – điện):
- **Trí tuệ Cục bộ (Local AI trên CPU):** Đảm nhận hơn **83% tác vụ học tập cốt lõi** (chấm ngữ pháp, phân loại ý định, dự đoán trí nhớ SRS, gán cấp độ CEFR, gợi ý từ vựng, bóc tách thực thể, nhận diện đồ vật qua camera) với độ trễ chỉ từ **0.01 ms – 18.5 ms**, chi phí **0 đồng**, và hoạt động **100% Offline**.
- **Trí tuệ Đám mây (Cloud GenAI — Google Gemini):** Chỉ được kích hoạt qua **Cổng Bất định (Uncertainty Gate)** khi gặp câu trúc trắc/ngoài phân phối (OOD) hoặc cho các tác vụ giàu tính sáng tạo như dẫn chuyện Text-RPG và đối thoại mở, kết hợp **Server-Sent Events (SSE)** và **Ring-Buffer Multi-Key Rotation**.

| Chỉ số Nổi bật | Kết quả Thực nghiệm |
| :--- | :--- |
| ⚡ **Tốc độ chấm ngữ pháp cục bộ** | **18.5 ms** trên CPU (nhanh gấp **~150 lần** Cloud LLM) |
| 💰 **Tiết kiệm chi phí Cloud API** | Giảm **87.5%** lượng token tiêu thụ (**83.3%** xử lý tại chỗ) |
| 📡 **Khả năng tự chủ ngoại tuyến** | **100%** phân hệ cốt lõi & Vision Arena chạy mượt khi ngắt mạng |
| 👁️ **Độ tin cậy nhận diện Vision Arena 3.0** | **80% – 95%** với phản xạ YOLOv8 (**30 – 45 ms**) + giải phẫu vi mô OWL-ViT |
| 🗜️ **Nén mô hình Transformer (INT8)** | Giảm **48.2%** dung lượng đĩa (`255 MB → 132 MB`), tăng tốc **7.27x** |

---

## 🚀 Tính năng Nổi bật

### 1. Hệ thống Học tập & Tác tử Sư phạm Master G
- **Master G Pedagogical Agent (BDI Loop):** Tác tử sư phạm tự hành chạy 100% Offline theo chu trình *Perceive → Diagnose → Plan → Act*, quét **Radar Năng lực 6 chiều**, lịch sử bài thi và từ vựng sắp quên để chẩn đoán điểm yếu và thiết kế phiên luyện tập cá nhân hóa.
- **Chấm Ngữ pháp Tức thì & Nhận xét Đa cấp độ:** Chấm điểm cú pháp câu viết tự do trong **18.5 ms**, chống gian lận câu cụt/từ đơn lẻ, tự động tổng hợp nhận xét theo 3 sắc thái sư phạm tương ứng trình độ **A1–A2**, **B1–B2**, và **C1–C2**.
- **AI Speaking Studio (`/speaking`):** Luyện phát âm từ vựng đa chủ đề, đánh giá âm thanh đầu vào (`SpeechRecognition` / `pydub`), hiển thị phiên âm chuẩn quốc tế **IPA** và **phiên âm bồi tiếng Việt** hỗ trợ người mới.
- **Cỗ máy Khai phá Bài tập Tự động (`AutonomousCorpusMiner`):** Tự động sinh câu luyện tập mới kết hợp cụm từ (Collocation PMI) và kiểm duyệt cú pháp qua DistilBERT trước khi đưa vào ngân hàng câu hỏi.

### 2. Vision Arena 3.0 — Từ điển Thị giác Đa giác quan (`/vision-arena`)
- **Chụp ảnh & Quét Camera Thời gian thực (100% Offline):** Biến mọi đồ vật xung quanh thành bài học tiếng Anh trực quan kèm **IPA**, **phiên âm tiếng Việt**, **nghĩa chuẩn**, **cấp độ CEFR (A1–C2)**, câu ngữ cảnh và chùm từ liên tưởng.
- **Giải phẫu Vi mô (Micro-Parts Anatomy):** Không chỉ nhận diện vật thể tổng thể (VD: `scissors`), hệ thống còn định vị cả các bộ phận nhỏ cấu thành (VD: `blade`, `handle`, `screw`).
- **Tiêu điểm Vòng đỏ (Spotlight Reticle Super-Resolution):** Vòng ngắm kéo thả/phóng to thu nhỏ trên Canvas, tự động crop siêu phân giải để soi chi tiết siêu nhỏ.
- **Tương tác Ràng buộc 2 Chiều & Few-Shot Self-Calibration:** Hover bảng từ vựng sáng hộp bao trên ảnh và ngược lại; cho phép người dùng hiệu chỉnh nhãn để lưu vector nhúng vào `few_shot_cache.json`, đạt độ tin cậy **99%** ở các lần quét sau.

### 3. Lộ trình CEFR A1–C2 & Trung tâm Khảo thí
- **Bản đồ Lộ trình Học thuật (`/roadmap`):** Chuẩn hóa 6 bậc **A1 → C2**, mỗi chặng (Milestone) gồm bài học ngắn (Micro-lesson), luyện tập chuyên đề, bài thi vượt ải và luồng ôn tập khắc phục (Remediation) khi chưa đạt.
- **Trung tâm Khảo thí CEFR (`/test`):** Tách biệt rõ ràng **Thi xếp lớp (`/test/placement`)**, **Thi phân Band (`/test/bands`)**, **Phòng thi Độc lập chống gian lận (`/test/room`)** và **Lịch sử Khảo thí (`/test/history`)**, có giới hạn lượt thi hàng ngày & vé thi.

### 4. Gamification Cuốn hút & Giữ chân Người học
- **Game Nhập vai Text-RPG (`/story`):** Học tiếng Anh qua cốt truyện phiêu lưu; mỗi câu tiếng Anh người chơi gõ trực tiếp trở thành hành động chiến đấu, kết hợp điểm ngữ pháp AI với xúc xắc **D20** để quyết định đòn đánh chí mạng hay mất HP.
- **Đấu trường Phản xạ & Gacha (`/arena`):** Chơi trò xáo từ (*Sentence Scramble*), ghép cú pháp (*Syntax*) tích lũy Xu vàng (Coins) để quay thẻ bài từ vựng 4 phẩm cấp theo CEFR (**Common A1/A2 — 55%**, **Rare B1 — 25%**, **Epic B2 — 15%**, **Legendary C1/C2 — 5%**).
- **Nông trại Tri thức — Vocab Farm (`/farm`):** Hệ thống trồng cây, mở khóa ô đất, tương tác vật nuôi, tưới nước bằng **Smart SRS Quiz** và thu hoạch phần thưởng.
- **Hệ sinh thái Tương tác Đầy đủ:** Trung tâm Nhiệm vụ (`/quests`), Cửa hàng Vật phẩm & Trang bị Cosmetic (`/shop`), Bảng Xếp hạng Đa chiều (`/leaderboard`), Hồ sơ & Biểu đồ Radar Năng lực (`/profile`), cùng Bảng điều khiển Quản trị (`/admin`).

---

## 🏗️ Kiến trúc Hệ thống (System Architecture)

### Kiến trúc Tổng thể Multi-Brain Hybrid AI

```mermaid
flowchart TB
    subgraph CLIENT["TẦNG GIAO DIỆN (Bento Grid Dark Glassmorphism + Canvas + Web Speech)"]
        UI["Web App: Dashboard | Learn | Speaking | Vision Arena | Text-RPG | Arena | Farm | Roadmap | Exam"]
    end

    subgraph FLASK["TẦNG ĐIỀU PHỐI BACKEND (Flask MVC + Waitress 16-Thread WSGI)"]
        CTRL["8 Blueprints: auth | ai | game | farm | roadmap | leaderboard | vision | admin"]
        AGENT["Master G Pedagogical Agent (BDI Loop)"]
        GATE{"Uncertainty Gate\n(Conf >= 0.55?)"}
    end

    subgraph LOCAL_AI["TẦNG TRÍ TUỆ CỤC BỘ (100% OFFLINE CPU)"]
        B1["1. GEC Engine\nDistilBERT INT8 (18.5ms)"]
        B2["2. Intent NLU\nTF-IDF + MLP (1.2ms)"]
        B3["3. Smart SRS\nEbbinghaus TRF (0.4ms)"]
        B4["4. CEFR Classifier\nOxford 5000 + Zipf (0.01ms)"]
        B5["5. Recommender\nCosine Vector Space (3.5ms)"]
        B6["6. NER Engine\nRule-based DFA (0.2ms)"]
        VISION["Vision Arena 3.0\nYOLOv8n + OWL-ViT + Few-Shot"]
        CRIT["Local Critique Synthesizer\n& Autonomous Miner"]
    end

    subgraph CLOUD_AI["TẦNG ĐÁM MÂY DỰ PHÒNG (CLOUD GENAI)"]
        RING["Ring-Buffer Multi-Key Manager\n(0.05ms Auto-Failover HTTP 429)"]
        GEMINI["Google Gemini (SSE Streaming\n+ Sliding Window Compression)"]
    end

    subgraph STORAGE["TẦNG DỮ LIỆU"]
        MYSQL[("MySQL 8.0\n(21 Bảng SQLAlchemy)")]
        CACHE[("Local Weights & Vector Caches\n(.pt / .pkl / .npz / JSON)")]
    end

    UI <--> CTRL
    CTRL <--> AGENT
    CTRL --> GATE
    GATE -- "83.3% Tự tin (Local)" --> B1
    GATE -- "16.7% Bất định / Sáng tạo RPG" --> RING
    RING <--> GEMINI
    AGENT --> B1 & B2 & B3 & B4 & B5 & B6 & CRIT
    CTRL --> VISION
    CTRL <--> MYSQL
    LOCAL_AI <--> CACHE
```

---

## 🧠 Hệ thống Đa Bộ Não AI & Thuật toán Lõi

### Tổng hợp 6 Bộ não Local AI

| Bộ não | File triển khai | Nhiệm vụ chính | Thuật toán lõi | Độ trễ CPU | Chế độ Offline |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **1. GEC Engine** | `app/ml_models/gec_engine.py` | Chấm điểm ngữ pháp câu tự do (0–10) & tính độ bất định | DistilBERT Dynamic **INT8** + Symbolic Grammar + Fragment Filter | **18.5 ms** | ✅ 100% |
| **2. Intent NLU** | `app/ml_models/intent_classifier.py` | Phân loại 4 ý định chat (`ask_vocab`, `ask_grammar`, `story_action`, `general_chat`) | TF-IDF (1–2 gram) + MLP (`100 → 50 → 4`, ReLU) | **1.2 ms** | ✅ 100% |
| **3. Smart SRS** | `app/ml_models/srs_predictor.py` | Dự báo điểm rơi lãng quên & tự học lại lịch ôn tập | Đường cong Ebbinghaus phi tuyến + **Trust Region Reflective (TRF)** | **0.4 ms** | ✅ 100% |
| **4. CEFR Classifier** | `app/ml_models/vocab_classifier.py` | Gán cấp độ A1–C2 cho mọi từ vựng (kể cả từ lóng/từ mới) | Tầng 1: Oxford 5000 Hash $O(1)$ · Tầng 2: Định luật tần suất **Zipf** | **0.01 ms** | ✅ 100% |
| **5. Recommender** | `app/ml_models/recommender.py` | Gợi ý Top-K từ vựng mới theo chùm liên tưởng ngữ nghĩa | Không gian vector nội dung + **Cosine Similarity** | **3.5 ms** | ✅ 100% |
| **6. NER Engine** | `app/ml_models/ner_engine.py` | Trích xuất thực thể từ vựng / cấu trúc ngữ pháp mục tiêu | Máy trạng thái hữu hạn theo luật (**DFA NER**) | **0.2 ms** | ✅ 100% |

### Điểm nhấn Kỹ thuật & Toán học

1. **Lượng tử hóa Động INT8 (`Dynamic INT8 Quantization`):**
   - Nén mô hình `DistilBERT` huấn luyện trên tập **CoLA (GLUE Benchmark — 8.551 câu)** từ FP32 (`255.4 MB`, `134.6 ms`) xuống INT8 (`132.3 MB`, `18.5 ms`), tăng tốc **7.27 lần** trong khi độ chính xác gần như bảo toàn (`82.7% → 82.4%`).
2. **Cổng Bất định (`Uncertainty Gate`):**
   - Tính xác suất phân loại $\text{Confidence} = \max(P_{\text{sai}}, P_{\text{đúng}})$. Với ngưỡng $\tau = 0.55$, các câu rõ ràng được chấm và sinh nhận xét ngay tại máy; các câu dài phức hợp hoặc ngoài phân phối (OOD) được chuyển sang Gemini qua SSE.
3. **Smart SRS Thích ứng & Tự hiệu chỉnh (`scipy.optimize.curve_fit` - TRF):**
   $$\Delta t_{\text{next}} = \theta_0 + \left(\Delta t_{\text{prev}} \times \theta_1\right) \cdot \exp\left(-\theta_2 \cdot \text{fail\_count} - 0.1 \cdot \text{response\_time}\right)$$
   - Chặn biên an toàn `[30 phút, 180 ngày]` và tự động tối ưu lại bộ tham số $(\theta_0, \theta_1, \theta_2)$ khi người học tích lũy đủ mẫu.
4. **Phân cấp CEFR 2 Tầng theo Định luật Zipf:**
   $$z(w) = \log_{10}(P(w)) + 9$$
   - Tra nhanh bảng băm **Oxford 5000** trong $O(1)$; với từ ngoài từ điển, suy luận trực tiếp bằng `wordfreq` ($z \ge 5.5 \to \text{A2}$, $4.0 \le z < 5.5 \to \text{B2}$, $z < 4.0 \to \text{C1/C2}$).
5. **Tối ưu Cloud LLM (Ring-Buffer & Sliding Window):**
   - **Ring-Buffer Multi-Key Rotation** (`app/utils/gemini_helper.py`): Tự động nạp tất cả `GEMINI_API_KEY_*` trong `.env` và chuyển mạch trong `0.05 ms` khi gặp lỗi HTTP 429 Quota.
   - **Sliding Window Context Compression:** Tự động tóm tắt lịch sử hội thoại Text-RPG sau mỗi 3 lượt, cắt giảm **65%** lượng token ngữ cảnh.

---

## 👁️ Phân hệ Thị giác Máy tính — Vision Arena 3.0

Chi tiết thuật toán và công thức đầy đủ được lưu tại [docs/vision.md](docs/vision.md).

**Vision Arena 3.0** giải quyết triệt để điểm yếu "mù nhãn tĩnh" của các mô hình zero-shot thuần túy bằng **Kiến trúc Thị giác Kép Phân tầng (Cascaded Dual-Head Vision Pipeline)**:

```mermaid
flowchart LR
    A["Camera / Upload\n+ Frame Delta Check\n(MAE < 0.06 -> Cache 3.5ms)"] --> B["Adaptive Preprocessor\n(Scale 640px + CLAHE\n+ Unsharp Mask)"]
    B --> C["YOLOv8n Direct Reflex\n(30-45ms CPU · 80 lớp COCO)"]
    C -- "Phát hiện vật thể chính" --> D["Anatomy Steering\n(OBJECT_PARTS_TAXONOMY)"]
    C -- "Ảnh lạ ngoài COCO" --> E["Dense Patch Retrieval\n(5.957 từ Oxford/Taxonomy)"]
    D & E --> F["OWL-ViT Grounding\n+ Reticle Super-Resolution"]
    F --> G["Hierarchical NMS Exemption\n+ Part-Hierarchy Filter\n+ Few-Shot Cache"]
    G --> H["Enrichment: IPA + VN Phonetic\n+ CEFR + Split-View UI"]
```

- **Phản xạ trực tiếp YOLOv8n (`app/ml_models/yolo_engine.py`):** Nhận diện 80 lớp đồ vật đời sống trong **30–45 ms** với độ tin cậy **80%–95%** mà không cần mớm từ khóa, tự động chuẩn hóa nhãn sang tiếng Anh học thuật (`cell phone → phone`, `couch → sofa`).
- **Điều hướng Giải phẫu Vi mô (`app/ml_models/vision_taxonomy.py`):** Kích hoạt danh mục bộ phận con theo vật thể chủ đạo và mở rộng prompt đa dạng thức (*Prompt Ensembling*).
- **Two-Stage Dense Patch Retrieval (`app/ml_models/vision_adaptation.py`):** Tự động đối sánh vector ảnh với ma trận nhúng văn bản **5.957 từ vựng** cho các vật thể đặc thù ngoài COCO (ví dụ: trái cây nhiệt đới, nấm, đồ dùng chuyên biệt).
- **Miễn trừ NMS cho Bộ phận Con & Lọc Phân cấp:** Bảo toàn 100% nhãn bộ phận con nằm lồng trong vật thể mẹ (như `blade`, `handle` bên trong `scissors`) đồng thời triệt tiêu nhiễu đoán nhầm.
- **Tiết kiệm CPU thông minh:** Frame Delta Check (MAE < 0.06 trong 2.5s) tái sử dụng cache trong **3.5 ms**, giảm tải CPU từ ~95% xuống **15%–25%** khi bật camera liên tục.

---

## 🛠️ Ngăn xếp Công nghệ (Tech Stack)

| Tầng hệ thống | Công nghệ & Thư viện sử dụng |
| :--- | :--- |
| **Frontend** | HTML5, CSS3 (Bento Grid, Dark Glassmorphism), Vanilla ES6 JavaScript, HTML5 Canvas Overlay, Web Speech API |
| **Backend & WSGI** | Python 3.10+, Flask 3.1.3 (MVC Blueprints), Flask-SQLAlchemy 3.1.1, Waitress WSGI (16 threads), Server-Sent Events (SSE) |
| **Local NLP & ML** | PyTorch (`torch`), Hugging Face `transformers` (`DistilBERT INT8`), `scikit-learn` (TF-IDF + MLP), `scipy` (TRF `curve_fit`), `language_tool_python`, `wordfreq`, `joblib`, `numpy`, `pandas` |
| **Computer Vision** | Ultralytics **YOLOv8n** (`yolov8n.pt`), **OWL-ViT** (`google/owlvit-base-patch32`), OpenCV / PIL (CLAHE, Laplacian Blur, Unsharp Masking), Few-Shot Vector Cache |
| **Speech & Phonetics** | `SpeechRecognition`, `pydub`, Automatic English IPA & Vietnamese Phonetic Alignment Engines |
| **Cloud GenAI** | Google GenAI SDK (`google-genai`), Gemini Flash với Multi-Key Rotation |
| **Cơ sở dữ liệu** | MySQL 8.0 (`PyMySQL` + `SQLAlchemy 2.0`, connection pooling `pool_size=10`, `max_overflow=20`) |

---

## 📁 Cấu trúc Thư mục

```text
TAP/
├── app/
│   ├── __init__.py                    # App Factory, cấu hình MySQL, Web Routes & đăng ký Blueprints
│   ├── controllers/                   # 8 Flask Blueprints (MVC Controllers)
│   │   ├── admin_controller.py        # Quản trị Users, Vocab, Grammar, Topics, Shop, Quests (/api/admin)
│   │   ├── ai_controller.py           # Chấm ngữ pháp, Guide, Hint, Story Init, Master G Agent (/api/ai)
│   │   ├── auth_controller.py         # Đăng ký/Đăng nhập, Hồ sơ & Radar năng lực (/api/auth)
│   │   ├── farm_controller.py         # Nông trại từ vựng & SRS Watering (/api/game/farm)
│   │   ├── game_controller.py         # Arena, Scramble, Syntax, Speaking, Exam, Shop, Quests (/api/game)
│   │   ├── leaderboard_controller.py  # Bảng xếp hạng đa chiều (/api/leaderboard)
│   │   ├── roadmap_controller.py      # Lộ trình CEFR A1-C2, Milestone Exam, Remediation (/api/roadmap)
│   │   └── vision_controller.py       # Vision Arena UI & API quét/hiệu chỉnh thị giác (/vision-arena, /api/vision/*)
│   ├── ml_models/                     # Toàn bộ các Bộ não AI Cục bộ & Kho Tri thức
│   │   ├── gec_engine.py              # Bộ não 1: DistilBERT INT8 Grammar Error Checking
│   │   ├── intent_classifier.py       # Bộ não 2: TF-IDF + MLP Intent NLU (+ train_intent.py)
│   │   ├── srs_predictor.py           # Bộ não 3: Smart SRS Ebbinghaus + TRF (+ retrain_srs.py)
│   │   ├── vocab_classifier.py        # Bộ não 4: Oxford 5000 + Zipf CEFR Classifier
│   │   ├── recommender.py             # Bộ não 5: Content-Based Cosine Recommender
│   │   ├── ner_engine.py              # Bộ não 6: Rule-based DFA Entity Extractor
│   │   ├── yolo_engine.py             # Vision Reflex: YOLOv8n + COCO Pedagogical Mapping
│   │   ├── owl_vit_engine.py          # Vision Grounding: OWL-ViT + Reticle + Hierarchical NMS
│   │   ├── vision_taxonomy.py         # Cây phân cấp giải phẫu vi mô (OBJECT_PARTS_TAXONOMY)
│   │   ├── vision_adaptation.py       # Two-Stage Dense Patch Retrieval (5.957 từ) & Few-Shot Cache
│   │   ├── critique_synthesizer.py    # Tổng hợp nhận xét sư phạm Offline theo cấp độ CEFR
│   │   ├── autonomous_miner.py        # Khai phá bài tập & Collocation PMI tự động
│   │   ├── exam_engine.py             # Động cơ sinh đề & chấm thi CEFR
│   │   ├── scramble_engine.py         # Động cơ xáo trộn câu & kiểm định cú pháp
│   │   ├── semantic_intent_parser.py  # Phân tích ngữ nghĩa ý định mở rộng
│   │   ├── english_phonetics.py       # Automatic English IPA Alignment Engine
│   │   ├── vietnamese_phonetics.py    # Phiên âm bồi tiếng Việt trực quan
│   │   ├── oxford_5000.json           # Kho 5.000 từ vựng chuẩn Oxford CEFR
│   │   ├── taxonomy_forest_5000.json  # Rừng phân loại thị giác 5.000+ khái niệm
│   │   └── saved_models/              # Trọng số local (gitignored: gec_transformer, owlvit, .npz, .pt)
│   ├── models/                        # 21 SQLAlchemy ORM Models (MySQL)
│   ├── utils/                         # Tiện ích lõi: Master G Agent, Gemini Key Manager, Hint, Level, Quiz
│   └── views/
│       ├── templates/                 # 22 Jinja2 HTML Templates (dashboard, vision_arena, story, farm, ...)
│       └── static/                    # CSS, JS (main.js, speech_helper.js, vision_arena.js), Assets & Uploads
├── data/
│   └── user_feedback/                 # Few-shot vector cache (few_shot_cache.json) & dữ liệu hiệu chỉnh
├── docs/
│   ├── vision.md                      # Tài liệu kiến trúc & thuật toán chi tiết Vision Arena 3.0
│   └── ke_hoach_pt.md                 # Kế hoạch phát triển phân hệ
├── auto_miner.py                      # Tiến trình khai phá dữ liệu/bài tập tự động
├── clean_data.py                      # Công cụ làm sạch & chuẩn hóa dữ liệu
├── seed_data.py                       # Script khởi tạo dữ liệu mẫu & tài khoản Admin/Player
├── run.py                             # Điểm khởi chạy Production Server (Waitress WSGI 16 threads)
├── requirements.txt                   # Danh sách thư viện Python
├── test_db.py                         # Kiểm thử kết nối MySQL & ORM
├── test_api.py                        # Kiểm thử API endpoints
├── test_autonomous_ai.py              # Kiểm thử các bộ não AI tự hành & Master G
├── test_vision_pipeline.py            # Kiểm thử pipeline Vision Arena (YOLOv8 + OWL-ViT)
└── test_part14_vision_adaptation.py   # Kiểm thử Dense Retrieval & Vision Adaptation
```

---

## 🗄️ Thiết kế Cơ sở Dữ liệu

Cơ sở dữ liệu **MySQL 8.0** gồm **21 bảng** được tự động khởi tạo qua `db.create_all()` trong `app/__init__.py`:

| Phân nhóm | Các bảng (Tables) | Vai trò chính |
| :--- | :--- | :--- |
| **Người dùng & Hồ sơ** | `users`, `notifications`, `achievements`, `user_achievements` | Tài khoản, phân quyền (`user`/`admin`), cấp độ, xu vàng, thành tựu, thông báo |
| **Từ vựng & Ngữ pháp** | `vocabularies`, `user_vocabularies`, `grammars`, `user_grammars` | Kho từ vựng CEFR, lịch sử phản xạ SRS (`fail_count`, `avg_response_time`, `next_review_time`), tiến độ ngữ pháp |
| **Lộ trình & Khảo thí** | `roadmap_milestones`, `user_milestone_progress`, `test_logs` | Bản đồ học thuật A1–C2, tiến độ vượt ải, nhật ký bài thi & nhãn xử lý (`local`/`cloud`) |
| **Text-RPG & Vision** | `story_topics`, `story_sessions`, `vision_detection_logs` | Chủ đề & phiên chơi nhập vai RPG (HP, tóm tắt ngữ cảnh), nhật ký quét thị giác |
| **Gamification & Shop** | `quests`, `user_quest_progress`, `daily_quests`, `cosmetic_items`, `user_cosmetics` | Hệ thống nhiệm vụ, điểm danh/nhiệm vụ ngày, cửa hàng & kho trang bị cosmetic |
| **Vocab Farm** | `farm_crops`, `farm_plots`, `farm_inventory` | Danh mục cây trồng, trạng thái ô đất nông trại, túi đồ hạt giống & vật phẩm |

---

## 🌐 Hệ thống Giao diện & REST API

### Các trang Giao diện Web chính

| Đường dẫn | Phân hệ | Mô tả |
| :--- | :--- | :--- |
| `/` | **Landing Page** | Giới thiệu tổng quan hệ sinh thái TAP |
| `/auth` | **Auth Portal** | Đăng nhập / Đăng ký tài khoản |
| `/dashboard` | **Dashboard Hub** | Tổng hành dinh Bento Grid quản lý mọi chức năng |
| `/learn` | **Learn Studio** | Học từ vựng & ngữ pháp cá nhân hóa theo CEFR |
| `/speaking` | **AI Speaking Studio** | Luyện nói, ghi âm và chấm phát âm AI kèm IPA |
| `/vision-arena` | **Vision Arena 3.0** | Quét camera/ảnh trực quan 100% Offline, giải phẫu vi mô |
| `/story` | **Text-RPG** | Game nhập vai phiêu lưu luyện viết câu ngữ cảnh |
| `/arena` | **Reaction Arena & Gacha** | Đấu trường xáo từ, ghép cú pháp & mở thẻ bài Gacha |
| `/roadmap` | **CEFR Roadmap** | Bản đồ lộ trình A1 → C2 theo từng Milestone |
| `/test`, `/test/placement`, `/test/bands`, `/test/room`, `/test/history` | **Exam Center** | Trung tâm khảo thí xếp lớp, phân band & phòng thi độc lập |
| `/farm` | **Vocab Farm** | Nông trại tri thức kết hợp tưới nước bằng SRS Quiz |
| `/quests`, `/shop`, `/leaderboard`, `/profile`, `/guide`, `/admin` | **Ecosystem & Admin** | Nhiệm vụ, Cửa hàng, Bảng xếp hạng, Hồ sơ Radar, Cẩm nang, Quản trị |

### Nhóm REST API Blueprints

| Prefix | Blueprint | Một số Endpoint tiêu biểu |
| :--- | :--- | :--- |
| `/api/auth` | `auth_bp` | `POST /register`, `POST /login`, `GET /user/me`, `GET /profile/stats`, `GET /profile/competency_radar` |
| `/api/ai` | `ai_bp` | `POST /evaluate`, `POST /guide`, `POST /grammar_guide`, `POST /hint`, `POST /story/init`, `POST /agent/diagnose`, `POST /agent/ask`, `POST /agent/session/start`, `POST /agent/session/submit` |
| `/api/vision` | `vision_bp` | `POST /api/vision/scan`, `POST /api/vision/micro-focus`, `POST /api/vision/expand-object-vocabulary`, `POST /api/vision/save-vocab`, `POST /api/vision/user-correction`, `GET /api/vision/lookup-phonetic` |
| `/api/game` | `game_bp` | `GET /vocabularies`, `GET /recommend`, `POST /speaking/evaluate_audio`, `POST /scramble/generate`, `POST /syntax/generate`, `POST /exam/mock/generate`, `POST /exam/mock/submit`, `GET /quests/all`, `GET /cosmetics` |
| `/api/game/farm` | `farm_bp` | `GET /state`, `GET /crops`, `POST /plant`, `POST /water`, `GET /srs-quiz`, `POST /srs-water`, `POST /harvest`, `POST /unlock-plot` |
| `/api/roadmap` | `roadmap_bp` | `GET /current`, `POST /set_target`, `GET /milestone/<id>/micro_lesson`, `GET /milestone/<id>/exam`, `POST /milestone/<id>/submit_exam`, `POST /milestone/<id>/remediation/start` |
| `/api/leaderboard` | `leaderboard_bp` | `GET /`, `GET /categories` |
| `/api/admin` | `admin_bp` | `GET /stats`, CRUD `/users`, `/vocabulary`, `/grammars`, `/topics`, `/shop/items`, `/quests` |

---

## ⚙️ Hướng dẫn Cài đặt & Khởi chạy

### 1. Yêu cầu hệ thống
- **Python:** 3.10 trở lên (khuyến nghị 3.11 / 3.12).
- **Database:** MySQL Server 8.0+.
- **Phần cứng:** CPU phổ thông (không bắt buộc GPU); khuyến nghị RAM tối thiểu 4 GB (trọn hệ thống + Vision Arena chạy êm dưới mức CPU tiêu chuẩn).
- **Java (tùy chọn):** Khuyến nghị cài JRE/JDK nếu dùng chế độ kiểm lỗi cục bộ `language_tool_python`.

### 2. Clone dự án & tạo môi trường ảo

```bash
git clone https://github.com/NguyenThanh272805BA/TAP.git
cd TAP

# Tạo và kích hoạt Virtual Environment
python -m venv .venv
```

- **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
- **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Cài đặt thư viện phụ thuộc

```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install waitress ultralytics opencv-python pillow
```

> **Lưu ý:** Nếu `requirements.txt` có lỗi dính dòng cuối giữa `scikit-learn` và `ultralytics`, hãy tách chúng thành hai dòng riêng hoặc chạy lệnh cài bổ sung `ultralytics` như trên.

### 4. Tạo Database & cấu hình biến môi trường (`.env`)

1. Tạo cơ sở dữ liệu trống trong MySQL:
   ```sql
   CREATE DATABASE tap_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

2. Tạo tệp `.env` ở thư mục gốc của dự án (file `.env` đã được đưa vào `.gitignore` để bảo mật):
   ```env
   # Kết nối cơ sở dữ liệu MySQL
   DB_HOST=127.0.0.1
   DB_USER=root
   DB_PASSWORD=your_mysql_password
   DB_NAME=tap_db

   # Khóa bảo mật phiên đăng nhập Flask
   SECRET_KEY=replace_with_a_strong_random_secret

   # Google Gemini API Keys (hỗ trợ xoay vòng đa khóa tự động chống lỗi 429)
   # Có thể khai báo GEMINI_API_KEY_1, GEMINI_API_KEY_2, ... hoặc bỏ trống nếu chỉ chạy 100% Offline
   GEMINI_API_KEY_1=your_gemini_api_key_1
   GEMINI_API_KEY_2=your_gemini_api_key_2
   ```

### 5. Chuẩn bị Trọng số Mô hình AI Cục bộ

Vì dung lượng lớn, các file trọng số mô hình (`.pt`, `.safetensors`, thư mục `app/ml_models/saved_models/`) không được đẩy trực tiếp lên Git:
- **YOLOv8n (`yolov8n.pt`):** Tự động tải về từ Ultralytics ở lần chạy Vision Arena đầu tiên (~6.2 MB).
- **OWL-ViT (`google/owlvit-base-patch32`):** Có thể tải từ Hugging Face về `app/ml_models/saved_models/owlvit/` (hoặc hệ thống sẽ tự nạp từ cache Hugging Face).
- **DistilBERT GEC INT8 (`app/ml_models/saved_models/gec_transformer/`):** Đặt checkpoint đã huấn luyện & lượng tử hóa INT8 vào thư mục này; nếu chưa có, engine hỗ trợ cơ chế fallback cục bộ.
- **Intent MLP & Smart SRS (`intent_model.pkl`, `srs_model.pkl`):** Đã sẵn sàng trong `app/ml_models/` hoặc có thể huấn luyện lại bằng:
  ```bash
  python app/ml_models/train_intent.py
  python app/ml_models/retrain_srs.py
  ```

### 6. Khởi tạo dữ liệu mẫu (Seed Data)

```bash
python seed_data.py
```

Script tự động tạo toàn bộ bảng MySQL (nếu chưa có) và nạp dữ liệu khởi đầu cùng tài khoản mẫu:
- **Admin:** `admin` / `123456`
- **Players mẫu:** `player_one`, `noob_master`, `cyber_ninja` (mật khẩu `123456`)

### 7. Khởi chạy Ứng dụng

```bash
python run.py
```

Máy chủ chạy bằng **Waitress WSGI đa luồng (16 threads)** giúp chống nghẽn truy vấn đồng thời. Truy cập ứng dụng tại:
- 👉 **http://127.0.0.1:5000**

---

## 🧪 Kiểm thử & Đối chuẩn Hiệu năng (Benchmarks)

### Chạy bộ kiểm thử tích hợp

```bash
# Kiểm tra kết nối cơ sở dữ liệu
python test_db.py

# Kiểm tra các API cốt lõi
python test_api.py

# Kiểm tra hệ thống AI tự hành & Master G Agent
python test_autonomous_ai.py

# Kiểm tra pipeline Vision Arena 3.0 (YOLOv8 + OWL-ViT)
python test_vision_pipeline.py

# Kiểm tra Dense Patch Retrieval & Vision Adaptation
python test_part14_vision_adaptation.py
```

### Kết quả Đối chuẩn Thực nghiệm

#### 1. Đối chuẩn Lượng tử hóa DistilBERT (FP32 vs INT8 trên CPU)

| Chỉ số | DistilBERT FP32 (Gốc) | DistilBERT INT8 (TAP) | Cải thiện |
| :--- | :---: | :---: | :---: |
| **Dung lượng đĩa** | 255.4 MB | **132.3 MB** | Giảm **48.2%** |
| **Tiêu thụ RAM** | 412 MB | **198 MB** | Giảm **51.9%** |
| **Độ trễ suy luận CPU** | 134.6 ms | **18.5 ms** | Nhanh gấp **7.27x** |
| **Accuracy (CoLA Benchmark)** | 82.7% | **82.4%** | Bảo toàn **~99.6%** |

#### 2. So sánh Độ trễ: Thuần Cloud LLM vs Hybrid AI (TAP)

| Tác vụ | Thuần Cloud LLM | TAP Hybrid AI | Tăng tốc |
| :--- | :---: | :---: | :---: |
| **Chấm điểm ngữ pháp câu** | 2.100 – 3.800 ms | **18.5 ms** | **~150x** |
| **Phân loại ý định chat** | 1.200 – 1.800 ms | **1.2 ms** | **~1.200x** |
| **Gán cấp độ từ vựng CEFR** | 800 – 1.500 ms | **0.01 ms** | **Tức thời** |
| **Dự báo chu kỳ ôn tập SRS** | Không nội suy | **0.4 ms** | **Tức thời** |

#### 3. Chỉ số Độ chính xác & Kháng lỗi

- **GEC DistilBERT INT8:** Accuracy **82.38%**, F1-Score **0.811** (CoLA).
- **Intent Classifier (MLP):** Macro F1 **0.988** (đạt **100%** trên tập kiểm thử độc lập 50 mẫu).
- **Smart SRS (Ebbinghaus TRF):** Sai số tuyệt đối trung bình **MAE = 1.84 giờ**.
- **CEFR Zipf Classifier:** Tương quan Spearman **$\rho = 0.842$** so với Cambridge EVP.
- **Content Recommender:** **Hit Rate @ 5 = 78.6%**.
- **Thử thách Rút dây mạng (Offline Test):** **15/15** luồng học tập cốt lõi hoạt động **100%** không lỗi mạng.
- **Vision Arena 3.0 vs v2:** Độ tin cậy vật thể đời sống tăng từ `12%–25%` lên **`80%–95%`**, tải CPU quét liên tục giảm xuống **`15%–25%`**, bảo toàn **100%** bộ phận vi mô nhờ Cross-Class NMS Exemption.

---

## 🗺️ Định hướng Phát triển

- [ ] Tích hợp mô hình **Seq2Seq GEC cục bộ** (như `Flan-T5-small` lượng tử hóa) để tự động viết lại câu sửa hoàn chỉnh ngay trên CPU mà không cần gọi Cloud.
- [ ] Nâng cấp mô hình trí nhớ Smart SRS lên chuẩn **FSRS (Free Spaced Repetition Scheduler)** với 3 biến trạng thái nhận thức (Stability, Difficulty, Retrievability).
- [ ] Tích hợp **Local Speech AI (Whisper quantized)** để chấm điểm phát âm chi tiết tới từng âm vị (Phoneme-level Pronunciation Scoring) hoàn toàn ngoại tuyến.
- [ ] Mở rộng bộ lọc và dữ liệu Fine-tuning LoRA cho **Vision Arena** với các miền từ vựng chuyên ngành (Y khoa, Kỹ thuật, Ẩm thực Việt Nam).

---

## 👤 Tác giả & Tài liệu Liên quan

- **Tác giả:** Nguyễn Kim Thành ([@NguyenThanh272805BA](https://github.com/NguyenThanh272805BA))
- **Tài liệu Kỹ thuật Vision Arena 3.0:** [docs/vision.md](docs/vision.md)
- **Kế hoạch Phát triển:** [docs/ke_hoach_pt.md](docs/ke_hoach_pt.md)

---

<div align="center">
  <i>Được xây dựng với tâm huyết nhằm phổ cập công nghệ EdTech AI tốc độ cao, chi phí thấp và hoàn toàn tự chủ ngoại tuyến.</i>
</div>
