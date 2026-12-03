import cv2
import mediapipe as mp


class HandDetector:
    def __init__(self, mode=False, max_hands=1, model_complexity=1, detection_con=0.7, track_con=0.6):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=mode,
            max_num_hands=max_hands,
            model_complexity=model_complexity,
            min_detection_confidence=detection_con,
            min_tracking_confidence=track_con,
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None
        self.tip_ids = [4, 8, 12, 16, 20]


    def find_hands(self, img, draw=True):
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results= self.hands.process(img_rgb)


        if self.results.multi_hand_landmarks:
            for hand_lms in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(img, hand_lms, self.mp_hands.HAND_CONNECTIONS)
        return img

    def get_landmarks(self, img, hand_no=0, draw_tips=True):
        lm_list = []
        if self.results and self.results.multi_hand_landmarks:
            my_hand = self.results.multi_hand_landmarks[hand_no]
            h, w, _ = img.shape
            for idx, lm in enumerate(my_hand.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append((idx, cx, cy))
                if draw_tips and idx in self.tip_ids:
                    cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED)

        return lm_list


    def count_fingers(self, lm_list):
        if len(lm_list) != 21:
            return None

        fingers = []


        is_palm_facing = lm_list[5][1] < lm_list[17][1]
        if is_palm_facing:
            fingers.append(1 if lm_list[4][1] < lm_list[3][1] else 0)
        else:
            fingers.append(1 if lm_list[4][1] > lm_list[3][1] else 0)

        for tip_id in self.tip_ids[1:]:
            fingers.append(1 if lm_list[tip_id][2] < lm_list[tip_id - 2][2] else 0)

        return sum(fingers)
        