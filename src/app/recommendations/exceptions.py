import constants
from core.exceptions import BadRequestError


class RequestFailedException(BadRequestError):
    """
    An exception for failed requests
    """

    message = constants.REQUEST_FAILED


class FaceNotFound(BadRequestError):
    """
    An exception for face not found
    """

    message = constants.FACE_NOT_FOUND


class VerificationFailed(BadRequestError):
    """
    An exception for verification failed
    """

    message = constants.VERIFICATION_FAILED


class HandGestureNotRecognised(BadRequestError):
    """
    An exception for hand gesture not recognised
    """

    message = constants.HAND_GESTURE_NOT_RECOGNIZED


class EncodingsNotFound(BadRequestError):
    """
    An exception for encodings not found
    """

    message = constants.ENCODINGS_NOT_FOUND
