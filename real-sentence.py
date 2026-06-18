import cv2
import mediapipe as mp
import time
import pyttsx3
import joblib
from shared_data import shared

model = joblib.load("gesture_model.pkl")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

last_prediction = ""
same_count = 0
last_added_word = ""
last_added_time = 0

clear_lock = 0


# ✅ CHECK SIGNAL FILE
def check_clear_signal():
    try:
        with open("signal.txt", "r") as f:
            return "clear" in f.read()
    except:
        return False


while True:

    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = hands.process(frame_rgb)

    # ✅ RESET FROM UI
    if check_clear_signal():
        shared.sentence.clear()

        last_prediction = ""
        same_count = 0
        last_added_word = ""
        last_added_time = 0

        clear_lock = 20

        # clear signal file
        with open("signal.txt", "w") as f:
            f.write("")

        print("sentence cleared in cam")

    # ✅ FREEZE AFTER CLEAR
    if clear_lock > 0:
        clear_lock -= 1

        cv2.putText(frame, "Sentence: ", (20, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

        cv2.imshow("Sign Language", frame)
        cv2.waitKey(1)
        continue

    # ---------- Prediction ----------
    if results.multi_hand_landmarks:

        for hand_landmarks in results.multi_hand_landmarks:

            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            predicted_word = model.predict([landmarks])[0]

            if predicted_word == last_prediction:
                same_count += 1
            else:
                last_prediction = predicted_word
                same_count = 1

            if same_count >= 5:

                current_time = time.time()

                if (predicted_word != last_added_word and
                        current_time - last_added_time > 1.5):

                    shared.sentence.append(predicted_word)

                    last_added_word = predicted_word
                    last_added_time = current_time

            cv2.putText(frame,
                        "Word: " + predicted_word,
                        (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2)

    # ---------- DISPLAY ----------
    text = " ".join(shared.sentence)
    with open("sentence.txt", "w") as f:
       f.write(text)

    print("sentence:", shared.sentence)

    cv2.putText(frame,
                "Sentence: " + text,
                (20, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (255, 0, 0),
                2)

    cv2.imshow("Sign Language", frame)

    if cv2.waitKey(1) == ord("q"):
        break


cap.release()
cv2.destroyAllWindows()