import json
import logging
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.core.config import settings
from app.core.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account."""
    existing = db.query(User).filter(User.email == user_data.email.lower().strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    user = User(
        email=user_data.email.lower().strip(),
        password_hash=get_password_hash(user_data.password),
        name=user_data.name.strip(),
        settings={},
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            settings=user.settings,
            gmail_connected=user.gmail_oauth_token is not None,
            outlook_connected=user.outlook_oauth_token is not None,
            created_at=user.created_at,
            updated_at=user.updated_at,
        ),
    )


@router.post("/login", response_model=TokenResponse)
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    """Authenticate user and return JWT token."""
    user = db.query(User).filter(User.email == user_data.email.lower().strip()).first()
    if not user or not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            name=user.name,
            settings=user.settings,
            gmail_connected=user.gmail_oauth_token is not None,
            outlook_connected=user.outlook_oauth_token is not None,
            created_at=user.created_at,
            updated_at=user.updated_at,
        ),
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Refresh the JWT access token."""
    access_token = create_access_token(
        data={"sub": str(current_user.id)},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return TokenResponse(
        access_token=access_token,
        user=UserResponse(
            id=current_user.id,
            email=current_user.email,
            name=current_user.name,
            settings=current_user.settings,
            gmail_connected=current_user.gmail_oauth_token is not None,
            outlook_connected=current_user.outlook_oauth_token is not None,
            created_at=current_user.created_at,
            updated_at=current_user.updated_at,
        ),
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get the current authenticated user's profile."""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        name=current_user.name,
        settings=current_user.settings,
        gmail_connected=current_user.gmail_oauth_token is not None,
        outlook_connected=current_user.outlook_oauth_token is not None,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
    )


@router.get("/gmail/redirect")
def gmail_oauth_redirect():
    """Redirect user to Google OAuth consent screen."""
    if not settings.GMAIL_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gmail OAuth not configured. Set GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET.",
        )

    scopes = [
        "https://www.googleapis.com/auth/gmail.send",
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/userinfo.email",
    ]

    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.GMAIL_CLIENT_ID}"
        f"&redirect_uri={settings.GMAIL_REDIRECT_URI}"
        "&response_type=code"
        f"&scope={' '.join(scopes)}"
        "&access_type=offline"
        "&prompt=consent"
    )

    return RedirectResponse(url=auth_url)


@router.get("/gmail/callback")
def gmail_oauth_callback(
    code: str,
    db: Session = Depends(get_db),
):
    """Handle Gmail OAuth callback, exchange code for tokens."""
    if not settings.GMAIL_CLIENT_ID or not settings.GMAIL_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gmail OAuth not configured",
        )

    try:
        import httpx

        token_response = httpx.post(
            "https://oauth2.googleapis.com/token",
            data={
                "code": code,
                "client_id": settings.GMAIL_CLIENT_ID,
                "client_secret": settings.GMAIL_CLIENT_SECRET,
                "redirect_uri": settings.GMAIL_REDIRECT_URI,
                "grant_type": "authorization_code",
            },
            timeout=30.0,
        )

        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to exchange code for token: {token_response.text}",
            )

        tokens = token_response.json()

        # Get user info from Google
        userinfo_response = httpx.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
            timeout=30.0,
        )

        if userinfo_response.status_code == 200:
            userinfo = userinfo_response.json()
            google_email = userinfo.get("email", "")

            # Find user by email or store token for later association
            user = db.query(User).filter(User.email == google_email).first()
            if user:
                user.gmail_oauth_token = json.dumps(tokens)
                db.commit()

        # Redirect to frontend with success
        return RedirectResponse(
            url=f"{settings.FRONTEND_URL}/settings?gmail=connected"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gmail OAuth callback error: {e}")
        return RedirectResponse(
            url=f"{settings.FRONTEND_URL}/settings?gmail=error&message={str(e)}"
        )


@router.get("/outlook/redirect")
def outlook_oauth_redirect():
    """Redirect user to Microsoft OAuth consent screen."""
    if not settings.OUTLOOK_CLIENT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Outlook OAuth not configured. Set OUTLOOK_CLIENT_ID and OUTLOOK_CLIENT_SECRET.",
        )

    scopes = "Mail.Send Mail.ReadWrite User.Read offline_access"

    auth_url = (
        f"https://login.microsoftonline.com/{settings.OUTLOOK_TENANT_ID}/oauth2/v2.0/authorize"
        f"?client_id={settings.OUTLOOK_CLIENT_ID}"
        f"&redirect_uri={settings.OUTLOOK_REDIRECT_URI}"
        "&response_type=code"
        f"&scope={scopes}"
        "&response_mode=query"
    )

    return RedirectResponse(url=auth_url)


@router.get("/outlook/callback")
def outlook_oauth_callback(
    code: str,
    db: Session = Depends(get_db),
):
    """Handle Outlook OAuth callback, exchange code for tokens."""
    if not settings.OUTLOOK_CLIENT_ID or not settings.OUTLOOK_CLIENT_SECRET:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Outlook OAuth not configured",
        )

    try:
        import httpx

        token_response = httpx.post(
            f"https://login.microsoftonline.com/{settings.OUTLOOK_TENANT_ID}/oauth2/v2.0/token",
            data={
                "code": code,
                "client_id": settings.OUTLOOK_CLIENT_ID,
                "client_secret": settings.OUTLOOK_CLIENT_SECRET,
                "redirect_uri": settings.OUTLOOK_REDIRECT_URI,
                "grant_type": "authorization_code",
                "scope": "Mail.Send Mail.ReadWrite User.Read offline_access",
            },
            timeout=30.0,
        )

        if token_response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to exchange code for token: {token_response.text}",
            )

        tokens = token_response.json()

        # Get user info from Microsoft Graph
        userinfo_response = httpx.get(
            "https://graph.microsoft.com/v1.0/me",
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
            timeout=30.0,
        )

        if userinfo_response.status_code == 200:
            userinfo = userinfo_response.json()
            ms_email = userinfo.get("mail") or userinfo.get("userPrincipalName", "")

            user = db.query(User).filter(User.email == ms_email.lower()).first()
            if user:
                user.outlook_oauth_token = json.dumps(tokens)
                db.commit()

        return RedirectResponse(
            url=f"{settings.FRONTEND_URL}/settings?outlook=connected"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Outlook OAuth callback error: {e}")
        return RedirectResponse(
            url=f"{settings.FRONTEND_URL}/settings?outlook=error&message={str(e)}"
        )
