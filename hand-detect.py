import cv2
import mediapipe as mp

# ---------------- MediaPipe Setup ----------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils


# ---------------- Finger Detection ----------------
def fingers_up(hand_landmarks):
    tips_ids = [4, 8, 12, 16, 20]
    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for tip in tips_ids[1:]:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


# ---------------- Sentence Memory ----------------
sentence = []
prev_text = ""
counter = 0


# ---------------- Webcam ----------------
cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    results = hands.process(img_rgb)

    new_text = ""

    # ---------------- Hand Detection ----------------
    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:

            mp_draw.draw_landmarks(
                img,
                handLms,
                mp_hands.HAND_CONNECTIONS
            )

            fingers = fingers_up(handLms)
            print(fingers)

            # ---------------- Gesture Mapping ----------------
            if fingers == [0, 0, 0, 0, 0]:
                new_text = "YES"
            elif fingers == [1, 1, 1, 1, 1]:
                new_text = "HELLO"
            elif fingers == [0, 1, 1, 0, 0]:
                new_text = "THANK YOU"
            elif fingers == [0, 1, 0, 0, 0]:
                new_text = "ONE"

    # ---------------- Sentence Builder ----------------
    if new_text != "" and new_text != prev_text:
        counter += 1
        if counter > 10:
            sentence.append(new_text)
            prev_text = new_text
            counter = 0

    if new_text == "":
        counter = 0
        prev_text = ""

    # ---------------- Display Text ----------------
    cv2.putText(img, " ".join(sentence), (50, 200),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (255, 0, 0), 2)

    cv2.imshow("Sign Language Sentence Translator", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()