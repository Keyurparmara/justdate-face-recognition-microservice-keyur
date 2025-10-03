from uuid import UUID
from typing import List, Annotated

from fastapi import Depends
from sqlalchemy import select

from app.recommendations.utils import generate_face_encodings, save_to_db
from core.db import db_session, AsyncSession
from core.utils.schema import SuccessResponse
from concurrent.futures import ProcessPoolExecutor
from app.recommendations.models import EncodingsModel

executor = ProcessPoolExecutor(max_workers=4)


class EncodingService:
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

    async def create_encodings(self, user_id: UUID, profile_picture: str, passions: List) -> SuccessResponse:
        """
        This method creates encodings for a user.
        :param user_id: ID of the user.
        :param profile_picture: Profile picture of the user.
        :param passions: Passions of the user.
        :return: SuccessResponse instance.
        """
        tasks = executor.submit(generate_face_encodings, profile_picture, user_id, passions)
        tasks.add_done_callback(save_to_db)
        return SuccessResponse()

    async def save_to_database(self, face_encoded, user_id, passions) -> SuccessResponse:
        """
        This function saves data to the database which is extracted from a background task
        :param face_encoded: Face encodings of the user
        :param user_id: ID of the user
        :param passions: List of passions of the user
        return Success message
        """
        user = await self.repo.scalars(select(EncodingsModel).where(EncodingsModel.user_id == user_id))
        user = user.first()

        if user:
            user.passions = passions
            user.face_encodings = face_encoded
        else:
            self.repo.add(
                EncodingsModel.create(user_id=user_id, passions=passions, face_encodings=face_encoded, verified=False)
            )

        return SuccessResponse()
