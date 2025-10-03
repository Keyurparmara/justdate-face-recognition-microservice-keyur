from uuid import UUID
from typing import Any, List, Generic, TypeVar
import constants
from core.utils import CamelCaseModel

BaseDataField = TypeVar("BaseDataField", bound=CamelCaseModel)


class BaseResponse(CamelCaseModel, Generic[BaseDataField]):
    """
    This is a response model which contains the status of the request
    """

    status: str = constants.SUCCESS
    data: BaseDataField | None = None

    def __init__(self, data: Any) -> None:
        """
        This is a constructor for the BaseResponse class
        """
        super().__init__()
        self.data = data


class RecommendationResponse(CamelCaseModel):
    """
    It is a response model that shows a recommendation for a user
    """

    users: List[UUID]
