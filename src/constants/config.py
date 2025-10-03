from config import settings

VERIFICATION_GESTURE = "Thumb_Up"

FACE_SIMILARITY_THRESHOLD = 0.50

SELF_API_URL = f"http://localhost:{settings.APP_PORT}/encodings/store-encodings"

MIN_DETECTION_CONFIDENCE = 0.7

MIN_TRACKING_CONFIDENCE = 0.7

MAX_NUM_HANDS = 1
