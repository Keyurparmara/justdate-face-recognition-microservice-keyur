from fastapi import APIRouter, Depends, status, Body
from typing import Annotated

from core.utils.security import api_key_check
from core.utils.schema import SuccessResponse
from app.recommendations.schemas import EncodingsRequest, BaseResponse, EncodingsStoringRequest
from app.recommendations.services import EncodingService

router = APIRouter(dependencies=[Depends(api_key_check)])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    operation_id="create_encodings",
    description="Create encodings for the face and passions",
    name="Create Encodings",
)
async def create_encodings(
    request: Annotated[EncodingsRequest, Body()], service: Annotated[EncodingService, Depends()]
) -> BaseResponse[SuccessResponse]:
    """
    Creates encodings for the face and passions
    :param request: EncodingsRequest
    :param service: EncodingService
    :return: SuccessResponse
    """
    return BaseResponse(data=await service.create_encodings(**request.model_dump()))


@router.post(
    "/store-encodings",
    status_code=status.HTTP_200_OK,
    operation_id="store_encodings",
    description="Store encodings that are created for the face and passions to the database",
    name="Store Encodings",
)
async def save_to_database(
    request: Annotated[EncodingsStoringRequest, Body()], service: Annotated[EncodingService, Depends()]
) -> BaseResponse[SuccessResponse]:
    """
    Saves the encodings to the database
    :param request: EncodingsRequest
    :param service: EncodingService
    :return: SuccessResponse
    """
    return BaseResponse(data=await service.save_to_database(**request.model_dump()))
