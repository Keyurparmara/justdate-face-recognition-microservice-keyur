from typing import Dict

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from gunicorn.app.base import BaseApplication
import constants
from app.recommendations.controllers import encodings_router, recommendations_router, verification_router
from config import settings
from core.exceptions import CustomException
from core.utils import logger, scheduler


class Application(BaseApplication):
    """
    Class that includes extra functionalities FastAPI application (shutdown events, startup events etc.)
    """

    def __init__(self, _app: FastAPI, options: Dict[str, str] = None) -> None:
        """

        :param _app: fastapi application
        :param options:
        """
        self.options = options or {}
        self.application = _app
        super().__init__()

    def load_config(self) -> None:
        """
        Loading configurations
        """
        for key, value in self.options.items():
            self.cfg.set(key.lower(), value)

    def load(self) -> FastAPI:
        """
        Load
        """
        return self.application


def init_routers(_app: FastAPI) -> None:
    """
    Initialize all routers.
    """
    _app.include_router(encodings_router, prefix="/encodings", tags=["ENCODINGS"])
    _app.include_router(verification_router, prefix="/verification", tags=["VERIFICATION"])
    _app.include_router(recommendations_router, prefix="/recommendations", tags=["RECOMMENDATIONS"])


def root_health_path(_app: FastAPI) -> None:
    """
    Health Check Endpoint.
    """

    @_app.get("/", include_in_schema=False)
    def root() -> JSONResponse:
        """
        Root
        """
        return JSONResponse(status_code=status.HTTP_200_OK, content={"message": constants.SUCCESS})

    @_app.get("/healthcheck", include_in_schema=False)
    def healthcheck() -> JSONResponse:
        """
        Health Check
        :return: report
        """
        return JSONResponse(status_code=status.HTTP_200_OK, content={"message": constants.SUCCESS})


def init_middlewares(_app: FastAPI) -> None:
    """
    Middleware initialization.
    """
    _app.add_middleware(
        CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
    )


def start_exception_handlers(_app: FastAPI) -> None:
    """
    Defining Exception Handlers.
    """

    @_app.exception_handler(RequestValidationError)
    async def validation_exception_handler(*args) -> JSONResponse:
        """
        Handler for all the :class:`RequestValidationError` raised within the app.
        """
        exc = args[1]
        logger.exception(f"{exc.__class__.__name__}: {exc.errors()}")
        return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={"error": exc.errors()})

    @_app.exception_handler(CustomException)
    async def custom_exception_handler(*args) -> JSONResponse:
        """
        Handler for all the :class:`CustomException` raised within the app.
        """
        exc = args[1]
        logger.exception(f"{exc.__class__.__name__}: {exc.message}")
        return JSONResponse(
            status_code=exc.status_code,
            content={"status": constants.ERROR, "status_code": exc.status_code, "error": exc.message},
        )


def startup_events(_app: FastAPI) -> None:
    """
    Startup events happen on the starting of the sever
    :param _app: fastapi application
    :return:
    """
    logger.info("Executing all start up functions...")

    @_app.on_event("startup")
    async def starting_scheduler() -> None:
        """
        Startup event.
        """
        logger.info("Starting scheduler")
        scheduler.start()
        logger.info("Added Subscription check job")
        return None


def shutdown_events(_app: FastAPI) -> None:
    """
    All the functions that takes place on the shutdown of the application
    :param _app: fastapi application
    :return:
    """
    logger.info("Executing all shutdown functions...")

    @_app.on_event("shutdown")
    async def shutdown_scheduler() -> None:
        """
        Shutdown event.
        """
        logger.info("Shutting down scheduler")
        scheduler.shutdown()
        return None


def create_app(debug: bool = False) -> FastAPI:
    """
    Create a Initialize the FastAPI app.
    """
    _app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if debug else None,
        redoc_url="/redoc" if debug else None,
    )

    init_routers(_app)
    root_health_path(_app)
    init_middlewares(_app)
    start_exception_handlers(_app)
    startup_events(_app)
    shutdown_events(_app)

    return _app


app = create_app()
