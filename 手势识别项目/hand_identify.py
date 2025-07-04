import cv2
import mediapipe as mp
import numpy as np

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)


def calculate_distance(point1, point2):
    return np.linalg.norm([np.array([point1.x, point1.y]) - np.array([point2.x, point2.y])])


def is_left_click(landmarks):
    index_tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    distance = calculate_distance(index_tip, middle_tip)
    if distance < 0.1:
        if index_tip.y > middle_tip.y:
            thumb_tip = landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
            ring_tip = landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
            pinky_tip = landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]
            if thumb_tip.y > index_tip.y and ring_tip.y > index_tip.y and pinky_tip.y > index_tip.y:
                return True
    return False


def is_right_click(landmarks):
    thumb_tip = landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    distance_thumb_index = calculate_distance(thumb_tip, index_tip)
    distance_index_middle = calculate_distance(index_tip, middle_tip)
    if distance_thumb_index < 0.1 and distance_index_middle < 0.1:
        return True
    return False


def is_drag_and_drop(landmarks):
    thumb_tip = landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    middle_tip = landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    ring_tip = landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
    pinky_tip = landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]
    distance_thumb_index = calculate_distance(thumb_tip, index_tip)
    distance_index_middle = calculate_distance(index_tip, middle_tip)
    distance_middle_ring = calculate_distance(middle_tip, ring_tip)
    distance_ring_pinky = calculate_distance(ring_tip, pinky_tip)

    if (distance_thumb_index < 0.1 and distance_index_middle < 0.1 and distance_middle_ring < 0.1 and distance_ring_pinky < 0.1):
        if (index_tip.y > thumb_tip.y and middle_tip.y > thumb_tip.y and ring_tip.y > thumb_tip.y and pinky_tip.y > thumb_tip.y):
            return True
    return False


def is_move(landmarks):
    index_tip = landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    thumb_tip = landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    middle_tip = landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    ring_tip = landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
    pinky_tip = landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]
    if index_tip.y < min(thumb_tip.y, middle_tip.y, ring_tip.y, pinky_tip.y):
        if thumb_tip.y > index_tip.y and middle_tip.y > index_tip.y and ring_tip.y > index_tip.y and pinky_tip.y > index_tip.y:
            return True
    return False


def process_image_2(img):
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    gestures = []
    if results.multi_hand_landmarks:
        for landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(img, landmarks, mp_hands.HAND_CONNECTIONS)
            if is_drag_and_drop(landmarks):
                gestures.append("Drag and Drop Detected")
                break
            elif is_left_click(landmarks):
                gestures.append("Left Click Detected")
                break
            elif is_right_click(landmarks):
                gestures.append("Right Click Detected")
                break
            elif is_move(landmarks):
                gestures.append("Move Detected")
                break
            else:
                gestures.append("No Gesture Detected")
                break
    if not gestures:
        gestures.append("No Gesture Detected")
    return img, gestures
