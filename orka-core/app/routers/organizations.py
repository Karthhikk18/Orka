from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select, Session
from typing import List

from app.database import get_db
from app.models import Organization, OrganizationCreate, UserOrganizationLink, User
from app.auth.dependencies import get_current_active_user

router = APIRouter(prefix="/organizations", tags=["Organizations"])

@router.post("/", response_model=Organization, status_code=status.HTTP_201_CREATED)
def create_organization(
    org_in: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Creates a new organization and links the creator as owner."""
    slug_check = db.exec(select(Organization).where(Organization.slug == org_in.slug)).first()
    if slug_check:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Organization slug is already in use."
        )
        
    db_org = Organization(name=org_in.name, slug=org_in.slug)
    db.add(db_org)
    db.commit()
    db.refresh(db_org)
    
    link = UserOrganizationLink(
        user_id=current_user.id,
        org_id=db_org.id,
        role="owner"
    )
    db.add(link)
    db.commit()
    db.refresh(db_org)
    
    return db_org

@router.get("/", response_model=List[Organization])
def list_organizations(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Lists all organizations the user is a member of."""
    query = (
        select(Organization)
        .join(UserOrganizationLink)
        .where(UserOrganizationLink.user_id == current_user.id)
    )
    return db.exec(query).all()
