from fastapi import APIRouter, Depends, status, Body
from typing import Annotated

from core.utils.security import api_key_check
from app.recommendations.schemas import RecommendationRequest, BaseResponse, RecommendationResponse
from app.recommendations.services import RecommendationService

router = APIRouter(dependencies=[Depends(api_key_check)])


@router.post(
    "",
    status_code=status.HTTP_200_OK,
    operation_id="get_recommendations",
    description="Get recommendations from user's liked face and passion",
    name="Get Recommendations",
)
async def get_recommendations(
    request: Annotated[RecommendationRequest, Body()], service: Annotated[RecommendationService, Depends()]
) -> BaseResponse[RecommendationResponse]:
    """
    Creates encodings for the face and passions
    :param request: EncodingsRequest
    :param service: EncodingService
    :return: SuccessResponse
    """
    return BaseResponse(data=await service.recommendations(**request.model_dump()))
