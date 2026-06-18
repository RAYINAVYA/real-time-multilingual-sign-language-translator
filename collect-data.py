import cv2
import mediapipe as mp
import csv
import os

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

label = input("Enter gesture name (HELLO/YES/NO/THANKYOU/ONE): ")

file_exists = os.path.isfile("gesture_data.csv")

cap = cv2.VideoCapture(0)

with open("gesture_data.csv", "a", newline="") as f:
    writer = csv.writer(f)

    if not file_exists:
        header = []
        for i in range(21):
            header += [f"x{i}", f"y{i}", f"z{i}"]
        header.append("label")
        writer.writerow(header)

    print("Collecting data for:", label)

    while True:
        success, img = cap.read()
        img = cv2.flip(img, 1)

        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(img_rgb)

        if results.multi_hand_landmarks:
            for handLms in results.multi_hand_landmarks:

                mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

                data = []
                for lm in handLms.landmark:
                    data.extend([lm.x, lm.y, lm.z])

                data.append(label)
                writer.writerow(data)

        cv2.imshow("Collecting Data", img)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()