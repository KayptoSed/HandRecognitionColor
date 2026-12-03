import time
import cv2
import numpy as np
from HandDetector import HandDetector


# Конфигурация камеры (0 — встроенная веб-камера; для EasyCAP позже смени на 1)
CAMERA_INDEX = 0
MIRROR_FRAME = True      # False — когда переключишься на внешнюю аналоговую камеру
REQUIRED_FRAMES = 6      # Сколько кадров подряд должен держаться жест для срабатывания

# Сопоставление: количество пальцев -> (Название, BGR-цвет, команда для контроллера)
GESTURE_MAP = {
    0: ("OFF (FIST)", (0, 0, 255), b"0\n"),        # Красный — выкл
    1: ("BLUE", (255, 0, 0), b"1\n"),              # Синий
    2: ("GREEN", (0, 255, 0), b"2\n"),             # Зеленый
    3: ("YELLOW", (0, 255, 255), b"3\n"),          # Желтый
    4: ("PURPLE", (255, 0, 255), b"4\n"),          # Фиолетовый
    5: ("WHITE (FULL)", (255, 255, 255), b"5\n"),  # Белый — макс. свет
}


def main():
    cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    if not cap.isOpened():
        print(f"Ошибка: не удалось открыть камеру с индексом {CAMERA_INDEX}")
        return

    detector = HandDetector(max_hands=1, detection_con=0.75, track_con=0.6)

    active_gesture = None
    current_label = "WAITING..."
    current_color = (45, 45, 45)

    candidate_gesture = None
    stable_frames = 0
    prev_time = 0

    while True:
        success, img = cap.read()
        if not success:
            print("Потерян видеопоток с камеры.")
            break

        if MIRROR_FRAME:
            img = cv2.flip(img, 1)

        img = detector.find_hands(img, draw=True)
        lm_list = detector.get_landmarks(img, draw_tips=True)
        fingers_count = detector.count_fingers(lm_list)

        if fingers_count is not None:
            if fingers_count == candidate_gesture:
                stable_frames += 1
            else:
                candidate_gesture = fingers_count
                stable_frames = 1

            # Фиксируем смену состояния только после подтверждения по кадрам и только при изменении жеста
            if stable_frames == REQUIRED_FRAMES and candidate_gesture != active_gesture:
                active_gesture = candidate_gesture
                current_label, current_color, serial_cmd = GESTURE_MAP[active_gesture]
                print(f"[EVENT] Жест: {active_gesture} пальцев -> {current_label} | CMD: {serial_cmd}")
                # Точка интеграции с микроконтроллером:
                # ser.write(serial_cmd)
        else:
            candidate_gesture = None
            stable_frames = 0

        # Отрисовка интерфейса поверх кадра
        h, w, _ = img.shape
        cv2.rectangle(img, (0, 0), (w, h), current_color, 10)
        cv2.rectangle(img, (15, 55), (310, 120), current_color, cv2.FILLED)

        text_color = (0, 0, 0) if sum(current_color) > 400 else (255, 255, 255)
        cv2.putText(img, current_label, (25, 98), cv2.FONT_HERSHEY_SIMPLEX, 0.85, text_color, 2)

        # FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
        prev_time = curr_time
        cv2.putText(img, f"FPS: {int(fps)}", (15, 38), cv2.FONT_HERSHEY_PLAIN, 2, (0, 255, 0), 2)

        # Окно имитации RGB-светильника
        lamp_view = np.full((260, 260, 3), current_color, dtype=np.uint8)
        cv2.imshow("Virtual Lamp", lamp_view)
        cv2.imshow("Hand Gesture Control", img)

        key = cv2.waitKey(1) & 0xFF
        if key == 27 or key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()