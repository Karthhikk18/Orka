from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select, Session
from typing import List

from app.database import get_db
from app.models import Project, ProjectCreate, UserOrganizationLink, User
from app.auth.dependencies import get_current_active_user

router = APIRouter(prefix="/projects", tags=["Projects"])

def verify_org_membership(org_id: str, user_id: str, db: Session):
    """Verifies that user is a member of the organization."""
    query = select(UserOrganizationLink).where(
        UserOrganizationLink.org_id == org_id,
        UserOrganizationLink.user_id == user_id
    )
    result = db.exec(query).first()
    if not result:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to access resources in this organization."
        )

@router.post("/", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(
    org_id: str,
    proj_in: ProjectCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Creates a new project in the specified organization."""
    verify_org_membership(org_id, current_user.id, db)
    
    slug_check = db.exec(
        select(Project).where(
            Project.organization_id == org_id,
            Project.slug == proj_in.slug
        )
    ).first()
    if slug_check:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A project with this slug already exists in this organization."
        )
        
    db_proj = Project(
        name=proj_in.name,
        slug=proj_in.slug,
        description=proj_in.description,
        organization_id=org_id
    )
    db.add(db_proj)
    db.commit()
    db.refresh(db_proj)
    
    return db_proj

@router.get("/", response_model=List[Project])
def list_projects(
    org_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Lists all projects under the specified organization."""
    verify_org_membership(org_id, current_user.id, db)
    
    return db.exec(
        select(Project).where(Project.organization_id == org_id)
    ).all()
