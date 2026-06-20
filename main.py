import cv2
import mediapipe as mp
import math
import time
from pynput.keyboard import Controller
keyboard = Controller()
cap = cv2.VideoCapture(0)
mp_hands =mp.solutions.hands
hands = mp_hands.Hands(
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw =mp.solutions.drawing_utils
keys = [
    ["Q","W","E","R","T","Y","U","I","O","P"],
    ["A","S","D","F","G","H","J","K","L"],
    ["Z","X","C","V","B","N","M"],
    ["SPACE","BACK"]
]
class Button:
    def __init__(self, pos, text, size=[60,60]):
        self.pos = pos
        self.size = size
        self.text = text
button_list = []
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):
        if key == "SPACE":
            button_list.append(Button([50,300], key, [300,60]))
        elif key == "BACK":
            button_list.append(Button([380,300], key, [140,60]))
        else:
            x = 50 + j * 70
            y = 50 + i * 70
            button_list.append(Button([x,y], key))
def draw_keyboard(img):
    for button in button_list:
        x, y = button.pos
        w, h = button.size
        cv2.rectangle(img,
                      (x,y),
                      (x+w,y+h),
                      (0,255,0),
                      cv2.FILLED)
        cv2.rectangle(img,
                      (x,y),
                      (x+w,y+h),
                      (255,255,255),
                      2)
        cv2.putText(img,
                    button.text,
                    (x+10, y+40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255,255,255),
                    2)
    return img
final_text = ""
last_press = 0
delay = 0.4
while True:
    success, img =cap.read()
    if not success:
        break
    img = cv2.flip(img, 1)
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    img = draw_keyboard(img)
    if result.multi_hand_landmarks:
        for handLms in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                img,
                handLms,
                mp_hands.HAND_CONNECTIONS
            )
            h, w, c = img.shape
            x1 = int(handLms.landmark[8].x * w)
            y1 = int(handLms.landmark[8].y * h)
            x2 = int(handLms.landmark[4].x * w)
            y2 = int(handLms.landmark[4].y * h)
            cv2.circle(img, (x1,y1), 10,
                       (255,0,255), cv2.FILLED)
            cv2.circle(img, (x2,y2), 10,
                       (0,255,255), cv2.FILLED)
            distance = math.hypot(x2-x1, y2-y1)
            for button in button_list:
                x, y = button.pos
                w1, h1 = button.size
                if x < x1 < x+w1 and y < y1 < y+h1:
                    cv2.rectangle(img,
                                  (x,y),
                                  (x+w1,y+h1),
                                  (0,0,255),
                                  cv2.FILLED)
                    cv2.putText(img,
                                button.text,
                                (x+10, y+40),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1,
                                (255,255,255),
                                2)
                    if distance < 35:
                        current_time = time.time()
                        if current_time - last_press > delay:
                            key = button.text
                            if key == "SPACE":
                                keyboard.press(" ")
                                final_text += " "
                            elif key == "BACK":
                                keyboard.press("\b")
                                final_text = final_text[:-1]
                            else:
                                keyboard.press(key)
                                final_text += key
                            last_press = current_time
    cv2.rectangle(img,
                  (50,400),
                  (1000,470),
                  (50,50,50),
                  cv2.FILLED)
    cv2.putText(img,
                final_text,
                (60,450),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255,255,255),
                2)
    cv2.imshow("AI Virtual Keyboard", img)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
cap.release()
cv2.destroyAllWindows()
