import io
import requests
import numpy as np
import streamlit as st
import cv2
from PIL import Image
import matplotlib.pyplot as plt

# ----------------------
# Page setup
# ----------------------
st.set_page_config(page_title="Image Lab (Streamlit)", layout="wide")
st.title("🧪 Image Lab — Streamlit Demo")
st.caption("แอปตัวอย่าง: โหลดรูปจากอัปโหลด/เว็บแคม/URL → ประมวลผลภาพอย่างง่าย → ปรับพารามิเตอร์ได้ → แสดงผลลัพธ์และกราฟคุณสมบัติภาพ")

# ----------------------
# Helpers
# ----------------------
@st.cache_data(show_spinner=False)
def fetch_image_from_url(url: str) -> Image.Image:
    """ดาวน์โหลดภาพจาก URL และคืนค่าเป็น PIL.Image"""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; ImageLab/1.0)"}
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()
    data = io.BytesIO(r.content)
    img = Image.open(data).convert("RGB")
    return img


def pil_to_cv2(pil_img: Image.Image) -> np.ndarray:
    """PIL -> OpenCV (BGR)"""
    return cv2.cvtColor(np.array(pil_img.convert("RGB")), cv2.COLOR_RGB2BGR)


def cv2_to_pil(cv_img: np.ndarray) -> Image.Image:
    """OpenCV (BGR or GRAY) -> PIL (RGB)"""
    if len(cv_img.shape) == 2:  # GRAY
        cv_img = cv2.cvtColor(cv_img, cv2.COLOR_GRAY2RGB)
    else:
        cv_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
    return Image.fromarray(cv_img)


def img_stats(gray: np.ndarray) -> dict:
    """คำนวณสถิติพื้นฐานจากภาพระดับเทา"""
    mean_val = float(np.mean(gray))
    std_val = float(np.std(gray))
    # ใช้ Canny เบา ๆ เพื่อวัด edge density
    edges = cv2.Canny(gray, 100, 200)
    edge_density = float(np.count_nonzero(edges) / edges.size)
    return {
        "mean": mean_val,
        "std": std_val,
        "edge_density": edge_density,
    }


# ----------------------
# Sidebar: Source & Processing Controls
# ----------------------
st.sidebar.header("ตั้งค่า")
source = st.sidebar.radio(
    "แหล่งนำเข้ารูปภาพ",
    options=["อัปโหลดไฟล์", "เว็บแคม", "URL จากอินเทอร์เน็ต"],
)

input_img_pil: Image.Image | None = None

if source == "อัปโหลดไฟล์":
    up = st.sidebar.file_uploader(
        "อัปโหลดรูปภาพ",
        type=["png", "jpg", "jpeg", "webp", "bmp"],
        accept_multiple_files=False,
    )
    if up is not None:
        input_img_pil = Image.open(up).convert("RGB")

elif source == "เว็บแคม":
    cam = st.sidebar.camera_input("ถ่ายภาพด้วยเว็บแคม")
    if cam is not None:
        input_img_pil = Image.open(cam).convert("RGB")

else:  # URL
    url = st.sidebar.text_input("วางลิงก์รูปภาพ (URL)", value="")
    if url:
        try:
            input_img_pil = fetch_image_from_url(url)
        except Exception as e:
            st.sidebar.error(f"ไม่สามารถดึงรูปจาก URL ได้: {e}")

st.sidebar.divider()

mode = st.sidebar.selectbox(
    "โหมดประมวลผลภาพ",
    [
        "ไม่มี (แสดงภาพเดิม)",
        "ระดับสีเทา (Grayscale)",
        "เบลอ Gaussian",
        "ขอบภาพ (Canny Edge)",
        "Adaptive Threshold",
        "ปรับความสว่าง/คอนทราสต์",
        "เพิ่มคอนทราสต์เฉพาะที่ (CLAHE)",
    ],
)

# Parameters (conditionally shown)
params = {}
if mode == "เบลอ Gaussian":
    params["k"] = st.sidebar.slider("ขนาด Kernel (ต้องเป็นจำนวนคี่)", 1, 51, 5, step=2)
elif mode == "ขอบภาพ (Canny Edge)":
    params["t1"] = st.sidebar.slider("Threshold 1", 0, 500, 100)
    params["t2"] = st.sidebar.slider("Threshold 2", 0, 500, 200)
elif mode == "Adaptive Threshold":
    params["block"] = st.sidebar.slider("ขนาดบล็อก (คี่)", 3, 51, 11, step=2)
    params["C"] = st.sidebar.slider("ค่าชดเชย C", -20, 20, 2)
elif mode == "ปรับความสว่าง/คอนทราสต์":
    params["alpha"] = st.sidebar.slider("คอนทราสต์ (alpha)", 0.10, 3.00, 1.20, 0.05)
    params["beta"] = st.sidebar.slider("ความสว่าง (beta)", -100, 100, 10)
elif mode == "เพิ่มคอนทราสต์เฉพาะที่ (CLAHE)":
    params["clip"] = st.sidebar.slider("Clip Limit", 1.0, 10.0, 2.0, 0.1)
    params["tile"] = st.sidebar.slider("Tile Grid Size", 2, 16, 8)

st.sidebar.divider()
show_hist_on_processed = st.sidebar.checkbox("วาดกราฟจากภาพที่ประมวลผลแล้ว (แทนภาพต้นฉบับ)", value=False)

# ----------------------
# Main: Display & Process
# ----------------------
left, right = st.columns(2)

if input_img_pil is None:
    left.info("👈 เลือกแหล่งรูปภาพจากแถบด้านซ้าย (อัปโหลด, เว็บแคม, หรือ URL)")
else:
    # Convert to cv2 BGR
    cv_img = pil_to_cv2(input_img_pil)

    # Process
    processed: np.ndarray
    gray_for_stats = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)

    if mode == "ไม่มี (แสดงภาพเดิม)":
        processed = cv_img.copy()
    elif mode == "ระดับสีเทา (Grayscale)":
        processed = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
    elif mode == "เบลอ Gaussian":
        k = params.get("k", 5)
        processed = cv2.GaussianBlur(cv_img, (k, k), 0)
    elif mode == "ขอบภาพ (Canny Edge)":
        t1 = params.get("t1", 100)
        t2 = params.get("t2", 200)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        processed = cv2.Canny(gray, t1, t2)
    elif mode == "Adaptive Threshold":
        block = params.get("block", 11)
        C = params.get("C", 2)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        processed = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, block, C
        )
    elif mode == "ปรับความสว่าง/คอนทราสต์":
        alpha = params.get("alpha", 1.2)
        beta = params.get("beta", 10)
        processed = cv2.convertScaleAbs(cv_img, alpha=alpha, beta=beta)
    elif mode == "เพิ่มคอนทราสต์เฉพาะที่ (CLAHE)":
        clip = params.get("clip", 2.0)
        tile = params.get("tile", 8)
        lab = cv2.cvtColor(cv_img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=clip, tileGridSize=(tile, tile))
        l2 = clahe.apply(l)
        lab2 = cv2.merge([l2, a, b])
        processed = cv2.cvtColor(lab2, cv2.COLOR_LAB2BGR)
    else:
        processed = cv_img.copy()

    # Show images
    with left:
        st.subheader("ภาพต้นฉบับ")
        st.image(input_img_pil, use_container_width=True)

    with right:
        st.subheader("ผลลัพธ์หลังประมวลผล")
        st.image(cv2_to_pil(processed), use_container_width=True)

    # Stats & Download
    st.markdown("---")
    c1, c2, c3, c4 = st.columns([1, 1, 1, 2])
    stats = img_stats(gray_for_stats)
    c1.metric("Mean (Gray)", f"{stats['mean']:.1f}")
    c2.metric("Std (Gray)", f"{stats['std']:.1f}")
    c3.metric("Edge Density", f"{stats['edge_density']*100:.1f}%")

    # Download processed image
    out_pil = cv2_to_pil(processed)
    buf = io.BytesIO()
    out_pil.save(buf, format="PNG")
    c4.download_button(
        label="ดาวน์โหลดภาพผลลัพธ์ (PNG)",
        data=buf.getvalue(),
        file_name="processed.png",
        mime="image/png",
        use_container_width=True,
    )

    # ----------------------
    # Plot: Histogram
    # ----------------------
    st.subheader("กราฟคุณสมบัติภาพ: ฮิสโตแกรมความเข้มแสง")

    # เลือกภาพที่จะใช้สร้างกราฟ
    plot_img = processed if show_hist_on_processed else cv_img

    # เตรียมภาพสำหรับฮิสโตแกรม
    if len(plot_img.shape) == 2:  # GRAY
        gray = plot_img
        fig, ax = plt.subplots(figsize=(8, 3))
        ax.hist(gray.ravel(), bins=256, range=(0, 255))
        ax.set_xlim(0, 255)
        ax.set_xlabel("Intensity")
        ax.set_ylabel("Count")
        ax.set_title("Histogram (Grayscale)")
        st.pyplot(fig, use_container_width=True)
    else:
        # Color image: วาด 3 แชนแนล (RGB)
        rgb = cv2.cvtColor(plot_img, cv2.COLOR_BGR2RGB)
        fig, ax = plt.subplots(figsize=(8, 3))
        for i in range(3):
            hist = cv2.calcHist([rgb], [i], None, [256], [0, 256]).flatten()
            ax.plot(hist)
        ax.set_xlim(0, 255)
        ax.set_xlabel("Intensity")
        ax.set_ylabel("Count")
        ax.set_title("Histogram (RGB Channels)")
        st.pyplot(fig, use_container_width=True)

st.markdown(
    """
---
ℹ️ **วิธีใช้**
1) เลือกแหล่งรูปภาพทางซ้าย (อัปโหลด / เว็บแคม / URL)
2) เลือกโหมดประมวลผลและปรับพารามิเตอร์ใน Sidebar
3) ภาพผลลัพธ์และกราฟฮิสโตแกรมจะแสดงด้านขวา
"""
)
