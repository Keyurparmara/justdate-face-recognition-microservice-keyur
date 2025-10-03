from uuid import UUID
from typing import Any

from core.utils.schema import CamelCaseModel


class VerificationRequest(CamelCaseModel):
    """
    It is a request model for Profile Verification.
    """

    user_id: UUID
    live_image: str


class RecommendationRequest(CamelCaseModel):
    """
    It is a request model for Recommendation.
    """

    user_id: UUID
    liked_to: UUID
    users: list[UUID]


class EncodingsRequest(CamelCaseModel):
    """
    It is a request model for Encodings.
    """

    user_id: UUID
    profile_picture: str | None
    passions: list[str]


class EncodingsStoringRequest(CamelCaseModel):
    """
    It is a request model for Encodings.
    """

    user_id: UUID
    face_encoded: list[Any]
    passions: list[str]
