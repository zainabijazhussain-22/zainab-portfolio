"""
compare.py  —  Edge Detection Filter Comparison

Shows 5 windows side-by-side for each frame:
  1. Original (grayscale)
  2. Gaussian Blur
  3. Sobel
  4. Prewitt
  5. Canny

Press Q to quit.
"""

import cv2
import numpy as np

# ─── LOAD CASCADES
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
eye_cascade  = cv2.CascadeClassifier('haarcascade_eye.xml')

if face_cascade.empty():
    print("ERROR: haarcascade_frontalface_default.xml not found!")
    exit()

if eye_cascade.empty():
    print("ERROR: haarcascade_eye.xml not found!")
    exit()

# ─── OPEN WEBCAM ──────────────────────────────────────────────────────────────
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

if not cap.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("Edge Detection Comparison running.")
print("Press Q to quit.")

# ─── add label to image ───────────────────────────────────────────────
def add_label(img, text):
    """Put a white label at the top of a grayscale or BGR image."""
    labeled = img.copy()
    # Convert to BGR so coloured text works on all panels
    if len(labeled.shape) == 2:
        labeled = cv2.cvtColor(labeled, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(labeled, (0, 0), (labeled.shape[1], 30), (0, 0, 0), -1)
    cv2.putText(labeled, text, (6, 21),
                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 1)
    return labeled

# ─── PREWITT KERNELS ────────────────────────
PREWITT_X = np.array([[-1, 0, 1],
                       [-1, 0, 1],
                       [-1, 0, 1]], dtype=np.float32)

PREWITT_Y = np.array([[-1, -1, -1],
                       [ 0,  0,  0],
                       [ 1,  1,  1]], dtype=np.float32)


# ─── MAIN LOOP ────────────────────────────────────────────────────────────────
while True:

    success, frame = cap.read()
    if not success:
        print("ERROR: Cannot read frame")
        break

    frame = cv2.resize(frame, (640, 480))

    # ── Step 1: Grayscale + Histogram Equalisation (same pre-processing as main.py)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)

    # ── Step 2: Detect face so we can highlight eye region on all panels
    faces = face_cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))

    # ──────────────────────────────────────────────────────────────────────────
    # FILTER 1 — Original grayscale  (no extra processing)
    # ──────────────────────────────────────────────────────────────────────────
    panel_orig = gray.copy()

    # ──────────────────────────────────────────────────────────────────────────
    # FILTER 2 — Gaussian Blur
    # Kernel (5,5), sigma=0 → OpenCV picks sigma automatically from kernel size
    # Purpose: smooths noise; used in main.py before detection
    # ──────────────────────────────────────────────────────────────────────────
    panel_gauss = cv2.GaussianBlur(gray, (5, 5), 0)

    # ──────────────────────────────────────────────────────────────────────────
    # FILTER 3 — Sobel Edge Detection
    # Applies Sobel in X and Y direction, combines with magnitude formula
    # Good at detecting strong edges but sensitive to noise
    # ──────────────────────────────────────────────────────────────────────────
    sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)  # horizontal edges
    sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)  # vertical edges
    sobel   = cv2.magnitude(sobel_x, sobel_y)
    panel_sobel = np.uint8(np.clip(sobel, 0, 255))

    # ──────────────────────────────────────────────────────────────────────────
    # FILTER 4 — Prewitt Edge Detection
    # Similar to Sobel but uses equal weights — slightly simpler/faster
    # OpenCV has no cv2.Prewitt so we use filter2D with manual kernels
    # ──────────────────────────────────────────────────────────────────────────
    prewitt_x  = cv2.filter2D(gray, cv2.CV_32F, PREWITT_X)
    prewitt_y  = cv2.filter2D(gray, cv2.CV_32F, PREWITT_Y)
    prewitt    = cv2.magnitude(prewitt_x, prewitt_y)
    panel_prewitt = np.uint8(np.clip(prewitt, 0, 255))

    # ──────────────────────────────────────────────────────────────────────────
    # FILTER 5 — Canny Edge Detection
    # Multi-stage: Gaussian smoothing → Sobel gradients → Non-max suppression
    #              → Double threshold → Edge tracking by hysteresis
    # Most accurate; used in main.py on the eye ROI
    # Thresholds: lower=50, upper=150 (same as main.py)
    # ──────────────────────────────────────────────────────────────────────────
    panel_canny = cv2.Canny(gray, 50, 150)

    # ── Draw face + eye boxes on ALL panels so we can compare the same region
    for (x, y, w, h) in faces:
        top_h = h // 2
        top_gray = gray[y:y+top_h, x:x+w]

        eyes = eye_cascade.detectMultiScale(
            top_gray, scaleFactor=1.1, minNeighbors=8, minSize=(20, 20))

        for panel in [panel_orig, panel_gauss,
                      panel_sobel, panel_prewitt, panel_canny]:
            cv2.rectangle(panel, (x, y), (x+w, y+h), 180, 2)          # face
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(panel,
                              (x+ex, y+ey),
                              (x+ex+ew, y+ey+eh), 255, 1)              # eye

    # ── Build labelled panels ─────────────────────────────────────────────────
    p1 = add_label(panel_orig,    "1. Original (Gray)")
    p2 = add_label(panel_gauss,   "2. Gaussian Blur")
    p3 = add_label(panel_sobel,   "3. Sobel")
    p4 = add_label(panel_prewitt, "4. Prewitt")
    p5 = add_label(panel_canny,   "5. Canny")

    # ── Stack into ONE wide comparison window (1 row × 5 columns) ────────────
    comparison = np.hstack([p1, p2, p3, p4, p5])

    # Resize to fit most screens (keep aspect ratio)
    target_w = 1600
    scale    = target_w / comparison.shape[1]
    disp     = cv2.resize(comparison,
                          (target_w, int(comparison.shape[0] * scale)))

    cv2.imshow("Edge Detection Comparison — Q to quit", disp)

    # Also show live eye region in each filter separately
    for (x, y, w, h) in faces[:1]:          # only first face
        top_h   = h // 2
        top_gray = gray[y:y+top_h, x:x+w]
        eyes = eye_cascade.detectMultiScale(
            top_gray, scaleFactor=1.1, minNeighbors=8, minSize=(20, 20))

        for (ex, ey, ew, eh) in eyes[:1]:   # only first eye
            roi = gray[y+ey : y+ey+eh, x+ex : x+ex+ew]
            if roi.size == 0:
                continue

            roi_gauss   = cv2.GaussianBlur(roi, (5, 5), 0)
            roi_sobel_x = cv2.Sobel(roi, cv2.CV_64F, 1, 0)
            roi_sobel_y = cv2.Sobel(roi, cv2.CV_64F, 0, 1)
            roi_sobel   = np.uint8(np.clip(cv2.magnitude(roi_sobel_x, roi_sobel_y), 0, 255))
            roi_prewitt_x = cv2.filter2D(roi, cv2.CV_32F, PREWITT_X)
            roi_prewitt_y = cv2.filter2D(roi, cv2.CV_32F, PREWITT_Y)
            roi_prewitt   = np.uint8(np.clip(cv2.magnitude(roi_prewitt_x, roi_prewitt_y), 0, 255))
            roi_canny   = cv2.Canny(roi, 50, 150)

            # Scale each ROI to 150×150 so they're visible
            S = (150, 150)
            strip = np.hstack([
                add_label(cv2.resize(roi,          S), "Orig"),
                add_label(cv2.resize(roi_gauss,    S), "Gaussian"),
                add_label(cv2.resize(roi_sobel,    S), "Sobel"),
                add_label(cv2.resize(roi_prewitt,  S), "Prewitt"),
                add_label(cv2.resize(roi_canny,    S), "Canny"),
            ])
            cv2.imshow("Eye ROI — Filter Comparison", strip)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("compare.py ended.")