/**
 * VISION ARENA - CORE THỊ GIÁC MÁY TÍNH & BẢNG TỪ VỰNG TRỰC QUAN (TAP 2026)
 * - Khoanh vùng trực tiếp lên ảnh với Bounding Box bo góc & huy hiệu đánh số [#1..#N]
 * - Bảng từ vựng tương tác hai chiều (Two-Way Interactive Binding)
 * - Phân cấp nhận diện theo yêu cầu: Tổng quan (Basic) vs Chi tiết bộ phận con (Deep Dive)
 * - Tuyệt đối không dùng icon emoji (100% biểu tượng vẽ bằng code SVG nội tuyến)
 * - Tối ưu hóa hiệu năng cao, độ trễ thấp trên CPU
 */

// =============================================================================
// 1. THƯ VIỆN BIỂU TƯỢNG SVG NỘI TUYẾN VẼ BẰNG CODE (ZERO EMOJI POLICY)
// =============================================================================
const SVG_ICONS = {
    speaker: `<svg class="svg-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>`,
    save: `<svg class="svg-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>`,
    savedCheck: `<svg class="svg-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#4ade80" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>`,
    edit: `<svg class="svg-icon" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>`,
    info: `<svg class="svg-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>`
};

// =============================================================================
// 2. BIẾN TRẠNG THÁI TOÀN CỤC (GLOBAL STATE)
// =============================================================================
let videoElement = null;
let canvasElement = null;
let canvasCtx = null;
let cameraStream = null;

let isCameraActive = false;
let isProcessingFrame = false;
let activeMediaType = "camera"; // 'camera' | 'image' | 'video'
let currentCameraFacing = "environment"; // Mặc định camera sau cho điện thoại quét vật thể
let uploadedVideoElement = null;
let uploadedImageElement = null;
let editingObjectIndex = -1;

// Chế độ & Độ sâu nhận diện
let scanMode = "full"; // 'full' (Quét toàn bộ ảnh) | 'reticle' (Tiêu điểm vòng đỏ)
let granularityMode = "basic"; // 'basic' (Tổng quan) | 'deep' (Chi tiết bộ phận con)
let isReticleActive = false;
let reticleNormPos = { x: 0.5, y: 0.45 };
let reticleRadius = 45;
let isDraggingReticle = false;
let isResizingReticle = false;

// Dữ liệu nhận diện
let detectedObjects = [];
let hoveredObjectIndex = -1;
let selectedObjectIndex = -1;
let activeWorkspace = "scanner"; // 'scanner' | 'vault'

// Hiệu năng
let lastFrameTime = performance.now();
let frameCount = 0;
let currentFPS = 0;

// =============================================================================
// 3. KHỞI TẠO DOM VÀ SỰ KIỆN (DOM INITIALIZATION)
// =============================================================================
document.addEventListener("DOMContentLoaded", () => {
    videoElement = document.getElementById("webcam-video");
    canvasElement = document.getElementById("vision-canvas");
    uploadedVideoElement = document.getElementById("uploaded-video-player");
    uploadedImageElement = document.getElementById("uploaded-image-preview");

    if (canvasElement) {
        canvasCtx = canvasElement.getContext("2d");
        setupCanvasListeners();
    }

    setupReticleInteractions();
    setupKeyboardShortcuts();
    setupCorrectionModalListeners();

    // Khởi chạy vòng lặp FPS
    requestAnimationFrame(renderLoop);
});

// =============================================================================
// 4. ĐIỀU KHIỂN CAMERA & MEDIA INPUT (HỖ TRỢ THIẾT BỊ DI ĐỘNG & QUAY CHỤP)
// =============================================================================
async function toggleCamera() {
    const camText = document.getElementById("cam-text");
    const camDot = document.getElementById("cam-status-dot");
    const scanBtn = document.getElementById("btn-scan-frame");

    if (isCameraActive) {
        // Tắt camera
        if (cameraStream) {
            cameraStream.getTracks().forEach(track => track.stop());
            cameraStream = null;
        }
        if (videoElement) {
            videoElement.srcObject = null;
        }
        isCameraActive = false;
        if (camText) camText.innerText = "Bật Camera";
        if (camDot) {
            camDot.style.background = "#ef4444";
            document.getElementById("status-hud").querySelector("span:last-child").innerText = "Camera: Tắt";
        }
        if (activeMediaType === "camera" && scanBtn) scanBtn.disabled = true;
    } else {
        // Bật camera
        try {
            closeUploadedMedia(false);

            if (videoElement) {
                videoElement.style.transform = (currentCameraFacing === "user") ? "scaleX(-1)" : "none";
            }

            const constraints = {
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: currentCameraFacing
                },
                audio: false
            };

            try {
                cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
            } catch (errFacing) {
                console.warn("[Camera] Thử fallback không ràng buộc facingMode:", errFacing);
                cameraStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
            }

            if (videoElement) {
                videoElement.srcObject = cameraStream;
                await videoElement.play();
                videoElement.style.display = "block";
            }
            isCameraActive = true;
            activeMediaType = "camera";

            if (camText) camText.innerText = "Tắt Camera";
            if (camDot) {
                camDot.style.background = "#10b981";
                document.getElementById("status-hud").querySelector("span:last-child").innerText = "Camera: Hoạt động";
            }
            if (scanBtn) {
                scanBtn.disabled = false;
                scanBtn.classList.add("pulse-ready");
            }
            showSceneStatus(`Camera đã kết nối (${currentCameraFacing === "user" ? "Camera Trước" : "Camera Sau"}). Nhắm vật thể và bấm [Bắt Đầu Quét Ảnh] hoặc [Chụp Ảnh].`);
        } catch (err) {
            console.error("Lỗi kết nối Camera:", err);
            alert("Không thể truy cập Camera. Vui lòng cấp quyền truy cập webcam/camera trên trình duyệt.");
        }
    }
}

/**
 * Xoay đổi chiều Camera Trước / Sau (Selfie vs Môi trường cho điện thoại & webcam ngoài)
 */
async function switchCameraFacing() {
    currentCameraFacing = (currentCameraFacing === "user") ? "environment" : "user";
    const switchBtnText = document.getElementById("switch-cam-text");
    if (switchBtnText) {
        switchBtnText.innerText = (currentCameraFacing === "user") ? "Cam Trước" : "Cam Sau";
    }

    if (videoElement) {
        videoElement.style.transform = (currentCameraFacing === "user") ? "scaleX(-1)" : "none";
    }

    if (isCameraActive) {
        if (cameraStream) {
            cameraStream.getTracks().forEach(track => track.stop());
            cameraStream = null;
        }
        try {
            const constraints = {
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 },
                    facingMode: currentCameraFacing
                },
                audio: false
            };
            try {
                cameraStream = await navigator.mediaDevices.getUserMedia(constraints);
            } catch (fallbackErr) {
                cameraStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
            }
            if (videoElement) {
                videoElement.srcObject = cameraStream;
                await videoElement.play();
            }
            showSceneStatus(`Đã đổi sang ${currentCameraFacing === "user" ? "Camera Trước (Selfie)" : "Camera Sau (Môi trường)"}.`);
        } catch (err) {
            console.warn("Không thể đổi hướng camera:", err);
            alert("Không thể chuyển hướng camera trên thiết bị này: " + err.message);
        }
    } else {
        showSceneStatus(`Đã chọn ${currentCameraFacing === "user" ? "Camera Trước" : "Camera Sau"}. Bấm [Bật Camera] để khởi động.`);
    }
}

/**
 * Chụp ảnh tại thời điểm hiện tại từ luồng camera trực tiếp (Freeze-Frame Snapshot)
 * Giữ nguyên ảnh trong bộ nhớ RAM trình duyệt để quét, không cần tải về máy!
 */
function takeSnapshotFrame() {
    if (!isCameraActive || !videoElement || videoElement.videoWidth === 0) {
        alert("Vui lòng bật Camera trước khi chụp ảnh.");
        return;
    }

    const offscreen = document.createElement("canvas");
    offscreen.width = videoElement.videoWidth;
    offscreen.height = videoElement.videoHeight;
    const ctx = offscreen.getContext("2d");

    if (currentCameraFacing === "user") {
        ctx.translate(offscreen.width, 0);
        ctx.scale(-1, 1);
    }
    ctx.drawImage(videoElement, 0, 0, offscreen.width, offscreen.height);
    const dataUrl = offscreen.toDataURL("image/jpeg", 0.95);

    // Dừng hiển thị video, hiển thị ảnh đã chụp lên vùng xem
    activeMediaType = "image";
    if (uploadedImageElement) {
        uploadedImageElement.src = dataUrl;
        uploadedImageElement.style.display = "block";
    }
    if (videoElement) {
        videoElement.style.display = "none";
    }
    if (uploadedVideoElement) {
        uploadedVideoElement.style.display = "none";
    }

    clearCanvas();
    syncCanvasDimensions();

    const scanBtn = document.getElementById("btn-scan-frame");
    if (scanBtn) {
        scanBtn.disabled = false;
        scanBtn.classList.add("pulse-ready");
    }

    showSceneStatus("Đã chụp lại khung hình thời điểm này. Bấm [Bắt Đầu Quét Ảnh] để hệ thống phân tích.");
}

/**
 * Xóa ảnh/khung hình hiện tại để quét ảnh khác hoặc quay lại camera trực tiếp
 */
function clearCurrentMedia() {
    if (uploadedImageElement) {
        uploadedImageElement.style.display = "none";
        uploadedImageElement.src = "";
    }
    if (uploadedVideoElement) {
        uploadedVideoElement.pause();
        uploadedVideoElement.style.display = "none";
        uploadedVideoElement.src = "";
    }
    const fileInput = document.getElementById("media-file-input");
    if (fileInput) fileInput.value = "";

    const queryHint = document.getElementById("target-query-hint");
    if (queryHint) queryHint.value = "";

    clearCanvas();
    detectedObjects = [];
    hoveredObjectIndex = -1;
    selectedObjectIndex = -1;
    renderLexiconTable([]);

    const enCaption = document.getElementById("scene-caption-en");
    if (enCaption) enCaption.innerText = "Sẵn sàng phân tích ảnh. Hãy bật Camera hoặc bấm Tải Ảnh để sinh mô tả trực quan và khoanh vùng vật thể...";
    const vnCaption = document.getElementById("scene-caption-vn");
    if (vnCaption) vnCaption.innerText = "";
    const chipsDiv = document.getElementById("scene-caption-chips");
    if (chipsDiv) chipsDiv.innerHTML = "";

    if (videoElement) {
        videoElement.style.display = "block";
    }
    activeMediaType = "camera";

    const scanBtn = document.getElementById("btn-scan-frame");
    if (scanBtn) {
        scanBtn.disabled = !isCameraActive;
        if (isCameraActive) scanBtn.classList.add("pulse-ready");
        else scanBtn.classList.remove("pulse-ready");
    }

    showSceneStatus("Đã xóa ảnh hiện tại. Sẵn sàng quét ảnh mới hoặc chụp từ camera.");
}

// Xử lý tải tệp ảnh/video
function handleMediaFileUpload(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) return;

    if (file.size > 25 * 1024 * 1024) {
        alert("Dung lượng tệp vượt quá 25MB. Vui lòng chọn tệp nhỏ hơn.");
        return;
    }

    const fileType = file.type;
    const isVideo = fileType.startsWith("video/");
    const isImage = fileType.startsWith("image/");

    if (!isVideo && !isImage) {
        alert("Định dạng tệp không được hỗ trợ. Vui lòng chọn ảnh JPG/PNG/WEBP hoặc video MP4/WEBM.");
        return;
    }

    // Tắt camera stream nếu đang chạy
    if (isCameraActive) toggleCamera();

    const fileUrl = URL.createObjectURL(file);
    const scanBtn = document.getElementById("btn-scan-frame");

    if (isImage) {
        activeMediaType = "image";
        if (uploadedVideoElement) uploadedVideoElement.style.display = "none";
        if (videoElement) videoElement.style.display = "none";
        if (uploadedImageElement) {
            uploadedImageElement.src = fileUrl;
            uploadedImageElement.style.display = "block";
            uploadedImageElement.onload = () => {
                syncCanvasDimensions();
                clearCanvas();
                showSceneStatus(`Đã tải ảnh "${file.name}". Bấm [Bắt Đầu Quét Ảnh] để phân tích.`);
                if (scanBtn) {
                    scanBtn.disabled = false;
                    scanBtn.classList.add("pulse-ready");
                }
            };
        }
    } else if (isVideo) {
        activeMediaType = "video";
        if (uploadedImageElement) uploadedImageElement.style.display = "none";
        if (videoElement) videoElement.style.display = "none";
        if (uploadedVideoElement) {
            uploadedVideoElement.src = fileUrl;
            uploadedVideoElement.style.display = "block";
            uploadedVideoElement.onloadedmetadata = () => {
                syncCanvasDimensions();
                clearCanvas();
                showSceneStatus(`Đã tải video "${file.name}". Dừng tại khung hình cần quét rồi bấm [Bắt Đầu Quét Ảnh].`);
                if (scanBtn) {
                    scanBtn.disabled = false;
                    scanBtn.classList.add("pulse-ready");
                }
            };
        }
    }
}

function closeUploadedMedia(reactivateCam = true) {
    if (uploadedImageElement) {
        uploadedImageElement.style.display = "none";
        uploadedImageElement.src = "";
    }
    if (uploadedVideoElement) {
        uploadedVideoElement.pause();
        uploadedVideoElement.style.display = "none";
        uploadedVideoElement.src = "";
    }
    if (videoElement) {
        videoElement.style.display = "block";
    }
    activeMediaType = "camera";
    clearCanvas();
    detectedObjects = [];
    renderLexiconTable([]);
    const scanBtn = document.getElementById("btn-scan-frame");
    if (scanBtn) scanBtn.disabled = !isCameraActive;

    if (reactivateCam && !isCameraActive) {
        toggleCamera();
    }
}

function handleViewportDragOver(e) {
    e.preventDefault();
    const wp = document.getElementById("viewport-wrapper");
    if (wp) wp.style.borderColor = "var(--neon-cyan)";
}

function handleViewportDragLeave(e) {
    e.preventDefault();
    const wp = document.getElementById("viewport-wrapper");
    if (wp) wp.style.borderColor = "rgba(56, 189, 248, 0.4)";
}

function handleViewportDrop(e) {
    e.preventDefault();
    handleViewportDragLeave(e);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleMediaFileUpload({ target: { files: e.dataTransfer.files } });
    }
}

// =============================================================================
// 5. ĐIỀU KHIỂN CHẾ ĐỘ QUÉT & ĐỘ SÂU CHI TIẾT
// =============================================================================
function setScanMode(mode) {
    scanMode = mode;
    const fullBtn = document.getElementById("scan-mode-full-btn");
    const reticleBtn = document.getElementById("scan-mode-reticle-btn");
    const reticleEl = document.getElementById("target-reticle");
    const zoomDock = document.getElementById("reticle-zoom-dock");
    const hint = document.getElementById("scan-mode-hint");

    if (mode === "reticle") {
        isReticleActive = true;
        if (fullBtn) fullBtn.classList.remove("active");
        if (reticleBtn) reticleBtn.classList.add("active");
        if (reticleEl) reticleEl.style.display = "flex";
        if (zoomDock) zoomDock.style.display = "flex";
        if (hint) hint.innerText = "Kéo thả vòng đỏ vào vật thể để quét tiêu điểm tập trung";
    } else {
        isReticleActive = false;
        if (fullBtn) fullBtn.classList.add("active");
        if (reticleBtn) reticleBtn.classList.remove("active");
        if (reticleEl) reticleEl.style.display = "none";
        if (zoomDock) zoomDock.style.display = "none";
        if (hint) hint.innerText = "Quét toàn bộ khung hình ảnh / camera";
    }
    redrawCanvas();
}

function setGranularityMode(granularity) {
    granularityMode = granularity;
    const basicBtn = document.getElementById("granularity-basic-btn");
    const deepBtn = document.getElementById("granularity-deep-btn");

    if (granularity === "deep") {
        if (basicBtn) basicBtn.classList.remove("active");
        if (deepBtn) deepBtn.classList.add("active");
    } else {
        if (basicBtn) basicBtn.classList.add("active");
        if (deepBtn) deepBtn.classList.remove("active");
    }

    // Nếu đã có kết quả quét trước đó, tự động quét lại theo mức độ mới
    if (detectedObjects.length > 0) {
        captureAndScan();
    }
}

function setReticleDiameter(val) {
    reticleRadius = Math.max(18, Math.min(110, parseInt(val) / 2));
    const reticleEl = document.getElementById("target-reticle");
    const textEl = document.getElementById("reticle-size-text");
    if (reticleEl) {
        reticleEl.style.width = (reticleRadius * 2) + "px";
        reticleEl.style.height = (reticleRadius * 2) + "px";
    }
    if (textEl) textEl.innerText = (reticleRadius * 2) + "px";
    redrawCanvas();
}

// Cấu hình tương tác kéo thả & thu phóng vòng đỏ
function setupReticleInteractions() {
    const reticle = document.getElementById("target-reticle");
    const resizeHandle = document.getElementById("reticle-resize-handle");
    const viewport = document.getElementById("viewport-wrapper");
    if (!reticle || !viewport) return;

    // Kéo di chuyển vòng đỏ
    reticle.addEventListener("mousedown", (e) => {
        if (e.target === resizeHandle || resizeHandle.contains(e.target)) return;
        isDraggingReticle = true;
        e.preventDefault();
    });

    // Kéo resize vòng đỏ
    if (resizeHandle) {
        resizeHandle.addEventListener("mousedown", (e) => {
            isResizingReticle = true;
            e.stopPropagation();
            e.preventDefault();
        });
    }

    window.addEventListener("mousemove", (e) => {
        if (!isDraggingReticle && !isResizingReticle) return;
        const rect = viewport.getBoundingClientRect();

        if (isDraggingReticle) {
            const clientX = Math.max(rect.left, Math.min(rect.right, e.clientX));
            const clientY = Math.max(rect.top, Math.min(rect.bottom, e.clientY));
            const normX = (clientX - rect.left) / rect.width;
            const normY = (clientY - rect.top) / rect.height;

            reticleNormPos = { x: normX, y: normY };
            reticle.style.left = (normX * 100) + "%";
            reticle.style.top = (normY * 100) + "%";
        } else if (isResizingReticle) {
            const centerX = rect.left + reticleNormPos.x * rect.width;
            const centerY = rect.top + reticleNormPos.y * rect.height;
            const dist = Math.hypot(e.clientX - centerX, e.clientY - centerY);
            setReticleDiameter(Math.round(dist * 2));
            const slider = document.getElementById("reticle-size-slider");
            if (slider) slider.value = Math.round(dist * 2);
        }
    });

    window.addEventListener("mouseup", () => {
        isDraggingReticle = false;
        isResizingReticle = false;
    });

    // Cuộn chuột trên vòng đỏ để zoom
    reticle.addEventListener("wheel", (e) => {
        e.preventDefault();
        const delta = e.deltaY < 0 ? 10 : -10;
        const newD = Math.max(35, Math.min(220, reticleRadius * 2 + delta));
        setReticleDiameter(newD);
        const slider = document.getElementById("reticle-size-slider");
        if (slider) slider.value = newD;
    }, { passive: false });
}

// =============================================================================
// 6. CHỤP KHUNG HÌNH & GỌI API QUÉT THỊ GIÁC (VISION INFERENCE)
// =============================================================================
async function captureAndScan() {
    if (isProcessingFrame) return;

    const scanBtn = document.getElementById("btn-scan-frame");
    const scanLaser = document.getElementById("scan-laser");
    const maxObjects = parseInt(document.getElementById("max-objects-slider").value) || 10;
    const threshold = parseFloat(document.getElementById("threshold-slider").value) || 0.10;

    // Trích xuất Base64 Frame
    let imageBase64 = null;
    if (activeMediaType === "camera" && videoElement && videoElement.videoWidth > 0) {
        const offscreen = document.createElement("canvas");
        offscreen.width = videoElement.videoWidth;
        offscreen.height = videoElement.videoHeight;
        const ctx = offscreen.getContext("2d");
        if (currentCameraFacing === "user") {
            ctx.translate(offscreen.width, 0);
            ctx.scale(-1, 1);
        }
        ctx.drawImage(videoElement, 0, 0);
        imageBase64 = offscreen.toDataURL("image/jpeg", 0.92);
    } else if (activeMediaType === "image" && uploadedImageElement && uploadedImageElement.naturalWidth > 0) {
        const offscreen = document.createElement("canvas");
        offscreen.width = uploadedImageElement.naturalWidth;
        offscreen.height = uploadedImageElement.naturalHeight;
        const ctx = offscreen.getContext("2d");
        ctx.drawImage(uploadedImageElement, 0, 0);
        imageBase64 = offscreen.toDataURL("image/jpeg", 0.92);
    } else if (activeMediaType === "video" && uploadedVideoElement && uploadedVideoElement.videoWidth > 0) {
        const offscreen = document.createElement("canvas");
        offscreen.width = uploadedVideoElement.videoWidth;
        offscreen.height = uploadedVideoElement.videoHeight;
        const ctx = offscreen.getContext("2d");
        ctx.drawImage(uploadedVideoElement, 0, 0);
        imageBase64 = offscreen.toDataURL("image/jpeg", 0.92);
    }

    if (!imageBase64) {
        alert("Chưa có khung hình để quét. Hãy bật Camera hoặc tải một bức ảnh lên.");
        return;
    }

    // Tính toán Reticle ROI chuẩn xác ánh xạ theo kích thước hiển thị thực của tệp ảnh (Letterbox-Aware)
    let reticleRoi = null;
    if (scanMode === "reticle" && canvasElement) {
        const rect = getMediaDisplayRect();
        const rxCenter = reticleNormPos.x * canvasElement.clientWidth;
        const ryCenter = reticleNormPos.y * canvasElement.clientHeight;

        const normX = (rxCenter - rect.x) / Math.max(1, rect.w);
        const normY = (ryCenter - rect.y) / Math.max(1, rect.h);
        const normRx = reticleRadius / Math.max(1, rect.w);
        const normRy = reticleRadius / Math.max(1, rect.h);

        reticleRoi = [
            Math.max(0.0, Math.min(1.0, normX - normRx)),
            Math.max(0.0, Math.min(1.0, normY - normRy)),
            Math.max(0.0, Math.min(1.0, normX + normRx)),
            Math.max(0.0, Math.min(1.0, normY + normRy))
        ];
    }

    // Hiển thị hiệu ứng quét laser
    isProcessingFrame = true;
    if (scanBtn) {
        scanBtn.disabled = true;
        scanBtn.classList.remove("pulse-ready");
        scanBtn.querySelector("span:last-child").innerText = "Đang Nhận Diện...";
    }
    if (scanLaser) scanLaser.style.display = "block";

    const startTime = performance.now();

    try {
        const queryHintInput = document.getElementById("target-query-hint");
        const queryHint = queryHintInput ? queryHintInput.value.trim() : "";

        const payload = {
            image: imageBase64,
            scan_mode: scanMode,
            granularity: granularityMode === "basic" ? "macro" : "all",
            threshold: threshold,
            max_results: maxObjects,
            reticle_roi: reticleRoi
        };
        if (queryHint) {
            payload.target_category = queryHint;
            payload.custom_queries = [queryHint];
        }

        const response = await fetch("/api/vision/scan", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const result = await response.json();
        const latencyMs = Math.round(performance.now() - startTime);

        // Cập nhật HUD Latency
        const latencyHud = document.getElementById("latency-hud");
        if (latencyHud) latencyHud.querySelector("span").innerText = `Suy luận: ${latencyMs} ms`;

        if (result.status === "success") {
            detectedObjects = result.detected_parts || [];

            // Sắp xếp tọa độ từ trên xuống dưới, từ trái qua phải để đánh số #1..#N logic
            detectedObjects.sort((a, b) => {
                const boxA = a.normalized_box;
                const boxB = b.normalized_box;
                return (boxA.ymin * 2 + boxA.xmin) - (boxB.ymin * 2 + boxB.xmin);
            });

            // Đồng bộ Canvas & Render Bảng từ vựng
            syncCanvasDimensions();
            redrawCanvas();
            renderLexiconTable(detectedObjects);

            // Cập nhật mô tả bối cảnh & câu mô tả ngắn gọn về bức ảnh và vật thể (AI Visual Narrative)
            const sceneInfo = result.scene_info || {};
            const caption = result.context_caption || result.academic_caption || {};
            showSceneStatus(
                caption.en || `Visual analysis completed with ${detectedObjects.length} objects localized.`,
                caption.vn || sceneInfo.scene_vn || "",
                caption.key_details || []
            );

            // Cập nhật Badge đếm
            updateObjectCountBadges(detectedObjects.length);
        } else {
            console.warn("Lỗi nhận diện:", result.message);
            showSceneStatus("Không nhận diện được vật thể nào rõ ràng trong khung hình.", "Hãy điều chỉnh độ nhạy hoặc thử góc chụp rõ hơn.");
            detectedObjects = [];
            clearCanvas();
            renderLexiconTable([]);
            updateObjectCountBadges(0);
        }
    } catch (err) {
        console.error("Lỗi gọi API /api/vision/scan:", err);
        showSceneStatus("Lỗi kết nối máy chủ khi quét ảnh.", "");
    } finally {
        isProcessingFrame = false;
        if (scanBtn) {
            scanBtn.disabled = false;
            scanBtn.querySelector("span:last-child").innerText = "Bắt Đầu Quét Ảnh";
        }
        if (scanLaser) scanLaser.style.display = "none";
    }
}

// =============================================================================
// 7. KHOANH VÙNG VẬT THỂ TRỰC TIẾP LÊN ẢNH (CANVAS BOUNDING BOX RENDERER)
// =============================================================================
function syncCanvasDimensions() {
    if (!canvasElement) return;
    const wp = document.getElementById("viewport-wrapper");
    if (!wp) return;

    const width = wp.clientWidth;
    const height = wp.clientHeight;

    if (canvasElement.width !== width || canvasElement.height !== height) {
        canvasElement.width = width;
        canvasElement.height = height;
    }
}

function getMediaDisplayRect() {
    if (!canvasElement) return { x: 0, y: 0, w: 0, h: 0 };
    const cw = canvasElement.width;
    const ch = canvasElement.height;

    let mediaW = cw;
    let mediaH = ch;

    if (activeMediaType === "image" && uploadedImageElement && uploadedImageElement.naturalWidth > 0) {
        mediaW = uploadedImageElement.naturalWidth;
        mediaH = uploadedImageElement.naturalHeight;
    } else if (activeMediaType === "video" && uploadedVideoElement && uploadedVideoElement.videoWidth > 0) {
        mediaW = uploadedVideoElement.videoWidth;
        mediaH = uploadedVideoElement.videoHeight;
    } else if (activeMediaType === "camera" && videoElement && videoElement.videoWidth > 0) {
        mediaW = videoElement.videoWidth;
        mediaH = videoElement.videoHeight;
    }

    if (activeMediaType === "camera") {
        // Camera sử dụng object-fit: cover
        const scale = Math.max(cw / mediaW, ch / mediaH);
        const w = mediaW * scale;
        const h = mediaH * scale;
        const x = (cw - w) / 2;
        const y = (ch - h) / 2;
        return { x, y, w, h };
    } else {
        // Ảnh/video upload sử dụng object-fit: contain (căn giữa có letterbox padding)
        const scale = Math.min(cw / mediaW, ch / mediaH);
        const w = mediaW * scale;
        const h = mediaH * scale;
        const x = (cw - w) / 2;
        const y = (ch - h) / 2;
        return { x, y, w, h };
    }
}

function clearCanvas() {
    if (canvasCtx && canvasElement) {
        canvasCtx.clearRect(0, 0, canvasElement.width, canvasElement.height);
    }
}

function redrawCanvas() {
    clearCanvas();
    if (!canvasCtx || !canvasElement || detectedObjects.length === 0) return;

    const rect = getMediaDisplayRect();

    detectedObjects.forEach((obj, index) => {
        const norm = obj.normalized_box;
        if (!norm) return;

        const x = rect.x + norm.xmin * rect.w;
        const y = rect.y + norm.ymin * rect.h;
        const w = (norm.xmax - norm.xmin) * rect.w;
        const h = (norm.ymax - norm.ymin) * rect.h;

        const isHovered = (index === hoveredObjectIndex);
        const isSelected = (index === selectedObjectIndex);

        // Xác định bảng màu neon sắc nét
        let borderColor = "#38bdf8"; // Xanh Cyan mặc định cho Objects
        let fillColor = "rgba(56, 189, 248, 0.08)";

        if (obj.domain === "creatures") {
            borderColor = "#4ade80"; // Xanh lá cho hoa quả / sinh vật
            fillColor = "rgba(74, 222, 128, 0.08)";
        } else if (obj.tier === "micro" || obj.tier === "functional") {
            borderColor = "#fbbf24"; // Vàng hổ phách cho bộ phận con
            fillColor = "rgba(251, 191, 36, 0.08)";
        }

        if (isHovered || isSelected) {
            borderColor = "#f43f5e"; // Đỏ neon rực rỡ khi được chọn/hover
            fillColor = "rgba(244, 63, 94, 0.18)";
        }

        canvasCtx.save();

        // 1. Vẽ vùng đổ bóng phát sáng (Neon Glow)
        canvasCtx.shadowColor = borderColor;
        canvasCtx.shadowBlur = (isHovered || isSelected) ? 18 : 8;

        // 2. Vẽ hình chữ nhật Bounding Box bo góc 6px
        canvasCtx.beginPath();
        drawRoundedRect(canvasCtx, x, y, w, h, 6);
        canvasCtx.lineWidth = (isHovered || isSelected) ? 3.5 : 2;
        canvasCtx.strokeStyle = borderColor;
        canvasCtx.fillStyle = fillColor;
        canvasCtx.fill();
        canvasCtx.stroke();
        canvasCtx.shadowBlur = 0; // Tắt shadow cho chữ rõ nét

        // 3. Vẽ Huy hiệu nhãn [#N TÊN_TỪ /ipa/ TỶ LỆ %] tại góc trên bên trái của Bounding Box
        const wordPart = `#${index + 1} ${obj.word.toUpperCase()}`;
        const ipaPart = obj.ipa ? ` ${obj.ipa}` : "";
        const confPart = ` ${Math.round(obj.confidence * 100)}%`;

        canvasCtx.font = "bold 11px system-ui, -apple-system, sans-serif";
        const wordMetrics = canvasCtx.measureText(wordPart);
        canvasCtx.font = "italic 11px monospace";
        const ipaMetrics = ipaPart ? canvasCtx.measureText(ipaPart) : { width: 0 };
        canvasCtx.font = "bold 10px monospace";
        const confMetrics = canvasCtx.measureText(confPart);

        const tagW = wordMetrics.width + ipaMetrics.width + confMetrics.width + 18;
        const tagH = 24;

        let tagY = y - tagH;
        if (tagY < 4) tagY = y + 4; // Tránh tràn khỏi mép trên

        // Nền huy hiệu nhãn bo góc
        canvasCtx.fillStyle = (isHovered || isSelected) ? "rgba(244, 63, 94, 0.95)" : "rgba(15, 23, 42, 0.94)";
        canvasCtx.beginPath();
        drawRoundedRect(canvasCtx, x, tagY, tagW, tagH, 5);
        canvasCtx.fill();
        canvasCtx.strokeStyle = borderColor;
        canvasCtx.lineWidth = 1.2;
        canvasCtx.stroke();

        // Chữ nhãn đa tầng màu sắc (Trắng từ vựng - Vàng hổ phách phiên âm IPA - Xanh Cyan độ tin cậy)
        let curX = x + 8;
        canvasCtx.textBaseline = "middle";
        const textMidY = tagY + tagH / 2;

        // 1. Từ vựng tiếng Anh
        canvasCtx.font = "bold 11px system-ui, -apple-system, sans-serif";
        canvasCtx.fillStyle = "#ffffff";
        canvasCtx.fillText(wordPart, curX, textMidY);
        curX += wordMetrics.width;

        // 2. Phiên âm chuẩn IPA (Tự động quét & hiển thị chuẩn xác)
        if (ipaPart) {
            canvasCtx.font = "italic 11px monospace";
            canvasCtx.fillStyle = (isHovered || isSelected) ? "#ffffff" : "#fef08a"; // Vàng sáng nổi bật cho IPA
            canvasCtx.fillText(ipaPart, curX, textMidY);
            curX += ipaMetrics.width;
        }

        // 3. Tỷ lệ phần trăm tin cậy
        canvasCtx.font = "bold 10px monospace";
        canvasCtx.fillStyle = (isHovered || isSelected) ? "rgba(255,255,255,0.9)" : "#38bdf8";
        canvasCtx.fillText(confPart, curX, textMidY);
        canvasCtx.textBaseline = "alphabetic";

        // Chấm tròn tâm vật thể (Center Target Dot)
        const cx = x + w / 2;
        const cy = y + h / 2;
        canvasCtx.beginPath();
        canvasCtx.arc(cx, cy, 3, 0, Math.PI * 2);
        canvasCtx.fillStyle = borderColor;
        canvasCtx.fill();

        canvasCtx.restore();
    });
}

function drawRoundedRect(ctx, x, y, width, height, radius) {
    ctx.moveTo(x + radius, y);
    ctx.lineTo(x + width - radius, y);
    ctx.quadraticCurveTo(x + width, y, x + width, y + radius);
    ctx.lineTo(x + width, y + height - radius);
    ctx.quadraticCurveTo(x + width, y + height, x + width - radius, y + height);
    ctx.lineTo(x + radius, y + height);
    ctx.quadraticCurveTo(x, y + height, x, y + height - radius);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.closePath();
}

// Bắt sự kiện rê chuột & nhấp chuột vào Hộp bao trên Canvas
function setupCanvasListeners() {
    if (!canvasElement) return;

    canvasElement.addEventListener("mousemove", (e) => {
        const c_rect = canvasElement.getBoundingClientRect();
        const mouseX = e.clientX - c_rect.left;
        const mouseY = e.clientY - c_rect.top;

        const rect = getMediaDisplayRect();

        let foundIdx = -1;
        for (let i = detectedObjects.length - 1; i >= 0; i--) {
            const norm = detectedObjects[i].normalized_box;
            if (!norm) continue;
            const x = rect.x + norm.xmin * rect.w;
            const y = rect.y + norm.ymin * rect.h;
            const w = (norm.xmax - norm.xmin) * rect.w;
            const h = (norm.ymax - norm.ymin) * rect.h;

            if (mouseX >= x && mouseX <= x + w && mouseY >= y && mouseY <= y + h) {
                foundIdx = i;
                break;
            }
        }

        if (foundIdx !== hoveredObjectIndex) {
            hoveredObjectIndex = foundIdx;
            redrawCanvas();
            highlightTableRow(foundIdx);
        }
    });

    canvasElement.addEventListener("mouseleave", () => {
        if (hoveredObjectIndex !== -1) {
            hoveredObjectIndex = -1;
            redrawCanvas();
            highlightTableRow(-1);
        }
    });

    canvasElement.addEventListener("click", (e) => {
        if (hoveredObjectIndex !== -1) {
            selectObject(hoveredObjectIndex);
        }
    });
}

// =============================================================================
// 8. BẢNG TỪ VỰNG & TƯƠNG TÁC HAI CHIỀU (SPLIT-VIEW LEXICON TABLE)
// =============================================================================
function renderLexiconTable(items) {
    const tbody = document.getElementById("lexicon-tbody");
    if (!tbody) return;

    if (!items || items.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="5" style="text-align: center; color: #64748b; padding: 36px 14px; font-style: italic;">
                    Chưa có vật thể nào được quét.<br>Hãy bấm <b>[Bắt Đầu Quét Ảnh]</b> để hệ thống khoanh vùng và sinh từ vựng trực quan.
                </td>
            </tr>
        `;
        return;
    }

    let html = "";
    items.forEach((obj, idx) => {
        const cefr = (obj.cefr || "A2").toUpperCase();
        const confPct = Math.round((obj.confidence || 0.8) * 100);
        const isLearned = !!obj.is_learned;

        html += `
            <tr class="lexicon-row" id="lex-row-${idx}"
                onmouseenter="handleRowMouseEnter(${idx})"
                onmouseleave="handleRowMouseLeave(${idx})"
                onclick="selectObject(${idx})">
                <td style="text-align: center;">
                    <span class="tag-number">#${idx + 1}</span>
                </td>
                <td>
                    <div style="font-weight: 800; color: #fff; font-size: 13.5px; letter-spacing: 0.3px;">
                        ${escapeHtml(obj.word.toUpperCase())}
                    </div>
                    <div style="font-size: 11px; color: #94a3b8; font-family: var(--text-mono); margin-top: 2px;">
                        ${escapeHtml(obj.ipa || "")}
                    </div>
                </td>
                <td>
                    <div style="font-size: 12.5px; color: #fef08a; font-weight: 600;">
                        ${escapeHtml(obj.meaning || "")}
                    </div>
                    <div style="margin-top: 4px;">
                        <span class="cefr-badge cefr-${cefr.toLowerCase()}">${cefr}</span>
                    </div>
                </td>
                <td>
                    <div style="font-size: 11px; font-family: var(--text-mono); color: ${confPct < 25 ? '#f87171' : '#38bdf8'}; font-weight: 700;">
                        ${confPct}%
                    </div>
                    <div class="conf-bar-wrap">
                        <div class="conf-bar-fill" style="width: ${confPct}%; background: ${confPct < 25 ? '#ef4444' : 'linear-gradient(90deg, #0284c7, #38bdf8)'};"></div>
                    </div>
                    ${confPct < 25 ? `<div style="font-size: 9.5px; color: #f87171; font-weight: 700; margin-top: 2px;">Chưa chắc • Bấm sửa</div>` : ''}
                </td>
                <td style="text-align: center;">
                    <div style="display: flex; gap: 6px; justify-content: center; align-items: center;">
                        <button type="button" class="row-action-btn" title="Nghe phát âm bản xứ" onclick="event.stopPropagation(); speakWord('${escapeJsString(obj.word)}')">
                            ${SVG_ICONS.speaker}
                        </button>
                        <button type="button" class="row-action-btn" title="Sửa nhãn đúng nếu AI nhận diện sai (Dạy hệ thống tự học vĩnh viễn)" onclick="event.stopPropagation(); openCorrectLabelModal(${idx})">
                            ${SVG_ICONS.edit}
                        </button>
                        <button type="button" class="row-action-btn" id="btn-save-row-${idx}" title="${isLearned ? 'Đã có trong kho SRS' : 'Lưu vào kho từ vựng SRS'}" onclick="event.stopPropagation(); saveWordFromRow(${idx})">
                            ${isLearned ? SVG_ICONS.savedCheck : SVG_ICONS.save}
                        </button>
                    </div>
                </td>
            </tr>
        `;
    });

    tbody.innerHTML = html;
}

// Hover từ Hàng bảng sang Ảnh
function handleRowMouseEnter(idx) {
    hoveredObjectIndex = idx;
    redrawCanvas();
}

function handleRowMouseLeave(idx) {
    if (hoveredObjectIndex === idx) {
        hoveredObjectIndex = -1;
        redrawCanvas();
    }
}

// Highlight hàng trong bảng khi hover từ Ảnh
function highlightTableRow(idx) {
    const rows = document.querySelectorAll(".lexicon-row");
    rows.forEach((r, i) => {
        if (i === idx) {
            r.classList.add("is-active-highlight");
            r.scrollIntoView({ behavior: "smooth", block: "nearest" });
        } else {
            r.classList.remove("is-active-highlight");
        }
    });
}

// Nhấp chọn vật thể
function selectObject(idx) {
    selectedObjectIndex = idx;
    redrawCanvas();
    highlightTableRow(idx);

    const obj = detectedObjects[idx];
    if (obj) {
        speakWord(obj.word);
    }
}

// Lọc nhanh trong bảng từ vựng
function filterLexiconTable(query) {
    const q = (query || "").trim().toLowerCase();
    const rows = document.querySelectorAll(".lexicon-row");
    rows.forEach((row, idx) => {
        const obj = detectedObjects[idx];
        if (!obj) return;
        const match = obj.word.toLowerCase().includes(q) ||
                      (obj.meaning && obj.meaning.toLowerCase().includes(q)) ||
                      (obj.cefr && obj.cefr.toLowerCase().includes(q));
        row.style.display = match ? "" : "none";
    });
}

// =============================================================================
// 9. PHÁT ÂM TTS & LƯU TỪ VỰNG VÀO KHO SRS
// =============================================================================
function speakWord(word) {
    if (!word || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(word);
    utterance.lang = "en-US";
    utterance.rate = 0.9;
    window.speechSynthesis.speak(utterance);
}

async function saveWordFromRow(idx) {
    const obj = detectedObjects[idx];
    if (!obj) return;

    const btn = document.getElementById(`btn-save-row-${idx}`);
    try {
        const payload = {
            word: obj.word,
            meaning: obj.meaning,
            ipa: obj.ipa,
            cefr: obj.cefr,
            source_type: "vision_scan",
            context_note: `Nhận diện từ ảnh qua hệ thống Thị giác máy tính (${obj.display_name || obj.word})`
        };

        const res = await fetch("/api/vision/save-vocab", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        if (data.status === "success") {
            obj.is_learned = true;
            if (btn) {
                btn.innerHTML = SVG_ICONS.savedCheck;
                btn.title = "Đã lưu vào kho SRS thành công!";
            }
            updateVaultCountBadge();
        } else {
            alert(data.message || "Không thể lưu từ vựng.");
        }
    } catch (err) {
        console.error("Lỗi lưu từ vựng:", err);
    }
}


// =============================================================================
// 11. ĐIỀU HƯỚNG WORKSPACE & TIỆN ÍCH
// =============================================================================
function switchWorkspace(wsName) {
    activeWorkspace = wsName;
    const scannerWs = document.getElementById("workspace-scanner");
    const vaultWs = document.getElementById("workspace-vault");
    const btnScanner = document.getElementById("ws-btn-scanner");
    const btnVault = document.getElementById("ws-btn-vault");

    if (wsName === "vault") {
        if (scannerWs) scannerWs.style.display = "none";
        if (vaultWs) vaultWs.style.display = "block";
        if (btnScanner) btnScanner.classList.remove("active");
        if (btnVault) btnVault.classList.add("active");
        loadUserVaultVocabularies();
    } else {
        if (scannerWs) scannerWs.style.display = "block";
        if (vaultWs) vaultWs.style.display = "none";
        if (btnScanner) btnScanner.classList.add("active");
        if (btnVault) btnVault.classList.remove("active");
        syncCanvasDimensions();
        redrawCanvas();
    }
}

async function loadUserVaultVocabularies() {
    const grid = document.getElementById("vault-word-grid");
    if (!grid) return;

    try {
        const res = await fetch("/api/vision/vault-words");
        const data = await res.json();

        if (data.status === "success" && data.words && data.words.length > 0) {
            updateVaultCountBadge(data.words.length);
            let html = "";
            data.words.forEach(w => {
                const cefr = (w.cefr || "A2").toUpperCase();
                html += `
                    <div style="background: rgba(15, 23, 42, 0.88); border: 1.5px solid rgba(56, 189, 248, 0.25); border-radius: 14px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; gap: 10px;">
                        <div>
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="font-size: 16px; font-weight: 800; color: #fff;">${escapeHtml(w.word.toUpperCase())}</span>
                                <span class="cefr-badge cefr-${cefr.toLowerCase()}">${cefr}</span>
                            </div>
                            <div style="font-size: 11.5px; color: #94a3b8; font-family: var(--text-mono); margin-top: 3px;">
                                ${escapeHtml(w.ipa || "")}
                            </div>
                            <div style="font-size: 13px; color: #fef08a; font-weight: 600; margin-top: 6px;">
                                ${escapeHtml(w.meaning || "")}
                            </div>
                        </div>
                        <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px dashed rgba(148, 163, 184, 0.2); padding-top: 8px;">
                            <span style="font-size: 11px; color: #64748b;">${escapeHtml(w.context_note || "Vision Scan")}</span>
                            <button type="button" class="row-action-btn" onclick="speakWord('${escapeJsString(w.word)}')">
                                ${SVG_ICONS.speaker}
                            </button>
                        </div>
                    </div>
                `;
            });
            grid.innerHTML = html;
        } else {
            grid.innerHTML = `
                <div style="color: #64748b; font-style: italic; text-align: center; grid-column: 1/-1; padding: 40px;">
                    Kho từ vựng thị giác đang trống.<br>Hãy quét ảnh và bấm nút lưu để nạp từ vào lộ trình SRS.
                </div>
            `;
            updateVaultCountBadge(0);
        }
    } catch (err) {
        console.error("Lỗi nạp kho từ vựng:", err);
    }
}

function updateObjectCountBadges(count) {
    const badge1 = document.getElementById("badge-detected-count");
    const badge2 = document.getElementById("detected-count-pill");
    const text = `${count} vật thể`;
    if (badge1) badge1.innerText = text;
    if (badge2) badge2.innerText = text;
}

function updateVaultCountBadge(count) {
    const badge = document.getElementById("badge-vault-count");
    if (badge && count !== undefined) {
        badge.innerText = `${count} từ đã lưu`;
    }
}

function showSceneStatus(enText, vnText = "", chips = []) {
    const enEl = document.getElementById("scene-caption-en");
    const vnEl = document.getElementById("scene-caption-vn");
    const chipsEl = document.getElementById("scene-caption-chips");

    if (enEl) enEl.innerText = enText || "";
    if (vnEl) vnEl.innerText = vnText ? vnText : "";

    if (chipsEl) {
        chipsEl.innerHTML = "";
        if (chips && chips.length > 0) {
            chips.forEach(chip => {
                const span = document.createElement("span");
                span.className = "tag-number";
                span.style.fontSize = "11px";
                span.style.padding = "2px 8px";
                span.style.cursor = "pointer";
                span.innerText = `# ${chip}`;
                span.title = `Click để làm nổi bật hộp bao ${chip} trên ảnh`;
                span.onclick = () => {
                    const foundIdx = detectedObjects.findIndex(o => o.word.toLowerCase() === chip.toLowerCase());
                    if (foundIdx !== -1) {
                        highlightLexiconRow(foundIdx);
                        focusCanvasBox(foundIdx);
                    }
                };
                chipsEl.appendChild(span);
            });
        }
    }
}

function focusCanvasBox(index) {
    if (index >= 0 && index < detectedObjects.length) {
        selectedObjectIndex = index;
        hoveredObjectIndex = index;
        redrawCanvas();
    }
}

function speakSceneCaption() {
    const enEl = document.getElementById("scene-caption-en");
    if (!enEl || !enEl.innerText) return;
    const text = enEl.innerText.trim();
    if (!text || text.startsWith("Sẵn sàng")) return;

    if (window.speechSynthesis) {
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.lang = "en-US";
        utterance.rate = 0.92;
        window.speechSynthesis.speak(utterance);
    }
}

function resetArena() {
    detectedObjects = [];
    hoveredObjectIndex = -1;
    selectedObjectIndex = -1;
    clearCanvas();
    renderLexiconTable([]);
    updateObjectCountBadges(0);
    showSceneStatus("Sẵn sàng phân tích ảnh. Hãy bật Camera hoặc bấm Tải Ảnh để sinh mô tả trực quan và khoanh vùng vật thể...", "", []);
}

function toggleFullscreenViewport() {
    const wp = document.getElementById("viewport-wrapper");
    if (!wp) return;
    if (!document.fullscreenElement) {
        wp.requestFullscreen().catch(err => console.warn(err));
    } else {
        document.exitFullscreen().catch(err => console.warn(err));
    }
}

function setupKeyboardShortcuts() {
    window.addEventListener("keydown", (e) => {
        if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
        if (e.key === "1") switchWorkspace("scanner");
        if (e.key === "2") switchWorkspace("vault");
        if (e.key === " " || e.key === "Enter") {
            const scanBtn = document.getElementById("btn-scan-frame");
            if (scanBtn && !scanBtn.disabled) {
                e.preventDefault();
                captureAndScan();
            }
        }
    });

    window.addEventListener("resize", () => {
        syncCanvasDimensions();
        redrawCanvas();
    });
}

// Vòng lặp Render & FPS Meter
function renderLoop(timestamp) {
    frameCount++;
    if (timestamp - lastFrameTime >= 1000) {
        currentFPS = Math.round((frameCount * 1000) / (timestamp - lastFrameTime));
        frameCount = 0;
        lastFrameTime = timestamp;
        const fpsHud = document.getElementById("fps-hud");
        if (fpsHud) fpsHud.querySelector("span").innerText = `FPS: ${currentFPS}`;
    }
    requestAnimationFrame(renderLoop);
}

// Xử lý XSS an toàn
function escapeHtml(str) {
    if (!str) return "";
    return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

function escapeJsString(str) {
    if (!str) return "";
    return String(str).replace(/'/g, "\\'").replace(/"/g, '\\"');
}

// =============================================================================
// 12. HIỆU CHỈNH NHÃN TỰ HỌC & ACTIVE LEARNING LOOP (FEW-SHOT AI OVERRIDE)
// =============================================================================
function openCorrectLabelModal(index) {
    if (index < 0 || index >= detectedObjects.length) return;
    editingObjectIndex = index;
    const obj = detectedObjects[index];

    const modal = document.getElementById("modal-correct-label");
    if (!modal) return;

    const prevInput = document.getElementById("correct-previous-label");
    const targetWordInput = document.getElementById("correct-target-word");
    const ipaInput = document.getElementById("correct-ipa");
    const ipaStatus = document.getElementById("correct-ipa-status");
    const meaningInput = document.getElementById("correct-meaning");
    const cefrSelect = document.getElementById("correct-cefr");
    const domainSelect = document.getElementById("correct-domain");

    if (prevInput) prevInput.value = `${obj.word.toUpperCase()} (${Math.round((obj.confidence || 0.2) * 100)}%)`;
    if (targetWordInput) {
        targetWordInput.value = "";
        targetWordInput.placeholder = `Ví dụ: enoki mushroom (thay thế cho ${obj.word})`;
    }
    if (ipaInput) {
        ipaInput.value = obj.ipa || "";
    }
    if (ipaStatus) {
        ipaStatus.innerText = obj.ipa ? "Đã sẵn sàng phiên âm" : "Tự động quét IPA";
        ipaStatus.style.color = "#4ade80";
    }
    if (meaningInput) {
        meaningInput.value = "";
        meaningInput.placeholder = `Nghĩa tiếng Việt (ví dụ: Nấm kim châm)`;
    }
    if (cefrSelect) cefrSelect.value = obj.cefr || "B1";
    if (domainSelect) domainSelect.value = obj.domain || "creatures";

    // Cắt và hiển thị ảnh crop của vật thể đang sửa
    const previewCanvas = document.getElementById("crop-preview-canvas");
    if (previewCanvas && obj.normalized_box) {
        const cropCtx = previewCanvas.getContext("2d");
        cropCtx.clearRect(0, 0, previewCanvas.width, previewCanvas.height);

        let sourceImg = null;
        if (activeMediaType === "image" && uploadedImageElement && uploadedImageElement.naturalWidth > 0) {
            sourceImg = uploadedImageElement;
        } else if (videoElement && videoElement.videoWidth > 0) {
            sourceImg = videoElement;
        }

        if (sourceImg) {
            const srcW = sourceImg.naturalWidth || sourceImg.videoWidth;
            const srcH = sourceImg.naturalHeight || sourceImg.videoHeight;
            const nb = obj.normalized_box;
            const sx = nb.xmin * srcW;
            const sy = nb.ymin * srcH;
            const sw = (nb.xmax - nb.xmin) * srcW;
            const sh = (nb.ymax - nb.ymin) * srcH;
            cropCtx.drawImage(sourceImg, sx, sy, sw, sh, 0, 0, previewCanvas.width, previewCanvas.height);
        }
    }

    modal.style.display = "flex";
    if (targetWordInput) setTimeout(() => targetWordInput.focus(), 60);
}

function closeCorrectLabelModal() {
    const modal = document.getElementById("modal-correct-label");
    if (modal) modal.style.display = "none";
    editingObjectIndex = -1;
}

function getActiveFrameBase64() {
    const offscreen = document.createElement("canvas");
    if (activeMediaType === "image" && uploadedImageElement && uploadedImageElement.naturalWidth > 0) {
        offscreen.width = uploadedImageElement.naturalWidth;
        offscreen.height = uploadedImageElement.naturalHeight;
        offscreen.getContext("2d").drawImage(uploadedImageElement, 0, 0);
        return offscreen.toDataURL("image/jpeg", 0.92);
    } else if (videoElement && videoElement.videoWidth > 0) {
        offscreen.width = videoElement.videoWidth;
        offscreen.height = videoElement.videoHeight;
        const ctx = offscreen.getContext("2d");
        if (currentCameraFacing === "user") {
            ctx.translate(offscreen.width, 0);
            ctx.scale(-1, 1);
        }
        ctx.drawImage(videoElement, 0, 0);
        return offscreen.toDataURL("image/jpeg", 0.92);
    }
    return null;
}

function speakTargetCorrectionWord() {
    const targetWordInput = document.getElementById("correct-target-word");
    const prevInput = document.getElementById("correct-previous-label");
    let word = targetWordInput ? targetWordInput.value.trim() : "";
    if (!word && prevInput) {
        word = prevInput.value.split(" ")[0].trim();
    }
    if (word) {
        speakWord(word);
    }
}

function setupCorrectionModalListeners() {
    const targetWordInput = document.getElementById("correct-target-word");
    if (!targetWordInput) return;

    let debounceTimer = null;
    targetWordInput.addEventListener("input", () => {
        clearTimeout(debounceTimer);
        const word = targetWordInput.value.trim().toLowerCase();
        const ipaInput = document.getElementById("correct-ipa");
        const ipaStatus = document.getElementById("correct-ipa-status");

        if (!word || word.length < 2) {
            if (ipaStatus) {
                ipaStatus.innerText = "Tự động quét IPA";
                ipaStatus.style.color = "#4ade80";
            }
            return;
        }

        if (ipaStatus) {
            ipaStatus.innerText = "Đang tra cứu IPA...";
            ipaStatus.style.color = "#38bdf8";
        }

        debounceTimer = setTimeout(async () => {
            try {
                const res = await fetch(`/api/vision/lookup-phonetic?word=${encodeURIComponent(word)}`);
                const data = await res.json();
                if (data.status === "success") {
                    if (ipaInput) ipaInput.value = data.ipa || "";
                    if (ipaStatus) {
                        ipaStatus.innerText = "Đã khớp IPA chuẩn";
                        ipaStatus.style.color = "#4ade80";
                    }

                    const meaningInput = document.getElementById("correct-meaning");
                    if (meaningInput && !meaningInput.value && data.meaning) {
                        meaningInput.value = data.meaning;
                    }

                    const cefrSelect = document.getElementById("correct-cefr");
                    if (cefrSelect && data.cefr) {
                        cefrSelect.value = data.cefr;
                    }

                    const domainSelect = document.getElementById("correct-domain");
                    if (domainSelect && data.domain) {
                        domainSelect.value = data.domain;
                    }
                } else {
                    if (ipaStatus) {
                        ipaStatus.innerText = "IPA ngoại suy";
                        ipaStatus.style.color = "#fbbf24";
                    }
                }
            } catch (err) {
                console.error("Lỗi tra cứu phiên âm:", err);
            }
        }, 220);
    });
}

async function submitLabelCorrection(event) {
    if (event) event.preventDefault();
    if (editingObjectIndex < 0 || editingObjectIndex >= detectedObjects.length) return;

    const targetWordInput = document.getElementById("correct-target-word");
    const ipaInput = document.getElementById("correct-ipa");
    const meaningInput = document.getElementById("correct-meaning");
    const cefrSelect = document.getElementById("correct-cefr");
    const domainSelect = document.getElementById("correct-domain");

    const correctedWord = targetWordInput ? targetWordInput.value.trim().toLowerCase() : "";
    if (!correctedWord) {
        alert("Vui lòng nhập từ tiếng Anh đúng!");
        return;
    }

    const ipa = ipaInput ? ipaInput.value.trim() : "";
    const meaning = meaningInput ? meaningInput.value.trim() : "";
    const cefr = cefrSelect ? cefrSelect.value : "B1";
    const domain = domainSelect ? domainSelect.value : "creatures";

    const obj = detectedObjects[editingObjectIndex];
    const prevWord = obj.word;

    // Lấy ảnh crop dạng base64
    let cropBase64 = null;
    const previewCanvas = document.getElementById("crop-preview-canvas");
    if (previewCanvas) {
        cropBase64 = previewCanvas.toDataURL("image/jpeg", 0.95);
    }
    if (!cropBase64) {
        cropBase64 = getActiveFrameBase64();
    }

    const saveBtn = document.getElementById("btn-save-correction");
    if (saveBtn) {
        saveBtn.disabled = true;
        saveBtn.innerHTML = `<span>Đang Lưu & Dạy AI...</span>`;
    }

    try {
        const res = await fetch("/api/vision/correct-label", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                image: cropBase64,
                corrected_word: correctedWord,
                previous_label: prevWord,
                ipa: ipa,
                meaning: meaning,
                cefr: cefr,
                domain: domain,
                box: obj.normalized_box
            })
        });

        const data = await res.json();
        if (data.status === "success") {
            // Cập nhật ngay lập tức đối tượng trong bảng và canvas
            obj.word = correctedWord;
            obj.ipa = data.ipa || ipa || obj.ipa;
            obj.meaning = data.meaning || meaning || obj.meaning;
            obj.cefr = cefr;
            obj.domain = domain;
            obj.confidence = 0.99; // 99% tin cậy vì người dùng đã hiệu chỉnh trực tiếp!

            redrawCanvas();
            renderLexiconTable(detectedObjects);
            closeCorrectLabelModal();

            showSceneStatus(`Đã lưu nhãn '${correctedWord.toUpperCase()}' ${obj.ipa || ''} vào bộ nhớ Few-Shot AI! Lần sau quét hệ thống sẽ tự động nhận diện với độ tin cậy 99%.`);
        } else {
            alert("Lỗi khi lưu hiệu chỉnh: " + (data.message || "Không xác định"));
        }
    } catch (err) {
        console.error("Lỗi submitLabelCorrection:", err);
        alert("Không thể kết nối đến máy chủ để lưu hiệu chỉnh: " + err.message);
    } finally {
        if (saveBtn) {
            saveBtn.disabled = false;
            saveBtn.innerHTML = `<span>Ghi Nhớ AI (100% Ưu Tiên)</span>`;
        }
    }
}
