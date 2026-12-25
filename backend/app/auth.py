
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from jwt import InvalidTokenError
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from pwdlib import PasswordHash

from app.config import settings
from app.db import connection
from app.demo_context import Principal


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"],
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/auth/login"
)

password_hasher = PasswordHash.recommended()
DUMMY_HASH = password_hasher.hash("dummy-password")


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class UserResponse(BaseModel):
    id: str
    email: str
    tenant_id: str
    role: str


def jwt_secret():
    secret = settings().jwt_secret

    if len(secret) < 32:
        raise RuntimeError("Configure JWT_SECRET in .env")

    return secret


def create_access_token(user_id: str):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": user_id,
        "iss": settings().jwt_issuer,
        "aud": settings().jwt_audience,
        "iat": now,
        "exp": now + timedelta(
            minutes=settings().jwt_expire_minutes
        ),
        "jti": str(uuid.uuid4()),
    }

    return jwt.encode(
        payload,
        jwt_secret(),
        algorithm="HS256",
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
):
    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired access token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            jwt_secret(),
            algorithms=["HS256"],
            issuer=settings().jwt_issuer,
            audience=settings().jwt_audience,
            options={
                "require": [
                    "sub", "iss", "aud", "iat", "exp", "jti"
                ]
            },
        )

        user_id = str(uuid.UUID(payload["sub"]))

    except (InvalidTokenError, ValueError, KeyError):
        raise unauthorized from None

    with connection() as conn:
        user = conn.execute(
            """
            SELECT id, email, tenant_id, role
            FROM users
            WHERE id = %s AND is_active = TRUE
            """,
            (user_id,),
        ).fetchone()

    if not user:
        raise unauthorized

    return user


def get_current_principal(
    user=Depends(get_current_user),
):
    return Principal(
        subject=str(user["id"]),
        tenant=user["tenant_id"],
        groups=("workspace",),
        admin=(user["role"] == "admin"),
    )


@router.post("/register", response_model=UserResponse)
def register(body: RegisterRequest):
    email = str(body.email).strip().lower()
    user_id = uuid.uuid4()

    with connection() as conn:
        existing = conn.execute(
            "SELECT 1 FROM users WHERE email = %s",
            (email,),
        ).fetchone()

        if existing:
            raise HTTPException(
                status_code=409,
                detail="Account already exists",
            )

        conn.execute(
            """
            INSERT INTO users
            (id, email, password_hash, tenant_id, role)
            VALUES (%s, %s, %s, %s, 'user')
            """,
            (
                user_id,
                email,
                password_hasher.hash(body.password),
                "demo-workspace",
            ),
        )

    return {
        "id": str(user_id),
        "email": email,
        "tenant_id": "demo-workspace",
        "role": "user",
    }


@router.post("/login")
def login(
    form: OAuth2PasswordRequestForm = Depends(),
):
    email = form.username.strip().lower()

    with connection() as conn:
        user = conn.execute(
            """
            SELECT id, password_hash
            FROM users
            WHERE email = %s AND is_active = TRUE
            """,
            (email,),
        ).fetchone()

    valid = password_hasher.verify(
        form.password,
        user["password_hash"] if user else DUMMY_HASH,
    )

    if not user or not valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    return {
        "access_token": create_access_token(
            str(user["id"])
        ),
        "token_type": "bearer",
    }


@router.get("/me", response_model=UserResponse)
def me(user=Depends(get_current_user)):
    return {
        "id": str(user["id"]),
        "email": user["email"],
        "tenant_id": user["tenant_id"],
        "role": user["role"],
    }
