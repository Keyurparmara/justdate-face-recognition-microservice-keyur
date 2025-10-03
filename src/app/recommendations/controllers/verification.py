from fastapi import APIRouter, Depends, status, Body
from typing import Annotated

from core.utils.security import api_key_check
from core.utils.schema import SuccessResponse
from app.recommendations.schemas import BaseResponse, VerificationRequest
from app.recommendations.services import VerificationService

router = APIRouter(dependencies=[Depends(api_key_check)])


@router.post(
    "",
    status_code=status.HTTP_200_OK,
    operation_id="get_verified",
    description="Verification based on face",
    name="Get Verified",
)
async def face_verification(
    request: Annotated[VerificationRequest, Body()], service: Annotated[VerificationService, Depends()]
) -> BaseResponse[SuccessResponse]:
    """
    Creates encodings for the face and passions
    :param request: EncodingsRequest
    :param service: EncodingService
    :return: SuccessResponse
    """
    return BaseResponse(data=await service.face_verification(**request.model_dump()))
