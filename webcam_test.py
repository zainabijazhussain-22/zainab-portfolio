import cv2

# Open the webcam
# 0 = default built-in webcam
cap = cv2.VideoCapture(0)

# Check if webcam opened successfully
if not cap.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("Webcam is running! Press Q to quit.")

# This loop runs forever — 30 times per second
while True:

    # Read one frame from the webcam
    ret, frame = cap.read()

    # If frame not received, stop
    if not ret:
        print("ERROR: Cannot read frame")
        break

    # Show the frame in a window
    cv2.imshow("DAY 1 TEST — Drowsiness Detection", frame)

    # Wait for key press — if Q pressed, quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Cleanup — always do this at the end
cap.release()
cv2.destroyAllWindows()
print("Done!")