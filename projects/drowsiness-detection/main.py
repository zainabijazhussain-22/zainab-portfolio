import cv2
import numpy as np
import pygame

# Setup alarm
pygame.mixer.init()
alarm = pygame.mixer.Sound('alarm.wav')

# Load cascades
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
eye_cascade  = cv2.CascadeClassifier('haarcascade_eye.xml')

if face_cascade.empty():
    print("ERROR: haarcascade_frontalface_default.xml not found!")
    exit()

if eye_cascade.empty():
    print("ERROR: haarcascade_eye.xml not found!")
    exit()

# Open webcam
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

if not cap.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("Drowsiness Detection running. Press Q to quit.")

# Variables
closed_count = 0
THRESHOLD    = 8
alarm_on     = False

# Main LooOp
while True:

    success, frame = cap.read()
    if not success:
        print("ERROR: Cannot read frame")
        break

    # Keep frame at good size — big enough to see clearly
    frame = cv2.resize(frame, (800, 600))

    # Grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Equalise — fixes detection in any lighting condition
    gray = cv2.equalizeHist(gray)

    # Gaussian blur
    gray = cv2.GaussianBlur(gray, (3, 3), 0)

    # Face detection
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100),
        flags=cv2.CASCADE_SCALE_IMAGE
    )

    eyes_found = False

    for (x, y, w, h) in faces:

        # Draw GREEN box around face — thicker line
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)

        
        
        top_h = h // 2
        top_face_gray  = gray[y:y+top_h, x:x+w]
        top_face_color = frame[y:y+top_h, x:x+w]

        # Eye detection
        eyes = eye_cascade.detectMultiScale(
            top_face_gray,
            scaleFactor=1.1,
            minNeighbors=8,
            minSize=(25, 25)
        )

        for (ex, ey, ew, eh) in eyes:

            # Draw BLUE box on eye — thicker line
            cv2.rectangle(top_face_color,
                          (ex, ey),
                          (ex+ew, ey+eh),
                          (255, 0, 0), 2)

            # Canny edge on eye region
            eye_roi = top_face_gray[ey:ey+eh, ex:ex+ew]
            edges   = cv2.Canny(eye_roi, 50, 150)
            cv2.imshow("Eye Edges - Canny", edges)

            eyes_found = True

    # ── DROWSINESS LOGIC ──────────────────────────────────────────
    if eyes_found:
        closed_count = 0
        if alarm_on:
            alarm.stop()
            alarm_on = False
        status_color = (0, 255, 0)
        status_text  = "ALERT - Eyes Open"

    else:
        closed_count += 1
        status_color  = (0, 165, 255)
        status_text   = f"Eyes Closing... [{closed_count}/{THRESHOLD}]"

    if closed_count >= THRESHOLD:
        status_color = (0, 0, 255)
        status_text  = "DROWSY - WAKE UP!"
        if not alarm_on:
            alarm.play(-1)
            alarm_on = True

        # Red flashing overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0),
                      (frame.shape[1], frame.shape[0]),
                      (0, 0, 255), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)

    # DISPLAY

    
    cv2.rectangle(frame, (0, 0), (800, 120), (0, 0, 0), -1)

    # Main status — BIG text
    cv2.putText(frame,
                status_text,
                (15, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.4,                        # big font size
                status_color,
                3)                          # thick

    # Closed frames counter explanation
    cv2.putText(frame,
                f"Closed Frames: {closed_count} out of {THRESHOLD}",
                (15, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.75,
                (255, 255, 255),
                2)

    # Faces count explanation
    cv2.putText(frame,
                f"Faces Detected: {len(faces)}",
                (15, 112),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (180, 180, 180),
                1)

    cv2.imshow("Driver Drowsiness Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
alarm.stop()
print("Session ended.")