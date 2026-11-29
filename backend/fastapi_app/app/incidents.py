

import secrets

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db

from app.schemas import (
    ErrorLogCreate,
    ErrorLogResponse,
    CIIncidentCreate
)

from app.error_service import (
    save_error,
    save_ci_incident
)


router = APIRouter(
    prefix="/incidents",
    tags=["Incidents"]
)


# =====================================================
# BEARER TOKEN AUTHENTICATION
# =====================================================

security = HTTPBearer(auto_error=False)


def verify_ci_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    # Check whether the server has a configured token
    if not settings.CI_API_TOKEN:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CI API authentication is not configured."
        )

    # Check whether the request contains a Bearer token
    if credentials is None:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Compare the received token with the configured token
    is_valid = secrets.compare_digest(
        credentials.credentials,
        settings.CI_API_TOKEN
    )

    if not is_valid:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return True


# =====================================================
# EXISTING CHATBOT ENDPOINT
# =====================================================

@router.post("/", response_model=ErrorLogResponse)
def create_incident(
    error: ErrorLogCreate,
    db: Session = Depends(get_db)
):

    result = save_error(
        db=db,
        error_message=error.error_message
    )

    return result


# =====================================================
# GITHUB ACTIONS / JENKINS ENDPOINT
# =====================================================

@router.post("/ci")
def create_ci_incident(
    incident: CIIncidentCreate,
    authenticated: bool = Depends(verify_ci_token),
    db: Session = Depends(get_db)
):

    try:

        result = save_ci_incident(
            db=db,
            incident_data=incident.model_dump()
        )

        return result

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process CI/CD incident: {str(e)}"
        )
