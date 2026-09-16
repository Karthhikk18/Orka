from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select, Session
import uuid
from datetime import timedelta, datetime, timezone
from typing import Dict, Any

from app.database import get_db
from app.models import (
    User, UserCreate, UserResponse, Token, 
    Organization, Project, UserOrganizationLink
)
from app.auth.security import get_password_hash, verify_password, create_access_token
from app.auth.dependencies import get_current_active_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    user_in: UserCreate,
    db: Session = Depends(get_db)
):
    """Registers a new user and auto-provisions a default organization and project."""
    # Check if user already exists
    existing_user = db.exec(select(User).where(User.email == user_in.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address already exists."
        )

    # Create new user
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    db_user = User(
        id=user_id,
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=get_password_hash(user_in.password),
        role="member"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # Create a default organization for the user
    user_name_prefix = user_in.full_name.split()[0] if user_in.full_name else "User"
    org_slug = f"{user_name_prefix.lower()}-org"
    
    slug_check = db.exec(select(Organization).where(Organization.slug == org_slug)).first()
    if slug_check:
        org_slug = f"{org_slug}-{db_user.id[-4:]}"
        
    db_org = Organization(
        id=f"org_{uuid.uuid4().hex[:12]}",
        name=f"{user_name_prefix}'s Organization",
        slug=org_slug,
        created_at=datetime.now(timezone.utc).isoformat()
    )
    db.add(db_org)
    db.commit()
    db.refresh(db_org)

    # Link user to organization as owner
    link = UserOrganizationLink(
        user_id=db_user.id,
        org_id=db_org.id,
        role="owner"
    )
    db.add(link)

    # Create default project
    db_proj = Project(
        id=f"proj_{uuid.uuid4().hex[:12]}",
        name="Default Project",
        slug="default-project",
        description="Auto-provisioned default ORKA workspace project.",
        organization_id=db_org.id,
        created_at=datetime.now(timezone.utc).isoformat()
    )
    db.add(db_proj)
    
    db.commit()
    db.refresh(db_user)
    
    return db_user

@router.post("/login", response_model=Token)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Authenticates username/email password credentials and yields JWT token."""
    user = db.exec(select(User).where(User.email == form_data.username)).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password"
        )
        
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
        
    access_token = create_access_token(subject=user.email)
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=Dict[str, Any])
def get_user_profile(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Returns profile and associated organization details for the logged-in user."""
    query = (
        select(Organization, UserOrganizationLink.role)
        .join(UserOrganizationLink, UserOrganizationLink.org_id == Organization.id)
        .where(UserOrganizationLink.user_id == current_user.id)
    )
    org_records = db.exec(query).all()

    orgs = []
    for org, role in org_records:
        projects = db.exec(select(Project).where(Project.organization_id == org.id)).all()
        orgs.append({
            "id": org.id,
            "name": org.name,
            "slug": org.slug,
            "role": role,
            "projects": [{"id": p.id, "name": p.name, "slug": p.slug} for p in projects]
        })

    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "organizations": orgs
    }
