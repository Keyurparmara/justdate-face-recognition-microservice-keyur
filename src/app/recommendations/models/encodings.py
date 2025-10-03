from typing_extensions import Self

from sqlalchemy import UUID, ARRAY, String, DECIMAL
from sqlalchemy.orm import Mapped, mapped_column

from core.db import Base
from core.utils.mixins import TimeStampMixin


class EncodingsModel(Base, TimeStampMixin):
    """
    EncodingModel is the table that stores the face encodings and passions of the user.
    """

    __tablename__ = "encodings"
    user_id: Mapped[UUID] = mapped_column(UUID, primary_key=True)
    face_encodings: Mapped[list[DECIMAL]] = mapped_column(ARRAY(DECIMAL), nullable=True)
    passions: Mapped[list[str]] = mapped_column(ARRAY(String))
    verified: Mapped[bool] = mapped_column()

    @classmethod
    def create(cls, user_id: UUID, face_encodings, passions, verified) -> Self:
        """
        This function creates an instance of the EncodingModel
        param id: UUID
        param face_encodings: face encodings for the user
        param passion_encodings: passion encodings of the user
        return: Self
        """
        return cls(user_id=user_id, face_encodings=face_encodings, passions=passions, verified=verified)
