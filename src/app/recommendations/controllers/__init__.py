from app.recommendations.controllers.encodings import router as encodings_router
from app.recommendations.controllers.recommendations import router as recommendations_router
from app.recommendations.controllers.verification import router as verification_router

__all__ = ["encodings_router", "verification_router", "recommendations_router"]
