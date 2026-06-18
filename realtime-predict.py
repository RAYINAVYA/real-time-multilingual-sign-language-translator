import cv2
import mediapipe as mp
import joblib
import numpy as np

# Load trained model
model = joblib.load("gesture_model.pkl")

# MediaPipe setup
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

def extract_landmarks(hand_landmarks):
    data = []
    for lm in hand_landmarks.landmark:
        data.extend([lm.x, lm.y, lm.z])
    return data

cap = cv2.VideoCapture(0)

text = ""

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    results = hands.process(img_rgb)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                img,
                handLms,
                mp_hands.HAND_CONNECTIONS
            )

            # Extract features
            data = extract_landmarks(handLms)
            data = np.array(data).reshape(1, -1)

            # Predict
            prediction = model.predict(data)[0]
            text = prediction

    # Show result
    cv2.putText(img, text, (50, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 2,
                (0, 255, 0), 3)

    cv2.imshow("Sign Language AI Translator", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()