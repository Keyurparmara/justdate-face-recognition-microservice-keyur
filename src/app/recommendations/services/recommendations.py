from uuid import UUID
from typing import Annotated

import pandas as pd
import numpy as np
from fastapi import Depends
from sqlalchemy import select
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics.pairwise import cosine_similarity

import constants
from core.db import db_session, AsyncSession
from app.recommendations.schemas import RecommendationResponse
from app.recommendations.models import EncodingsModel
from app.recommendations.exceptions import FaceNotFound


class RecommendationService:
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

    async def recommendations(self, user_id: UUID, liked_to: UUID, users: list[UUID]) -> RecommendationResponse:
        """
        This method is used to generate recommendations for a user.
        :param user_id: UUID of the user.
        :param liked_to: UUID of the user to whom the recommendation is to be generated.
        :param users: List of UUIDs of the users.
        :return: RecommendationResponse object.
        """
        current_user = await self.repo.scalars(select(EncodingsModel).where(EncodingsModel.user_id == user_id))
        current_user = current_user.first()
        user_passion = current_user.passions
        liked_user = await self.repo.scalars(select(EncodingsModel).where(EncodingsModel.user_id == liked_to))
        liked_user = liked_user.first()
        liked_user_verified = liked_user.verified

        users = await self.repo.scalars(select(EncodingsModel).where(EncodingsModel.user_id.in_(users)))
        users = users.all()
        users_df = pd.DataFrame([vars(user) for user in users])
        mlb = MultiLabelBinarizer()
        passions = users_df["passions"]
        passions = mlb.fit_transform(passions)
        user_passion = mlb.transform([user_passion])
        co_sim = cosine_similarity(user_passion, passions)[0]
        if liked_user_verified:
            if liked_user.face_encodings is None:
                raise FaceNotFound(message=constants.FACE_NOT_FOUND)
            users_face_encodings = list(users_df["face_encodings"])
            liked_to_face_encoding = liked_user.face_encodings
            co_sim_face = cosine_similarity([liked_to_face_encoding], users_face_encodings)[0]
            co_sim = co_sim_face + co_sim
            sim_scores = [(x, item) for x, item in enumerate(co_sim)]
        else:
            sim_scores = [(x, item) for x, item in enumerate(co_sim)]

        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

        user_indices = [i[0] for i in sim_scores]

        users = np.array(users)
        users = list(users[user_indices])

        users = [(user.user_id, user.verified) for user in users]

        users = sorted(users, key=lambda x: x[1], reverse=True)

        users = [user[0] for user in users]

        return RecommendationResponse(users=users)
