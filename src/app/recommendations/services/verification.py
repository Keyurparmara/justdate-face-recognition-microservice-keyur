from uuid import UUID
from typing import Annotated
from urllib.request import urlopen

import cv2
import numpy as np
from fastapi import Depends
from sqlalchemy import select
import face_recognition

import constants
from core.db import db_session, AsyncSession
from core.utils.schema import SuccessResponse
from app.recommendations.models import EncodingsModel
from app.recommendations.exceptions import EncodingsNotFound, FaceNotFound, VerificationFailed
from app.recommendations.utils import hand_gesture_recognition


class VerificationService:
    """
    This class contains all the service related to all the encoding generations
    """

    def __init__(self, repo: Annotated[AsyncSession, Depends(db_session)]) -> None:
        """
        Call method to inject Service as a dependency.
        This method also calls a Repo instance which is injected here.

        :param repo: Repository instance.
        :return: None.
        """
        self.repo = repo

    async def face_verification(self, user_id: UUID, live_image: str) -> SuccessResponse:
        """
        This method verifies a user's face.
        :param user_id: ID of the user.
        :param live_image: Live image of the user.
        :return: SuccessResponse instance.
        """

        req = urlopen(url=live_image)
        arr = np.asarray(bytearray(req.read()), dtype=np.uint8)
        image = cv2.imdecode(arr, -1)  # 'Load it as it is'

        encodings = await self.repo.scalars(select(EncodingsModel).where(EncodingsModel.user_id == user_id))
        encodings = encodings.first()
        if not encodings:
            raise EncodingsNotFound(message=constants.ENCODINGS_NOT_FOUND)
        try:
            face_location = face_recognition.face_locations(image)
            face_encoded = face_recognition.face_encodings(image, face_location)
        except FaceNotFound:
            raise FaceNotFound(message=constants.FACE_NOT_FOUND)

        similarity = (
            1
            - face_recognition.face_distance([np.array(encodings.face_encodings, dtype=np.float32)], face_encoded[0])[0]
        )
        if similarity >= constants.FACE_SIMILARITY_THRESHOLD and hand_gesture_recognition(image):
            verification = await self.repo.scalars(select(EncodingsModel).where(EncodingsModel.user_id == user_id))
            verification = verification.first()
            verification.verified = True
            return SuccessResponse()
        else:
            raise VerificationFailed(message=constants.VERIFICATION_FAILED)
