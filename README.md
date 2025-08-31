# Image Lab – Streamlit Image Processing Demo

A lightweight Streamlit app to load an image (upload, webcam, or URL), apply simple image processing with adjustable parameters, preview results side-by-side, and visualize image properties with a histogram chart.

## Features

- **Multiple inputs**: upload file, capture from **webcam** (still image), or fetch from **URL**
- **Simple processing modes** with live controls:
  - None (show original)
  - Grayscale
  - Gaussian Blur *(kernel size slider)*
  - Canny Edge *(two threshold sliders)*
  - Adaptive Threshold *(block size & C sliders)*
  - Brightness / Contrast *(alpha & beta sliders)*
  - CLAHE local contrast *(clip limit & tile size)*
- **Side-by-side** original vs processed image preview
- **Basic metrics** (gray mean, std, edge density)
- **Download** processed image as PNG
- **Chart**: intensity histogram (grayscale or RGB channels), from original or processed image

---

## Requirements

- **Python 3.10+** (uses modern type hints like `X | None`)
- Packages:
  - `streamlit`, `opencv-python` *(or `opencv-python-headless` on servers)*,
  - `pillow`, `numpy`, `matplotlib`, `requests`

---

## Quickstart

### 1) Clone / open the project

Your structure might look like:
```
streamlit/
├─ app.py
├─ .gitignore
└─ venv_streamlit/   # (your virtual env, ignored by git)
```

### 2) Create & activate a virtual environment

**Windows (PowerShell)**
```powershell
py -m venv venv_streamlit
.env_streamlit\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

**macOS / Linux**
```bash
python3 -m venv venv_streamlit
source venv_streamlit/bin/activate
python -m pip install --upgrade pip
```

### 3) Install dependencies

```bash
# Desktop
pip install streamlit opencv-python pillow numpy matplotlib requests

# If you're on a headless server:
# pip install streamlit opencv-python-headless pillow numpy matplotlib requests
```

*(Optional)* lock versions:
```bash
pip freeze > requirements.txt
```

### 4) Run the app
```bash
streamlit run app.py
```
The app will open in your browser (default: http://localhost:8501).

---

## How to Use

1. **Pick an image source** in the left sidebar:
   - **Upload**: select a local file (`png`, `jpg`, `jpeg`, `webp`, `bmp`)
   - **Webcam**: capture a still image via your browser’s camera permissions
   - **URL**: paste a direct image link

2. **Choose a processing mode** and tune its parameters via sliders.

3. **Preview results**:
   - Left: Original image
   - Right: Processed image
   - Download the processed image with the provided button.

4. **Chart**:
   - See an **intensity histogram** below.
   - Toggle whether the histogram uses the original or processed image.

5. **Metrics**:
   - Mean (gray), Std (gray), and **edge density** are displayed under the previews.

---

## Notes & Tips

- **Webcam**: Streamlit’s `camera_input` captures a single image (not a live video stream).
- **URL fetching**: Make sure the link is directly accessible and returns an image (`.jpg`, `.png`, etc.).
- **OpenCV on servers**: Prefer `opencv-python-headless` on headless environments to avoid GUI library issues.
- **.gitignore**: Ensure your virtual environment is ignored (e.g., `venv_streamlit/`).  
  Example snippet:
  ```
  venv_streamlit/
  __pycache__/
  *.py[cod]
  .streamlit/secrets.toml
  .streamlit/credentials.toml
  ```

---

## Extending the App

To add a new processing mode:

1. Add the mode name to the `selectbox` options in the sidebar.
2. Define any parameters (sliders/inputs) under that condition.
3. Implement the processing branch to build the `processed` image.
4. Return/convert using the existing helpers (PIL ↔ OpenCV).

Because the UI and plotting are already in place, new modes are usually just a few lines.

---

## Troubleshooting

- **Webcam not detected**:  
  - Check browser permissions (camera allowed for `localhost`).
  - Try another browser if needed.
- **Import errors (cv2)**:  
  - Ensure you installed the right variant (`opencv-python` vs `opencv-python-headless`).
  - Reinstall inside the active venv.
- **PowerShell activation blocked (Windows)**:  
  - Run: `Set-ExecutionPolicy -Scope Process RemoteSigned` (in an admin PowerShell), then activate again.
- **URL fetch fails**:  
  - Verify the link is public and points directly to an image file.

---

## License

Choose a license that fits your needs (e.g., MIT). Add a `LICENSE` file if you plan to share the project publicly.

---

## Acknowledgments

- Built with **[Streamlit](https://streamlit.io/)**  
- Image processing via **OpenCV** and **Pillow**  
- Charts with **Matplotlib**
