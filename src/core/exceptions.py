from typing import Optional

from fastapi import status

import constants


class CustomException(Exception):
    """
    A custom exception class to raise necessary exceptions in the app.
    """

    status_code = status.HTTP_502_BAD_GATEWAY
    message = constants.SOMETHING_WENT_WRONG

    def __init__(self, message: Optional[str] = None) -> None:
        if message:
            self.message = message


class BadRequestError(CustomException):
    """
    Custom made exception for BadRequestError
    """

    status_code = status.HTTP_400_BAD_REQUEST


class UnauthorizedError(CustomException):
    """
    Custom made exception for UnauthorizedError
    """

    status_code = status.HTTP_401_UNAUTHORIZED


class ForbiddenError(CustomException):
    """
    Custom made exception for ForbiddenError
    """

    status_code = status.HTTP_403_FORBIDDEN


class NotFoundError(CustomException):
    """
    Custom made exception for NotFoundError
    """

    status_code = status.HTTP_404_NOT_FOUND


class AlreadyExistsError(CustomException):
    """
    Custom made exception for AlreadyExistsError
    """

    status_code = status.HTTP_409_CONFLICT


class UnprocessableEntityError(CustomException):
    """
    Custom made exception for Unprocessable Entity
    """

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY


class InvalidJWTTokenException(CustomException):
    """
    Custom made exception for Invalid JWT Token
    """

    status_code = status.HTTP_401_UNAUTHORIZED


class InvalidSQLQueryException(CustomException):
    """
    Custom made exception for InvalidSQLQueryException
    """

    status_code = status.HTTP_400_BAD_REQUEST
