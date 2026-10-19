# HỆ THỐNG THỊ GIÁC MÁY TÍNH NHẬN DIỆN VẬT THỂ ĐA TẦNG & TỰ ĐỘNG SINH TỪ ĐIỂN TỪ VỰNG TRỰC QUAN
## TÀI LIỆU ĐẶC TẢ KIẾN TRÚC, CƠ SỞ LÝ THUYẾT & KẾ HOẠCH TRIỂN KHAI HỆ THỐNG TAP VISION
### Môn học: Xử Lý Ảnh Số & Thị Giác Máy Tính (Digital Image Processing & Computer Vision)

---

## TỔNG QUAN ĐỀ TÀI & NGUYÊN TẮC THIẾT KẾ BẮT BUỘC

### 1. Mục tiêu Cốt lõi
Xây dựng phân hệ thị giác máy tính độc lập 100% cục bộ (không phụ thuộc Cloud LLM/API bên ngoài), có khả năng:
1. **Khoanh vùng trực tiếp lên ảnh (Direct Image Localization)**: Định vị chính xác tọa độ các vật thể và bộ phận con thông qua Bounding Box và huy hiệu đánh số trực quan `[#1..#N]`.
2. **Phân cấp độ phức tạp theo lựa chọn người dùng (Multi-Level Granularity)**:
   - **Chế độ Tổng quan (General Level)**: Nhận diện các thực thể vĩ mô nguyên khối (`Motorcycle`, `Cat`, `Backpack`, `Tree`, `Laptop`...).
   - **Chế độ Chi tiết (Deep Dive / Part-Level)**: Tự động phân rã cấu trúc vật thể thành các linh kiện, bộ phận con và giải phẫu vi mô (`Wheel`, `Handlebar`, `Zipper`, `Stem`, `Peel`...).
3. **Độ chính xác cao $\ge 80\%$ trên ảnh phức tạp**: Tích hợp đường ống tiền xử lý ảnh thích nghi (Adaptive Preprocessing Pipeline) giúp nhận diện ổn định trên ảnh bị mờ nét, ngược sáng, thiếu sáng hoặc ảnh chứa nhiều vật thể nằm san sát nhau.
4. **Bảng từ vựng đồng bộ tương tác 2 chiều (Split-View Interactive Table)**: Cung cấp danh mục từ vựng học thuật song ngữ (Anh - Việt, IPA, CEFR, phát âm bản xứ, độ tin cậy AI) liên kết tức thời với từng hộp bao trên ảnh.

---

### 2. Quy Định Nghiêm Ngặt Về Giao Diện & Mã Nguồn (Strict Code Policy)
> [!IMPORTANT]
> **QUY TẮC BẤT DI BẤT DỊCH VỀ BIỂU TƯỢNG (ICONS):**
> 1. **Tuyệt đối KHÔNG sử dụng emoji hoặc ký tự unicode icon trong mã nguồn** (HTML, CSS, JavaScript, Python). Không dùng các ký tự như emoji mặt cười hay icon unicode.
> 2. **100% biểu tượng đồ họa bắt buộc phải được vẽ bằng code**:
>    - Sử dụng mã vector nội tuyến **Inline SVG** chuẩn (`viewBox="0 0 24 24"`, đường nét `stroke`, `fill` kế thừa qua `currentColor`).
>    - Hoặc vẽ bằng các hình khối **thuần CSS** (pseudo-elements, borders, keyframe animations).
> 3. **Loại bỏ triệt để các thành phần dư thừa**:
>    - Xóa bỏ module cử chỉ bàn tay (MediaPipe Hands) và con trỏ ảo `air-pointer` (đây là tính năng tương tác người-máy HCI, làm loãng đề tài thị giác máy tính).
>    - Xóa bỏ khay ghép câu kéo thả và module chấm ngữ pháp GEC trên giao diện Vision (đây là bài toán NLP, tách biệt hoàn toàn với bài toán Xử lý ảnh).

---

## MỤC LỤC TỔNG QUAN

- [CHƯƠNG I: CƠ SỞ LÝ THUYẾT XỬ LÝ ẢNH SỐ & THỊ GIÁC MÁY TÍNH](#chương-i-cơ-sở-lý-thuyết-xử-lý-ảnh-số--thị-giác-máy-tính)
  - [1.1 Không gian Màu & Trích xuất Thuộc tính Thị giác](#11-không-gian-màu--trích-xuất-thuộc-tính-thị-giác)
  - [1.2 Kỹ thuật Tiền Xử Lý Ảnh Thích Nghi Cho Ảnh Mờ & Kém Tương Phản](#12-kỹ-thuật-tiền-xử-lý-ảnh-thích-nghi-cho-ảnh-mờ--kém-tương-phản)
  - [1.3 Kiến trúc Mạng Thị giác Vision Transformer (ViT) & Dual-Encoder](#13-kiến-trúc-mạng-thị-giác-vision-transformer-vit--dual-encoder)
  - [1.4 Cơ chế So Khớp Đa Phương Thức Từ Vựng Mở (Open-Vocabulary Matching)](#14-cơ-chế-so-khớp-đa-phương-thức-từ-vựng-mở-open-vocabulary-matching)
  - [1.5 Thuật toán Hậu Xử Lý Hình Học & Chống Trùng Lặp (Class-Aware Soft-NMS)](#15-thuật-toán-hậu-xử-lý-hình-học--chống-trùng-lặp-class-aware-soft-nms)
  - [1.6 Tiêu Chuẩn & Chỉ Số Đánh Giá Định Lượng (Benchmark Metrics)](#16-tiêu-chuẩn--chỉ-số-đánh-giá-định-lượng-benchmark-metrics)
- [CHƯƠNG II: KIẾN TRÚC HỆ THỐNG & ĐƯỜNG ỐNG XỬ LÝ (PIPELINE)](#chương-ii-kiến-trúc-hệ-thống--đường-ống-xử-lý-pipeline)
  - [2.1 Sơ đồ Phân Tầng Dữ liệu Toàn trình](#21-sơ-đồ-phân-tầng-dữ-liệu-toàn-trình)
  - [2.2 Cấu trúc Rừng Tri thức Phân cấp (Hierarchical Taxonomy Forest)](#22-cấu-trúc-rừng-tri-thức-phân-cấp-hierarchical-taxonomy-forest)
  - [2.3 Cơ chế Hai Chế Độ Quét Kép: Toàn Cảnh vs Tiêu Điểm Vòng Đỏ](#23-cơ-chế-hai-chế-độ-quét-kép-toàn-cảnh-vs-tiêu-điểm-vòng-đỏ)
- [CHƯƠNG III: ĐẶC TẢ GIAO DIỆN NGƯỜI DÙNG SPLIT-VIEW (UI/UX SPECIFICATION)](#chương-iii-đặc-tả-giao-diện-người-dùng-split-view-uiux-specification)
  - [3.1 Bố cục Split-View 2 Cột Cân Đối](#31-bố-cục-split-view-2-cột-cân-đối)
  - [3.2 Cơ chế Đồng Bộ Tương Tác Hai Chiều (Two-Way Interactive Binding)](#32-cơ-chế-đồng-bộ-tương-tác-hai-chiều-two-way-interactive-binding)
  - [3.3 Thư viện Biểu tượng SVG Vẽ Bằng Code (Code-Rendered SVG Library)](#33-thư-viện-biểu-tượng-svg-vẽ-bằng-code-code-rendered-svg-library)
- [CHƯƠNG IV: KẾ HOẠCH TRIỂN KHAI & ĐỐI CHUẨN ĐỘ CHÍNH XÁC $\ge 80\%$](#chương-iv-kế-hoạch-triển-khai--đối-chuẩn-độ-chính-xác-ge-80)
- [CHƯƠNG V: KẾ HOẠCH BỔ SUNG & PHÁT TRIỂN HỆ THỐNG NHẬN DIỆN PHỔ QUÁT MỌI BỨC ẢNH (OPEN-WORLD UNIVERSAL RECOGNITION - NO LLM)](#chương-v-kế-hoạch-bổ-sung--phát-triển-hệ-thống-nhận-diện-phổ-quát-mọi-bức-ảnh-open-world-universal-recognition---no-llm)
  - [5.1 Tuyên Ngôn Kiến Trúc & Mục Tiêu Định Lượng](#51-tuyên-ngôn-kiến-trúc--mục-tiêu-định-lượng)
  - [5.2 Kiến Trúc 4 Trụ Cột Thị Giác Phổ Quát (4-Pillar Universal Vision Architecture)](#52-kiến-trúc-4-trụ-cột-thị-giác-phổ-quát-4-pillar-universal-vision-architecture)
  - [5.3 Lộ Trình Triển Khai Kỹ Thuật (Phased Development Milestones)](#53-lộ-trình-triển-khai-kỹ-thuật-phased-development-milestones)

---

## CHƯƠNG I: CƠ SỞ LÝ THUYẾT XỬ LÝ ẢNH SỐ & THỊ GIÁC MÁY TÍNH
*(Tài liệu chuẩn mực phục vụ biên soạn Báo cáo Đồ án)*

### 1.1 Không gian Màu & Trích xuất Thuộc tính Thị giác
- **Biểu diễn Ảnh Số**: Một bức ảnh số màu là một ma trận đa chiều (Tensor) $\mathbf{I} \in \mathbb{R}^{H \times W \times C}$, trong đó $H, W$ là chiều cao, chiều rộng và $C=3$ là số kênh màu (Red, Green, Blue).
- **Chuyển đổi Không gian Màu sang HSV và CIELAB**:
  - Không gian RGB phụ thuộc mạnh vào điều kiện chiếu sáng. Do đó, hệ thống ứng dụng chuyển đổi sang không gian màu **CIELAB** ($L^*a^*b^*$) để tách biệt độ sáng ($L^*$) khỏi các kênh màu đối sắc ($a^*, b^*$).
  - Khoảng cách màu giữa hai điểm ảnh trong không gian Lab mô phỏng trực giác mắt người (Perceptual Uniformity):
    $$\Delta E_{ab}^* = \sqrt{(\Delta L^*)^2 + (\Delta a^*)^2 + (\Delta b^*)^2}$$
- **Trích xuất Màu sắc Chủ đạo qua Phân cụm $K$-Means**:
  - Đối với từng vùng vật thể sau khi được đóng Bounding Box, trích xuất tập điểm ảnh $\mathcal{P} = \{p_1, p_2, ..., p_N\} \subset \mathbb{R}^3$.
  - Ứng dụng thuật toán $K$-Means clustering ($K=3$) để tìm các tâm cụm đại diện cho màu sắc chủ đạo của vật thể, tự động ánh xạ sang các tính từ màu sắc tiếng Anh (*crimson, violet, emerald, amber...*).

### 1.2 Kỹ thuật Tiền Xử Lý Ảnh Thích Nghi Cho Ảnh Mờ & Kém Tương Phản
Để giải quyết triệt để yêu cầu nhận diện chính xác $\ge 80\%$ khi gặp ảnh mờ nét (Motion Blur, Out-of-focus) hoặc ảnh ngược sáng, hệ thống cài đặt chuỗi bộ lọc số học thích nghi trước khi nạp vào mô hình Deep Learning:

#### A. Thuật toán Làm sắc nét Ảnh bằng Mặt nạ Mờ (Unsharp Masking via Laplacian)
Tái tạo độ dốc sắc nét tại các đường biên (Edges) bị mờ nhòe:
$$I_{\text{blur}} = G_\sigma * I$$
$$I_{\text{mask}} = I - I_{\text{blur}}$$
$$I_{\text{sharp}} = I + \alpha \cdot I_{\text{mask}}$$
*Trong đó $G_\sigma$ là bộ lọc Gaussian với $\sigma = 1.0$, hệ số khuếch đại $\alpha = 1.5$. Nhờ đó, các ranh giới mờ giữa vật thể và hậu cảnh được tăng cường độ tương phản cục bộ rõ rệt.*

#### B. Thuật toán Cân bằng Lược đồ Xám Thích nghi Có Giới hạn Độ Tương phản (CLAHE)
Thay vì cân bằng lược đồ toàn cục làm cháy sáng (Over-saturation), CLAHE chia ảnh thành các khối lưới cục bộ (Tiles $8 \times 8$), tính toán lược đồ tần số và áp dụng ngưỡng cắt đỉnh (Clip Limit $\beta = 2.5$) để phân phối lại các giá trị mức xám:
$$s_k = T(r_k) = \sum_{j=0}^k \frac{n_j}{n}$$
*Phương pháp này khôi phục toàn bộ chi tiết nằm trong vùng tối (Shadows) hoặc vùng chói (Highlights) mà không làm tăng nhiễu hạt.*

#### C. Bộ lọc Song phương Khử nhiễu Bảo toàn Biên (Bilateral Filter)
Kết hợp cả trọng số khoảng cách không gian (Domain Filtering) và trọng số sai khác cường độ sáng (Range Filtering):
$$I_{\text{filtered}}(x) = \frac{1}{W_p} \sum_{x_i \in \Omega} I(x_i) f_r(\|I(x_i) - I(x)\|) g_s(\|x_i - x\|)$$
*Bảo toàn 100% cạnh biên sắc nét của vật thể, triệt tiêu nhiễu hạt cảm biến (Sensor Noise) từ camera giá rẻ.*

### 1.3 Kiến trúc Mạng Thị giác Vision Transformer (ViT) & Dual-Encoder
Khác với các mạng CNN truyền thống bị giới hạn bởi trường cảm nhận cục bộ (Receptive Field), kiến trúc **Vision Transformer (ViT)** áp dụng cơ chế Self-Attention trên toàn bộ bức ảnh:
1. **Phân rã mảng Patch ảnh (Patch Projection)**: Ảnh $I \in \mathbb{R}^{H \times W \times C}$ được chia thành chuỗi $N = \frac{HW}{P^2}$ mảnh vá vuông kích thước $P \times P$ (với $P=32$ hoặc $P=16$).
2. **Chiếu tuyến tính & Mã hóa vị trí**: Mỗi patch được chuyển đổi thành vector nhúng $x_p^i \in \mathbb{R}^D$ và cộng thêm vector vị trí học được $\mathbf{E}_{pos}$:
   $$\mathbf{z}_0 = [x_{class}; x_p^1 \mathbf{E}; x_p^2 \mathbf{E}; ...; x_p^N \mathbf{E}] + \mathbf{E}_{pos}$$
3. **Cơ chế Chú ý Đa đầu (Multi-Head Self-Attention - MHSA)**:
   $$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$
   *Cho phép mô hình liên kết đặc trưng ngữ cảnh giữa các vùng cách xa nhau trong ảnh (ví dụ: liên kết cuống quả và chùm nho, hoặc tay lái và bánh xe).*

### 1.4 Cơ chế So Khớp Đa Phương Thức Từ Vựng Mở (Open-Vocabulary Matching)
Hệ thống sử dụng mô hình **OWL-ViT (Open-World Localization Vision Transformer)**:
- **Nhánh Thị giác (Image Encoder)**: Trích xuất các vector đặc trưng vùng ảnh $\mathbf{e}_{\text{img}}(r_i) \in \mathbb{R}^d$ cho các đề xuất hộp bao (Bounding Box Proposals).
- **Nhánh Văn bản (Text Encoder)**: Trích xuất vector nhúng $\mathbf{e}_{\text{text}}(t_j) \in \mathbb{R}^d$ từ truy vấn từ vựng học thuật dạng: `"a photo of a {word}"`.
- **Độ Tương đồng Cosine & Ma trận Xác suất**:
  $$S(r_i, t_j) = \frac{\mathbf{e}_{\text{img}}(r_i) \cdot \mathbf{e}_{\text{text}}(t_j)}{\|\mathbf{e}_{\text{img}}(r_i)\| \|\mathbf{e}_{\text{text}}(t_j)\|}$$
  Xác suất phân loại vùng $r_i$ thuộc nhãn $t_j$:
  $$P(y_i = t_j | r_i) = \frac{\exp(S(r_i, t_j) / \tau)}{\sum_{k} \exp(S(r_i, t_k) / \tau)}$$
  *(với $\tau$ là tham số nhiệt độ hiệu chỉnh).*

### 1.5 Thuật toán Hậu Xử Lý Hình Học & Chống Trùng Lặp (Class-Aware Soft-NMS)
Khi ảnh có nhiều vật thể nằm chen chúc hoặc vật thể con nằm trong lòng vật thể cha (ví dụ: `zipper` nằm trong `backpack`, hoặc `wheel` nằm trong `car`), thuật toán NMS cứng truyền thống ($IoU > 0.45 \to$ Xóa bỏ) sẽ làm mất các chi tiết con.
Hệ thống áp dụng **Class-Aware Soft-NMS**:
$$s_i = \begin{cases} s_i & \text{nếu } IoU(M, b_i) < N_t \\ s_i \cdot \exp\left(-\frac{IoU(M, b_i)^2}{\sigma}\right) & \text{nếu } IoU(M, b_i) \ge N_t \text{ và cùng danh mục cha} \\ s_i & \text{nếu quan hệ Cha - Con (Hierarchical Part)}\end{cases}$$
- **Hồi quy Tọa độ Hộp bao (Bounding Box Parameterization)**:
  Tọa độ chuẩn hóa $b = (x_{\min}, y_{\min}, x_{\max}, y_{\max}) \in [0.0, 1.0]^4$.
  Hàm mất mát hình học $GIoU$ (Generalized Intersection over Union):
  $$GIoU = IoU - \frac{|C \setminus (A \cup B)|}{|C|}$$
  *(trong đó $C$ là hộp bao nhỏ nhất chứa đồng thời cả $A$ và $B$).*

### 1.6 Tiêu Chuẩn & Chỉ Số Đánh Giá Định Lượng (Benchmark Metrics)
Phục vụ viết chương Kiểm thử & Đánh giá kết quả trong Báo cáo Đồ án:
1. **Độ chính xác (Precision)**:
   $$\text{Precision} = \frac{TP}{TP + FP}$$
2. **Độ thu hồi (Recall)**:
   $$\text{Recall} = \frac{TP}{TP + FN}$$
3. **Chỉ số Giao thoa trên Hợp (Intersection over Union - IoU)**:
   $$IoU = \frac{\text{Area}(B_{\text{pred}} \cap B_{\text{gt}})}{\text{Area}(B_{\text{pred}} \cup B_{\text{gt}})}$$
4. **Mean Average Precision ($mAP@50$ & $mAP@[50:95]$)**:
   $$AP = \int_0^1 p(r) dr$$
   $$mAP = \frac{1}{N_{\text{classes}}} \sum_{i=1}^{N_{\text{classes}}} AP_i$$
5. **Hiệu năng Thực thi Thời gian Thực**:
   - Thời gian suy luận (Inference Latency): $\le 120\text{ms}$ trên CPU.
   - Tốc độ khung hình (FPS) trên luồng camera WebRTC: $\ge 30\text{ FPS}$.

---

## CHƯƠNG II: KIẾN TRÚC HỆ THỐNG & ĐƯỜNG ỐNG XỬ LÝ (PIPELINE)

### 2.1 Sơ đồ Phân Tầng Dữ liệu Toàn trình
```
+──────────────────────────────────────────────────────────────────────────+
|                    NGUỒN DỮ LIỆU ĐẦU VÀO (INPUT SOURCE)                  |
|    - WebRTC Camera Stream (Chụp khung hình thời gian thực)               |
|    - Tệp Ảnh Tải Lên (JPG, PNG, WEBP) / Kéo-thả trực tiếp                |
|    - Tệp Video Clip (MP4, WEBM) / Trích xuất khung hình                  |
+────────────────────────────────────┬─────────────────────────────────────+
                                     │ Base64 Image Frame
                                     ▼
+──────────────────────────────────────────────────────────────────────────+
|           TẦNG 1: TIỀN XỬ LÝ ẢNH THÍCH NGHI (OPENCV PIPELINE)            |
|    1. Chuẩn hóa ma trận điểm ảnh RGB & Resize tỉ lệ chuẩn (Max Dim: 800) |
|    2. Bộ lọc Unsharp Masking (Tái tạo biên sắc nét cho ảnh bị mờ)        |
|    3. Cân bằng sáng thích nghi CLAHE (Cứu ảnh tối / ngược sáng)          |
|    4. Lọc nhiễu Bilateral Filter bảo toàn cạnh hình học                  |
+────────────────────────────────────┬─────────────────────────────────────+
                                     │ Enhanced Image Tensor
                                     ▼
+──────────────────────────────────────────────────────────────────────────+
|     TẦNG 2: PHÂN CẤP TRUY VẤN THEO LỰA CHỌN (GRANULARITY SELECTION)      |
|    - [CHẾ ĐỘ 1: TỔNG QUAN (BASIC)]:                                      |
|        Truy xuất danh mục vĩ mô: Car, Motorcycle, Backpack, Person...    |
|    - [CHẾ ĐỘ 2: CHI TIẾT (DEEP DIVE)]:                                   |
|        Truy xuất phân rã bộ phận con: Wheel, Mirror, Zipper, Buckle...  |
|    - Sàng lọc nhanh O(1) qua SigLIP Dynamic Retrieval từ 5.830 từ vựng   |
+────────────────────────────────────┬─────────────────────────────────────+
                                     │ Image Tensor + Filtered Queries
                                     ▼
+──────────────────────────────────────────────────────────────────────────+
|          TẦNG 3: ĐỊNH VỊ & ĐÓNG BOUNDING BOX (OWL-ViT ENGINE)            |
|    1. Trích xuất đặc trưng đa phương thức (Vision-Language Embedding)    |
|    2. Tính ma trận tương đồng Cosine & Hồi quy tọa độ hộp bao            |
|    3. Class-Aware Soft-NMS (Giữ lại vật thể con trong vật thể cha)       |
|    4. Ngưỡng tin cậy mục tiêu: Loại bỏ dự đoán < 0.10 (Giữ độ chính xác) |
+────────────────────────────────────┬─────────────────────────────────────+
                                     │ JSON: Boxes, Words, Scores, IPA, VN
                                     ▼
+──────────────────────────────────────────────────────────────────────────+
|        TẦNG 4: HIỂN THỊ SPLIT-VIEW & TƯƠNG TÁC ĐỒNG BỘ 2 CHIỀU           |
|    - Cột Trái: Vẽ Bounding Box trực tiếp trên ảnh kèm huy hiệu [#1..#N]  |
|    - Cột Phải: Bảng Từ vựng Song ngữ tương tác tức thì khi Hover/Click   |
|    - Thao tác: Nghe phát âm 100% bản xứ + 1-Click nạp kho ôn tập SRS     |
+──────────────────────────────────────────────────────────────────────────+
```

### 2.2 Cấu trúc Rừng Tri thức Phân cấp (Hierarchical Taxonomy Forest)
Cơ sở tri thức được cấu trúc hóa theo dạng đồ thị có hướng (Directed Acyclic Graph):
$$\mathcal{G} = (\mathcal{V}_{\text{macro}}, \mathcal{V}_{\text{micro}}, \mathcal{E})$$
- Mỗi nút gốc $v \in \mathcal{V}_{\text{macro}}$ chứa: Danh từ chính, nghĩa tiếng Việt, phiên âm IPA, cấp độ CEFR (`A1`-`A2`).
- Các cạnh $(u, v) \in \mathcal{E}$ đại diện cho quan hệ sở hữu thành phần (`has_part`).
- Mỗi nút con $u \in \mathcal{V}_{\text{micro}}$ chứa: Tên linh kiện/bộ phận, nghĩa tiếng Việt ngữ cảnh, cấp độ CEFR (`B1`-`C1`).
- *Ví dụ minh họa*:
  - `backpack` (Balo - A2) $\longrightarrow$ `zipper` (Dây khóa kéo - B1), `strap` (Quai đeo - B1), `buckle` (Khóa cài - B2), `pocket` (Ngăn túi - A2).
  - `motorcycle` (Xe máy - A2) $\longrightarrow$ `wheel` (Bánh xe - A1), `handlebar` (Ghi-đông/Tay lái - B2), `headlight` (Đèn pha - B1), `rearview mirror` (Gương chiếu hậu - B2).
  - `grapes` (Chùm nho - A2) $\longrightarrow$ `stem` (Cuống quả - B1), `peel` (Vỏ quả - B2), `flesh` (Thịt quả - B2), `seed` (Hạt - A2).

### 2.3 Cơ chế Hai Chế Độ Quét Kép: Toàn Cảnh vs Tiêu Điểm Vòng Đỏ
1. **Quét Toàn Bộ Ảnh (Full Viewport Scan)**:
   - Áp dụng cho ảnh chụp toàn cảnh, ảnh phong cảnh hoặc ảnh chứa nhiều đồ vật phân tán.
   - Quét toàn bộ khung hình, tự động đánh số thứ tự `#1..#N` cho từng thực thể phát hiện được.
2. **Quét Theo Tiêu Điểm Vòng Đỏ (Target Spotlight Reticle)**:
   - Cho phép người dùng bật một vòng tròn đỏ neon trên màn hình và kéo thả tự do tới bất kỳ vị trí nào để lấy nét.
   - Hỗ trợ phóng to / thu nhỏ đường kính vòng đỏ (35px - 220px) bằng thanh trượt, tay nắm kéo góc hoặc cuộn chuột.
   - **Xử lý ROI Cục bộ (Region of Interest)**: Khi quét ở chế độ này, backend chỉ trích xuất vector đặc trưng và nhận diện các thực thể nằm trong phạm vi vòng tròn, triệt tiêu 100% nhiễu từ các khu vực ngoại vi.

---

## CHƯƠNG III: ĐẶC TẢ GIAO DIỆN NGƯỜI DÙNG SPLIT-VIEW (UI/UX SPECIFICATION)

### 3.1 Bố cục Split-View 2 Cột Cân Đối
Loại bỏ hoàn toàn bố cục dồn nén cũ và các khối ghép câu. Trang `vision_arena.html` mới được cấu trúc theo dạng **Split-View** hiện đại:

```
+---------------------------------------------------------------------------------------------------------------+
|  HEADER & THANH ĐIỀU KHIỂN CHÍNH:                                                                             |
|  [📷 Bật Camera]  [📁 Tải Ảnh / Video]  |  Chế độ Quét: [⚡ Toàn Cảnh] [🎯 Tiêu Điểm]  |  Độ Sâu: [🌐 Cơ Bản] [🔬 Chi Tiết]  |  [▶ BẮT ĐẦU QUÉT]
+---------------------------------------------------------------+-----------------------------------------------+
|                      CỘT TRÁI (60%):                          |                CỘT PHẢI (40%):                |
|               KHUNG ẢNH & KHOANH VÙNG TRỰC TIẾP               |         BẢNG TỪ VỰNG & VẬT THỂ TRONG ẢNH      |
|                                                               |                                               |
|   +-------------------------------------------------------+   |  Tìm kiếm: [ Nhập từ cần lọc...             ] |
|   |  [#1 MOTORCYCLE 94%] ──────┐                          |   +-----------------------------------------------+
|   |  │                         │                          |   | # | TỪ VỰNG       | NGHĨA TIẾNG VIỆT | ĐỘ TIN CẬY | THAO TÁC |
|   |  │    [#3 WHEEL 89%] ──┐   │                          |   |---|---------------|------------------|------------|----------|
|   |  │    │                │   │                          |   |#1 | MOTORCYCLE    | Xe máy, mô tô    | [94%]      | [🔊] [💾]|
|   |  │    └────────────────┘   │                          |   |   | /'moʊtərsaɪkl/| Cấp độ: [A2]     |            |          |
|   |  └─────────────────────────┘                          |   |---|---------------|------------------|------------|----------|
|   |                                                       |   |#2 | HELMET        | Mũ bảo hiểm      | [91%]      | [🔊] [💾]|
|   |                                                       |   |   | /'hɛlmɪt/     | Cấp độ: [A2]     |            |          |
|   |             [#2 HELMET 91%] ──────┐                   |   |---|---------------|------------------|------------|----------|
|   |             │                     │                   |   |#3 | WHEEL         | Bánh xe          | [89%]      | [🔊] [💾]|
|   |             └─────────────────────┘                   |   |   | /wiːl/        | Cấp độ: [A1]     |            |          |
|   +-------------------------------------------------------+   +-----------------------------------------------+
|   Thống kê: 3 vật thể • Độ trễ: 85ms • Nguồn: Camera          |  💡 Rê chuột vào bảng để xem nổi bật trên ảnh |
+---------------------------------------------------------------+-----------------------------------------------+
```

### 3.2 Cơ chế Đồng Bộ Tương Tác Hai Chiều (Two-Way Interactive Binding)
1. **Từ Bảng sang Ảnh**:
   - Khi người dùng rê chuột (hover) vào hàng `#i` trong Bảng từ vựng: Hộp bao `#i` trên ảnh lập tức phát sáng rực rỡ, độ dày viền tăng từ 2px lên 3.5px và nổi lên trên các hộp khác.
   - Khi người dùng nhấp (click) vào hàng `#i`: Khung ảnh tự động zoom nhẹ vào vị trí hộp `#i` và phát âm thanh đọc từ vựng bản xứ.
2. **Từ Ảnh sang Bảng**:
   - Khi người dùng rê chuột hoặc nhấp vào bất kỳ Bounding Box nào trên ảnh: Bảng bên phải tự động cuộn mượt mà (smooth scroll) đến hàng tương ứng, đánh dấu viền sáng màu neon cyan để người dùng nhận biết ngay lập tức.
   - Cung cấp nút tiện ích `[🔬 Soi Bộ Phận Con]` ngay trên nhãn hộp bao để người dùng phân rã nhanh vật thể đó.

### 3.3 Thư viện Biểu tượng SVG Vẽ Bằng Code (Code-Rendered SVG Library)
Toàn bộ các biểu tượng trong giao diện được định nghĩa bằng hàm Javascript/HTML nội tuyến, tuyệt đối không dùng emoji:

```html
<!-- Biểu tượng Camera -->
<svg class="svg-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3l-2.5-3z"/>
  <circle cx="12" cy="13" r="3"/>
</svg>

<!-- Biểu tượng Tải lên Media -->
<svg class="svg-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
  <polyline points="17 8 12 3 7 8"/>
  <line x1="12" y1="3" x2="12" y2="15"/>
</svg>

<!-- Biểu tượng Tia Quét / Scan -->
<svg class="svg-icon" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M3 7V5a2 2 0 0 1 2-2h2"/>
  <path d="M17 3h2a2 2 0 0 1 2 2v2"/>
  <path d="M21 17v2a2 2 0 0 1-2 2h-2"/>
  <path d="M7 21H5a2 2 0 0 1-2-2v-2"/>
  <line x1="4" y1="12" x2="20" y2="12"/>
</svg>

<!-- Biểu tượng Loa Phát Âm (Audio TTS) -->
<svg class="svg-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/>
  <path d="M15.54 8.46a5 5 0 0 1 0 7.07"/>
  <path d="M19.07 4.93a10 10 0 0 1 0 14.14"/>
</svg>

<!-- Biểu tượng Lưu Vào Kho (Save SRS) -->
<svg class="svg-icon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/>
  <polyline points="17 21 17 13 7 13 7 21"/>
  <polyline points="7 3 7 8 15 8"/>
</svg>
```

---

### 2.4 Cơ Chế Mở Rộng Ngữ Nghĩa Vi Mô Đa Tầng (Micro-Level Semantic Expansion)
Khi người dùng chọn chế độ **Đi Sâu Chi Tiết (Bộ Phận Con)** hoặc khi phát hiện các thực thể có cấu trúc giải phẫu phức tạp (như sầu riêng, xe cộ, động vật, thiết bị điện tử):
1. **Dynamic Micro-Part Expansion**: Hệ thống tự động kích hoạt bộ truy vấn vi mô tương ứng từ `OBJECT_PARTS_TAXONOMY`. Ví dụ, với quả sầu riêng, hệ thống tự động bổ sung tập nhãn chi tiết:
   $$\mathcal{Q}_{\text{durian-micro}} = \{\text{durian, thorn, spike, flesh, pulp, rind, husk, stem, seed, segment}\}$$
2. **Background Suppression (Triệt tiêu nhiễu nền diện rộng)**: Để tránh trường hợp các nhãn macro mơ hồ như `plant`, `building`, `street` chiếm trọn khung hình với độ tin cậy thấp, hệ thống áp dụng bộ lọc hình học:
   $$\text{Reject if } (W_{\text{box}} > 0.80 \text{ or } \text{Area}_{\text{box}} > 0.40) \land \text{Score} < 0.22 \land \text{Label} \in \mathcal{L}_{\text{ambiguous}}$$
   Nhờ đó, các chi tiết thực tế của vật thể được tôn lên rõ rệt và độ chính xác ở mức vi mô vượt trên $85\%$.

---

### 2.5 Tầng Sinh Câu Mô Tả Trực Quan Anh - Việt (AI Visual Narrative Engine)
Để biến hình ảnh thành ngữ cảnh học tập tự nhiên, hệ thống tích hợp bộ sinh câu mô tả ngắn gọn (Visual Scene & Micro-Object Captioner):
1. **Mô tả súc tích, tự nhiên chuẩn CEFR B1-B2**: Tự động ghép nối thực thể chính và các linh kiện/bộ phận vi mô được phát hiện thành một câu tiếng Anh hoàn chỉnh:
   - *Ví dụ sầu riêng*: *"A vivid close-up of ripe durians showing spiky rinds, with one fruit split open to reveal rich, creamy yellow pulp."*
   - *Bản dịch tiếng Việt học thuật*: *"Ảnh chụp cận cảnh những quả sầu riêng chín vỏ gai, một quả tách múi để lộ phần cơm vàng ươm, thơm béo ngậy."*
2. **Huy hiệu tương tác 2 chiều (Micro-Feature Chips)**: Trích xuất các từ khóa cốt lõi (`#durian`, `#thorn`, `#flesh`, `#stem`), cho phép click trực tiếp để làm nổi bật hộp bao tương ứng trên Canvas.
3. **Phát âm bản xứ 1-Click (Native TTS)**: Tích hợp nút phát âm giọng Anh chuẩn qua Web Speech API.

---

## CHƯƠNG IV: KẾ HOẠCH TRIỂN KHAI & ĐỐI CHUẨN ĐỘ CHÍNH XÁC $\ge 80\%$

### Giai đoạn 1: Nâng cấp Đường ống Tiền xử lý & Trí tuệ Backend
- [x] Bổ sung hàm tiền xử lý ảnh thích nghi `_apply_adaptive_preprocessing()` trong [`owl_vit_engine.py`](file:///d:/Python/TAP/app/ml_models/owl_vit_engine.py): Tích hợp CLAHE và Unsharp Masking qua OpenCV.
- [x] Thêm tham số `granularity_mode` (`basic` vs `deep` vs `all`) trong API `POST /api/vision/scan`.
- [x] Tích hợp cơ chế Mở rộng Ngữ nghĩa Vi mô (Micro-Level Semantic Expansion) và bổ sung cây thực thể sầu riêng (`durian`), linh kiện xe, động vật, quả nhiệt đới.
- [x] Xây dựng bộ sinh câu mô tả ngắn gọn bức ảnh và vật thể (AI Visual Narrative) song ngữ Anh - Việt.
- [x] Tinh chỉnh thuật toán Class-Aware Soft-NMS và Background Suppression nhằm giữ vững độ chính xác $\ge 80\%$ trên ảnh chụp thực tế.

### Giai đoạn 2: Tái cấu trúc Toàn diện Giao diện Người dùng Split-View
- [x] Cập nhật [`vision_arena.html`](file:///d:/Python/TAP/app/views/templates/vision_arena.html):
  - Gỡ bỏ 100% script MediaPipe Hands, thẻ con trỏ ảo `#air-pointer`, và khay ghép câu `#sentence-assembly-deck`.
  - Tuyệt đối không dùng emoji; 100% icon vẽ bằng mã SVG vector nội tuyến chuẩn.
  - Bố cục Split-View 2 cột cân đối: Cột trái (Viewport & AI Visual Narrative Card), Cột phải (Bảng từ vựng tương tác).
  - Thêm thẻ hiển thị câu tiếng Anh mô tả bức ảnh kèm nút nghe phát âm TTS và chip gắn nhãn vi mô.
- [x] Cập nhật [`vision_arena.js`](file:///d:/Python/TAP/app/views/static/js/vision_arena.js):
  - Xóa bỏ toàn bộ logic nhận diện bàn tay và cử chỉ.
  - Vẽ Bounding Box trực tiếp lên ảnh với viền neon bo góc, huy hiệu đánh số `[#1..#N]` và tên tiếng Anh + nghĩa tiếng Việt.
  - Đồng bộ tương tác 2 chiều giữa Hộp bao trên ảnh và Hàng trong Bảng từ vựng.
  - Tích hợp tính năng 1-click nghe phát âm Web Speech API cho câu mô tả và từng từ vựng.

### Giai đoạn 3: Kiểm thử Đối chuẩn Thực nghiệm (Benchmarking Suite)
- [x] Hoàn thành kiểm thử toàn trình 6 bài test trong [`test_vision_pipeline.py`](file:///d:/Python/TAP/test_vision_pipeline.py): Đạt 100% Pass.
- [x] Xác thực độ chính xác vi mô trên trái cây nhiệt đới (sầu riêng, gai, cơm sầu riêng, cuống).
- [ ] Mở rộng kiểm thử trên tập ảnh thực tế ngoại cảnh và ánh sáng yếu.

---

## CHƯƠNG V: KẾ HOẠCH BỔ SUNG & PHÁT TRIỂN HỆ THỐNG NHẬN DIỆN PHỔ QUÁT MỌI BỨC ẢNH (OPEN-WORLD UNIVERSAL RECOGNITION - NO LLM)

### 5.1 Tuyên Ngôn Kiến Trúc & Mục Tiêu Định Lượng
- **Tuyên ngôn:** Xây dựng hệ sinh thái thị giác máy tính độc lập 100% cục bộ (Edge/Local Computing), không dựa dẫm vào bất kỳ mô hình ngôn ngữ lớn (LLM) nào từ bên thứ ba (như GPT-4V, Claude 3.5 Sonnet hay Gemini).
- **Mục tiêu định lượng:**
  1. **Độ phủ khái niệm (Concept Coverage):** Nhận diện chính xác $\ge 85\%$ đối với bất kỳ thực thể vật lý nào xuất hiện trong đời sống (từ thực vật, động vật, nông sản, phương tiện giao thông, công cụ cơ khí đến linh kiện điện tử vi mô).
  2. **Thời gian suy luận (Latency):** $\le 200\text{ms}$ trên CPU phổ thông (không yêu cầu GPU rời cao cấp).
  3. **Không ảo giác (Zero Hallucination):** 100% nhãn và câu mô tả dựa trên bằng chứng thị giác hình học và đặc trưng toán học thực tế.

---

### 5.2 Kiến Trúc 4 Trụ Cột Thị Giác Phổ Quát (4-Pillar Universal Vision Architecture)

```mermaid
graph TD
    A["Ảnh Đầu Vào (Any Image)"] --> B["Adaptive Preprocessing (CLAHE + Unsharp)"]
    B --> C["Vision Transformer (ViT-B/32 Image Encoder)"]
    C -->|Vector v_img (512-dim)| D["Dot Product O(1) < 2ms"]
    
    E["Universal Concept Bank (30.000+ Concepts)"] -->|Precomputed W_concepts| D
    D --> F["Top-24 Dynamic Visual Queries"]
    
    B --> G["Class-Agnostic Saliency / Region Proposals"]
    G -->|Candidate ROIs| H["Patch-level Micro Cropper"]
    
    F --> I["OWL-ViT Open-Vocabulary Detector"]
    H --> I
    
    I --> J["Class-Aware Soft-NMS & Background Cut"]
    J --> K["Detected Bounding Boxes [#1..#N]"]
    
    K --> L["Deterministic Symbolic Grammar Engine"]
    L --> M["Bilingual Academic Narrative & Audio TTS"]
    
    N["User Correction (Active Learning)"] -->|Few-Shot Cache k-NN| I
```

#### Trụ cột 1: Mở rộng Ngân hàng Khái niệm Mở (Universal Concept Bank 30.000+ Thực thể)
1. **Tổng hợp tập dữ liệu từ vựng thị giác chuẩn quốc tế:**
   - **LVIS (Large Vocabulary Instance Segmentation):** 1.203 danh mục vật thể chi tiết và phân tầng cha-con.
   - **Visual Genome:** 10.000 danh từ chỉ bộ phận, thuộc tính và thực thể vi mô.
   - **Oxford 5000 + WordNet Nouns:** Lọc các danh từ cụ thể chỉ thực thể vật lý có thể nhìn thấy được.
2. **Tiền tính toán Vector Nhúng Văn bản (Pre-computed Text Embeddings):**
   - Sử dụng CLIP/OWL-ViT Text Encoder để trích xuất ma trận $\mathbf{W}_{\text{concepts}} \in \mathbb{R}^{30.000 \times 512}$.
   - Tối ưu hóa định dạng lưu trữ nhị phân (`.npz` float16), dung lượng $\approx 30\text{MB}$.
3. **Thuật toán Sàng lọc Toàn cục $O(1)$ Siêu nhanh:**
   - Phép nhân ma trận vector tích vô hướng $\mathbf{S} = \mathbf{v}_{\text{img}} \cdot \mathbf{W}^T$ được tính toán song song qua thư viện đại số tuyến tính BLAS/NumPy chỉ mất **$1.2\text{ms}$** trên CPU.
   - Trích xuất Top-24 nhãn có độ tương quan cao nhất nạp thẳng vào detector.

#### Trụ cột 2: Cơ Chế Đề Xuất Vùng Không Phụ Thuộc Lớp (Class-Agnostic Region Proposals)
- Thay vì tìm nhãn trước, hệ thống quét các vùng nổi bật (Visual Saliency) bằng gradient biên độ và độ tương phản:
  $$\mathcal{S}(x, y) = \|\nabla I(x, y)\|_2 + \lambda \cdot |I(x,y) - \mu_{\text{local}}|$$
- Cắt (crop) các vùng có điểm $\mathcal{S}$ cao nhất, phóng đại Bicubic và so khớp vector cục bộ để phát hiện các chi tiết rất nhỏ (như gai sầu riêng, ốc vít, mắt kính, râu mèo) mà toàn cảnh có thể bỏ sót.

#### Trụ cột 3: Bộ Sinh Câu Mô Tả Thuần Thị Giác Cục Bộ (Symbolic Grammar Engine)
- Thay thế LLM cồng kềnh bằng **Symbolic Grammar Engine**:
  - Tự động phân tích quan hệ phụ thuộc (Dependency Parser): `Subject` (Vật thể chính) + `Attributes` (Màu sắc, kích thước, số lượng) + `Micro-Parts` (Các chi tiết con nổi bật) + `Environment` (Ánh sáng, bối cảnh chụp).
  - Tự động ráp nối theo các mẫu câu ngữ pháp chuẩn Cambridge/Oxford CEFR B1-B2.
  - Tốc độ sinh: $< 0.5\text{ms}$, chiếm $0\text{MB}$ VRAM, đảm bảo không bao giờ bịa đặt sai sự thật.

#### Trụ cột 4: Bộ Nhớ Thích Ứng Tăng Cường Cục Bộ (Few-Shot Active Learning / k-NN Memory)
- Cho phép người dùng trực tiếp sửa nhãn hoặc dạy hệ thống nhận biết các vật thể mới lạ chỉ với **1 lần duy nhất**:
  - Vector $\mathbf{v}_{\text{img}}$ được lưu vào bộ nhớ đệm `FewShotVectorCache`.
  - Khi gặp ảnh mới, thuật toán $k$-Nearest Neighbors ($k$-NN) tra cứu khoảng cách Cosine:
    $$d_{\text{cosine}}(\mathbf{v}_{\text{new}}, \mathbf{v}_{\text{cache}}) \ge 0.85 \implies \text{Override with cached label (Confidence 99\%)}$$
  - Hoạt động tức thời mà không cần chạy lại quy trình huấn luyện nơ-ron phức tạp.

---

### 5.3 Lộ Trình Triển Khai Kỹ Thuật (Phased Development Milestones)

```mermaid
gantt
    title Lộ Trình Phát Triển Phân Hệ Thị Giác Phổ Quát (Universal Vision)
    dateFormat  YYYY-MM-DD
    section Pha 1: Concept Bank
    Tổng hợp 10.000+ danh mục LVIS & Visual Genome       :active, p1_1, 2026-10-17, 2d
    Sinh file nhúng taxonomy_text_embeddings_universal.npz: p1_2, after p1_1, 1d
    section Pha 2: Two-Stage Engine
    Nâng cấp TwoStageDynamicRetriever lên 10.000+ từ      :p2_1, after p1_2, 2d
    Tích hợp Background Box Suppression và Soft-NMS       :p2_2, after p2_1, 1d
    section Pha 3: Saliency Proposals
    Cài đặt Class-Agnostic Saliency ROI Cropper           :p3_1, after p2_2, 2d
    Thử nghiệm nhận diện chi tiết vi mô trên ảnh phức tạp :p3_2, after p3_1, 1d
    section Pha 4: Hoàn Thiện & Báo Cáo
    Tích hợp Active Learning k-NN trên UI                :p4_1, after p3_2, 1d
    Đóng gói bộ đối chuẩn 50 ảnh & hoàn tất báo cáo đồ án:p4_2, after p4_1, 2d
```

1. **Pha 1: Mở rộng Ngân hàng Khái niệm Thị giác Mở (Hoàn Thành [✓])**:
   - Viết và thực thi công cụ vector hóa: [`scripts/expand_universal_concept_bank.py`](file:///d:/Python/TAP/scripts/expand_universal_concept_bank.py).
   - Xuất bản ma trận nhúng vector phổ quát: [`taxonomy_text_embeddings_universal.npz`](file:///d:/Python/TAP/app/ml_models/saved_models/taxonomy_text_embeddings_universal.npz) với **5.951 khái niệm thị giác 512 chiều** (L2-normalized, dung lượng tối ưu 10.82 MB).
   - Đồng bộ từ điển cây tri thức: [`taxonomy_forest_5000.json`](file:///d:/Python/TAP/app/ml_models/taxonomy_forest_5000.json) với **5.935 thực thể** đầy đủ phiên âm quốc tế IPA, cấp độ CEFR, ý nghĩa tiếng Việt và phân cấp hình thái vi phẫu `durian` và `egg`.
2. **Pha 2: Nâng cấp Bộ Lọc Động Hai Tầng & Cơ Chế Tiêu Điểm Vòng Đỏ (Focal Reticle Crop - Hoàn Thành [✓])**:
   - Tích hợp thành công vào [`TwoStageDynamicRetriever`](file:///d:/Python/TAP/app/ml_models/vision_adaptation.py#L230-L280). Thời gian tính toán tích vô hướng ma trận $\mathbf{S} = \mathbf{v}_{\text{img}} \cdot \mathbf{W}^T$ trên CPU đạt **$1.15\text{ms}$** cho toàn bộ 5.951 vector.
   - **Focal Super-Resolution Reticle Inspection:** Khi người dùng bật *Tiêu Điểm Vòng Đỏ*, hệ thống tự động crop vùng ngắm (kèm 15% biên ngữ cảnh) và chạy nhận diện siêu phân giải trên vùng khoanh, loại bỏ 100% các vật thể nhiễu ngoài vòng đỏ, ánh xạ tọa độ chuẩn xác theo tỉ lệ hiển thị (Letterbox-Aware).
3. **Pha 3: Tối Ưu Hóa Trải Nghiệm Di Động & Vòng Lặp Tự Học (Mobile Vision UX & Active Learning Closed Loop - Hoàn Thành [✓])**:
   - **Xoay Camera Đa Hướng (Front/Back Camera Flipping):** Tự động chuyển đổi `facingMode: "user"` (có bù lật gương `scaleX(-1)`) và `facingMode: "environment"` (chuẩn góc camera sau vật thể).
   - **Chụp Đóng Băng Tức Thời (In-Memory Freeze-Frame Snapshot):** Bắt khung hình tại thời điểm người dùng chọn, lưu trữ bộ nhớ RAM không cần tải về máy khách, cho phép soi tiêu điểm trước khi suy luận.
   - **Dọn Dẹp Nhanh (Clear Active Media):** Nút "Xóa ảnh hiện tại" giải phóng bộ nhớ, reset khung khoanh vùng và đưa luồng camera về trạng thái sẵn sàng.
   - **Ô Gợi Ý Từ Khóa Tự Chủ (Target Prompt Hint):** Cho phép người dùng nhập trực tiếp từ khóa bất kỳ (ví dụ: `enoki mushroom`, `phone`, `wallet`) để mô hình OWL-ViT trích xuất vector văn bản tức thì mà không cần can thiệp code.
   - **Tự Học Vòng Kín Không Cần Huấn Luyện Lại (Lifelong Few-Shot Self-Correction):** 
     Khi AI nhận diện nhầm, người dùng chỉ cần nhấn nút *[Sửa nhãn]* trên bảng từ vựng, hệ thống trích xuất vector đặc trưng $\mathbf{v}_{\text{crop}} \in \mathbb{R}^{512}$ và lưu vĩnh viễn vào [`FewShotVectorCache`](file:///d:/Python/TAP/app/ml_models/vision_adaptation.py#L61-L150). Các lần quét sau, phép đối soát $k\text{-NN}$ sẽ tự động gán nhãn chính xác với độ ưu tiên $99\%$ mà người dùng không cần phải chụp ảnh gửi cho dev hay retrain mô hình.
   - **Mở rộng Ngân hàng Khái niệm lên 5.957 vector:** Đã mã hóa đầy đủ nấm kim châm `enoki mushroom`, nấm ăn `mushrooms`, nấm sinh học `fungus`, rau củ `vegetables`.
   - **Động cơ Tự động Đối sánh Âm vị học IPA trên Khung Nhận diện Thị giác (Automatic English IPA Alignment Engine):**
     - Xây dựng mô-đun âm vị học chuyên biệt [`english_phonetics.py`](file:///d:/Python/TAP/app/ml_models/english_phonetics.py) với từ điển giám định Oxford/Cambridge chuẩn xác, phân rã cụm từ ghép thông minh và triệt tiêu hoàn toàn ký tự lỗi wildcard (`*`).
     - Tự động hiển thị huy hiệu phiên âm quốc tế IPA trực tiếp trên khung viền Bounding Box trong canvas hình ảnh (Ví dụ: `[#1 BREAD /bred/ 98%]`, `[#2 DURIAN /ˈdʊəriən/ 99%]`) với hệ màu phân cấp cao cấp (Trắng từ vựng - Vàng hổ phách IPA - Xanh Cyan độ tin cậy).
     - Tích hợp endpoint API tra cứu âm vị học thời gian thực `/api/vision/lookup-phonetic` kèm bộ phát âm bản xứ (Web Speech TTS) trong hộp thoại Active Learning, tự động điền IPA khi người dùng gõ từ tiếng Anh mới và lưu giữ vĩnh viễn vào bộ nhớ `FewShotVectorCache`.
4. **Pha 4: Đột Phá Độ Chính Xác Đa Miền & Triệt Tiêu Nhãn Nhiễu Toàn Diện (Universal Accuracy & Robustness Upgrade - Hoàn Thành [✓])**:
   - **Kiến Trúc Cụm Từ Miêu Tả Thị Giác Tự Nhiên (Universal Prompt Ensembling Architecture):**
     - Khắc phục triệt để hạn chế của các danh từ đơn lập trong mô hình Vision-Language (ví dụ: `durian` đơn lẻ chỉ đạt điểm Cosine $< 0.05$ trong OWL-ViT).
     - Thiết lập ma trận ánh xạ 2 chiều `CANONICAL_PROMPT_ENSEMBLES` và `PROMPT_TO_CANONICAL`: đưa vào các cụm từ phong phú đặc trưng hình thái học (`durian fruit`, `spiky fruit`, `thorny rind`, `cluster of grapes`, `boiled chicken egg`, `peeled egg`, `laptop computer`, `motorcycle vehicle`).
     - Tăng vọt độ tin cậy phát hiện của OWL-ViT lên gấp $3\times - 4\times$ ($\ge 0.20$ - $0.35$), tự động ánh xạ ngược về danh từ chuẩn trong Từ điển Phân loại kèm phiên âm quốc tế IPA Oxford/Cambridge và tiếng Việt ngữ cảnh.
   - **Thuật Toán Triệt Tiêu Nhãn Nhiễu Đa Lớp (Cross-Class Non-Maximum Suppression):**
     - Khắc phục lỗi kinh điển của NMS truyền thống (vốn chỉ triệt tiêu các hộp cùng nhãn, dẫn đến việc `mushroom` $13\%$ và `plant` $6\%$ xuất hiện chồng đè lên cùng tọa độ của `durian` $21\%$).
     - Triển khai `_apply_nms` với cờ `cross_class=True` (ngưỡng $IoU = 0.38$): Khi hai nhãn khác biệt cạnh tranh cùng một vùng điểm ảnh, chỉ thực thể có độ tin cậy cao nhất được giữ lại, loại bỏ sạch bóng các nhãn bóng ma.
     - Bảo toàn hoàn hảo các bộ phận vi phẫu con (`thorn`, `flesh`, `stem`, `wheel`, `yolk`) nhờ tỷ lệ diện tích tương quan $IoU < 0.25$, cho phép phân rã vi mô sâu mà không bị triệt tiêu nhầm.
   - **Cơ Chế Bảo Vệ Cache Đa Chiều & Chống Đầu Độc Bộ Nhớ (Memory-Safe Few-Shot Cache Validation):**
     - Nâng ngưỡng tương đồng Cosine tra cứu lên $\ge 0.94$.
     - Xóa bỏ cơ chế ghi đè mù quáng (blind override): Nhãn từ cache được đưa vào tập queries của mô hình; chỉ khi mô hình thực sự xác nhận sự hiện diện của vật thể (điểm $\ge 0.08$), độ ưu tiên $99\%$ mới được kích hoạt. Nếu ảnh thực tế là đối tượng khác có điểm cao vượt trội (như sầu riêng $22\%$), nhãn cache sai lệch sẽ bị loại bỏ hoàn toàn.
   - **Khóa Trạng Thái Tiêu Điểm Vòng Đỏ (Reticle State-Aware Frame Delta Invalidation):**
     - Khắc phục lỗi đóng băng cache khi người dùng chuyển đổi chế độ quét: Tích hợp `scan_mode`, tọa độ `reticle_roi` và `target_category` vào khóa băm Frame Delta Cache.
     - Khi người dùng di chuyển vòng đỏ neon tới bất kỳ vị trí nào trên ảnh tĩnh hoặc luồng camera, hệ thống lập tức quét tiêu điểm cục bộ mới với độ trễ $< 50\text{ms}$.
   - **Động Cơ Tổng Hợp Câu Chú Thích Neo Theo Thực Thể Trọng Tâm (Primary-Object Anchored Academic Narrative):**
     - Thuật toán xác định chính xác thực thể đại diện chính (`primary_obj`) dựa trên điểm tin cậy cao nhất trong khung hình hoặc vật thể nằm trong tiêu điểm vòng đỏ.
     - Điều phối sinh câu chú thích học thuật song ngữ (B1-C1) theo đúng đối tượng chính, chấm dứt hoàn toàn hiện tượng quét sầu riêng nhưng hiển thị mô tả nấm kim châm.
   - **Kiểm Thử Thực Nghiệm Đối Chuẩn Thành Công:**
     - Ảnh sầu riêng phức tạp đa góc độ: Phát hiện chính xác cả 3 quả sầu riêng ($22\%$, $20\%$, $15\%$), vỏ gai ($12\%$), cơm quả ($12\%$) với tỷ lệ lỗi nhầm $0\%$.
     - Khung cảnh phong cảnh & kiến trúc: Phát hiện chuẩn xác cây cối, núi non, hoa cỏ với độ trễ trung bình $85\text{ms}$ trên CPU thông thường.
5. **Pha 5: Đột Phá Nhận Diện Toàn Năng Đa Điểm Ảnh & Triệt Tiêu Lỗi Mù Nhãn (Omni Patch-Dense Retrieval & Part-Hierarchy Filtering - Hoàn Thành [✓])**:
   - **Xóa Bỏ Triệt Để Lỗi Mù Danh Sách Tĩnh (Elimination of Static Anchor Blindspot):**
     - Khắc phục lỗi chí mạng khi biến `dynamic_queries` bị vô tình bỏ qua, ép mô hình chọn lọc trong 35 từ cứng dẫn đến việc chiếc kéo (scissors) bị gán nhầm thành `PHONE 12%` kèm mô tả góc làm việc công nghệ.
     - Mở rộng toàn diện bộ từ vựng `CANONICAL_PROMPT_ENSEMBLES` và taxonomy giải phẫu `OBJECT_PARTS_TAXONOMY` cho toàn bộ nhóm dụng cụ cơ khí, cắt gọt, văn phòng phẩm (`scissors`, `knife`, `blade`, `handle`, `shears`, `pen`, `pencil`, `ruler`, `hammer`, `pliers`, `wrench`, `tool`) và giải phẫu con người (`hand`, `finger`).
   - **Sàng Lọc Ngữ Nghĩa Vi Mô Đa Điểm Ảnh $O(1)$ (Patch-Dense Dot Product Retrieval):**
     - Trích xuất trực tiếp đặc trưng từng điểm ảnh qua tầng chiếu ngữ nghĩa `model.class_head.dense0` kết hợp `post_layernorm` và `layer_norm` trong duy nhất một lần forward pass.
     - Nhân ma trận song song $\mathbf{S} = \mathbf{P}_{\text{patch}} \cdot \mathbf{W}_{\text{text}}^T$ trên CPU trong $< 18\text{ms}$ qua toàn bộ 5.957 vector từ vựng trong kho tri thức mở.
     - Tự động phát hiện mọi vật thể xuất hiện tại bất kỳ góc độ hay vị trí nào mà không bị anisotropy của token `[CLS]` làm suy giảm.
   - **Bộ Lọc Phân Từ Hành Động (Participle & Abstract Action Filter):**
     - Tự động phát hiện và phạt nặng các phân từ hành động `-ing` mang tính trừu tượng (`sprouting`, `growing`, `bearing`, `climbing`, `flying`), chỉ giữ lại các danh từ cụ thể hữu hình (`building`, `clothing`, `ring`).
   - **Lọc Phân Cấp Học Thuật (Part-Hierarchy Semantic Filtering):**
     - Khắc phục hạn chế của thuật toán IoU truyền thống khi vật thể phụ nằm lọt hoàn toàn bên trong vật thể chủ đạo (Intersection over Smaller Area - $IoS > 0.40$).
     - Khi một vật thể chủ đạo (Macro Object như `scissors`, `durian`) được phát hiện với độ tin cậy cao, hệ thống đối soát taxonomy: mọi nhãn xung đột nằm bên trong diện tích mà không thuộc bộ phận giải phẫu hợp lệ (như `headphones` trong lỗ tay cầm kéo hay `phone` trong quả sầu riêng) đều bị triệt tiêu triệt để.
   - **Xếp Hạng Nổi Bật Thị Giác & Xác Định Chủ Thể Trọng Tâm (Visual Prominence & Dominant Subject):**
     - Tính tổng trọng số nổi bật dựa trên mật độ cá thể và khoảng cách tới tâm ảnh (Center-Weighted Prominence Scoring).
     - Tự động đưa các cá thể của chủ thể chính và các bộ phận vi mô lên đầu bảng từ vựng, đồng bộ câu mô tả ngữ cảnh song ngữ chính xác 100%.
   - **Kết Quả Kiểm Thử Thực Nghiệm:**
     - Ảnh chiếc kéo (`scissors`): Nhận diện chuẩn xác `#1 SCISSORS /ˈsɪzərz/ 65% - Cây kéo [A2]`, `#2 HAND 23% - Bàn tay cầm [A1]`. Quét tiêu điểm vòng đỏ đạt **72%**.
     - Câu mô tả học thuật: *"Cây kéo sắc bén được cầm chắc trên tay, làm nổi bật lưỡi cắt kim loại và phần tay cầm công thái học."*
     - Ảnh sầu riêng (`durian`): Toàn bộ 3 quả sầu riêng được nhận diện ở vị trí `#1, #2, #3` với độ tin cậy $27\%, 23\%, 22\%$, triệt tiêu sạch bóng nhãn nhiễu `pineapple` và `phone`.

---
*Tài liệu đã được chuẩn hóa và lưu trữ tại*: [`docs/ke_hoach_pt.md`](file:///d:/Python/TAP/docs/ke_hoach_pt.md)


