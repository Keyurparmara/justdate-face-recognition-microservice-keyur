from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated

from starlette.status import HTTP_403_FORBIDDEN

from config import settings

from constants import INVALID_API_KEY

security = HTTPBearer()


def api_key_check(x_key: Annotated[HTTPAuthorizationCredentials, Depends(security)]) -> None:
    """
    It checks API key in each route
    :param x_key: Key entered while calling the function
    :return: None
    """
    if x_key.credentials != settings.API_KEY:
        raise HTTPException(status_code=HTTP_403_FORBIDDEN, detail=INVALID_API_KEY)

    return None
