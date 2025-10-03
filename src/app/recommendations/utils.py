import httpx
from uuid import UUID
import numpy as np
import cv2
from urllib.request import urlopen
import face_recognition
import constants
from config import settings
import mediapipe as mp

from app.recommendations.exceptions import HandGestureNotRecognised

drawingModule = mp.solutions.drawing_utils
hands_module = mp.solutions.hands


def generate_face_encodings(profile_picture: str | None, user_id: UUID, passions: list[str]) -> np.array:
    """
    This method creates encodings for a user in the background.
    :param user_id: ID of the user.
    :param profile_picture: Profile picture of the user.
    :param passions: Passions of the user.
    :return: None.
    """
    try:
        req = urlopen(url=profile_picture)
        arr = np.asarray(bytearray(req.read()), dtype=np.uint8)
        img = cv2.imdecode(arr, -1)  # 'Load it as it is'
        face_cords = face_recognition.face_locations(img)
        face_encoded = face_recognition.face_encodings(img, face_cords)[0]
    except Exception:
        face_encoded = np.zeros(128, dtype=np.float32)

    return face_encoded, user_id, passions


def save_to_db(task) -> None:
    """
    This method saves the encodings to the database.
    :param task: Task to be executed.
    :return: None.
    """

    api_url = constants.SELF_API_URL
    data = {"userId": str(task.result()[1]), "passions": task.result()[2], "faceEncoded": task.result()[0].tolist()}
    header = {"Content-Type": "application/json", "Authorization": f"Bearer {settings.API_KEY}"}

    httpx.post(api_url, json=data, headers=header)
    return None


def hand_gesture_recognition(img: np.array) -> bool:
    """
    This method detects hand gestures in a given image.
    :param img: Image uploaded by the user
    :return: bool
    """
    image_height, image_width, _ = img.shape
    with hands_module.Hands(
        static_image_mode=True,
        min_detection_confidence=constants.MIN_DETECTION_CONFIDENCE,
        min_tracking_confidence=constants.MIN_TRACKING_CONFIDENCE,
        max_num_hands=constants.MAX_NUM_HANDS,
    ) as hands:
        result = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                drawingModule.draw_landmarks(img, hand_landmarks, hands_module.HAND_CONNECTIONS)
            tips = []
            for i in range(4, 21, 4):
                normalized_landmark = hand_landmarks.landmark[i]
                pixelCoordinatesLandmark = drawingModule._normalized_to_pixel_coordinates(
                    normalized_landmark.x, normalized_landmark.y, image_width, image_height
                )
                tips.append(pixelCoordinatesLandmark[1])

            return min(tips) == tips[0]
        else:
            raise HandGestureNotRecognised
