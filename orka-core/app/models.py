from sqlmodel import SQLModel, Field
from typing import List, Optional

class UserOrganizationLink(SQLModel, table=True):
    user_id: str = Field(default="", foreign_key="user.id", primary_key=True)
    org_id: str = Field(default="", foreign_key="organization.id", primary_key=True)
    role: str = Field(default="member")

class User(SQLModel, table=True):
    id: str = Field(default="", primary_key=True)
    email: str = Field(default="", unique=True, index=True)
    full_name: str = Field(default="")
    is_active: bool = Field(default=True)
    role: str = Field(default="member")
    hashed_password: str = Field(default="")

class UserBase(SQLModel):
    email: str = Field(default="")
    full_name: str = Field(default="")
    is_active: bool = Field(default=True)
    role: str = Field(default="member")

class UserCreate(SQLModel):
    email: str = Field(default="")
    password: str = Field(default="")
    full_name: str = Field(default="")

class UserResponse(UserBase):
    id: str = Field(default="")

class Token(SQLModel):
    access_token: str = Field(default="")
    token_type: str = Field(default="bearer")

class TokenData(SQLModel):
    email: str = ""

class Organization(SQLModel, table=True):
    id: str = Field(default="", primary_key=True)
    name: str = Field(default="")
    slug: str = Field(default="", unique=True, index=True)
    created_at: str = Field(default="")

class OrganizationBase(SQLModel):
    name: str = Field(default="")
    slug: str = Field(default="")

class OrganizationCreate(SQLModel):
    name: str = Field(default="")
    slug: str = Field(default="")

class Project(SQLModel, table=True):
    id: str = Field(default="", primary_key=True)
    name: str = Field(default="")
    slug: str = Field(default="")
    description: str = Field(default="")
    organization_id: str = Field(default="", foreign_key="organization.id")
    created_at: str = Field(default="")

class ProjectBase(SQLModel):
    name: str = Field(default="")
    slug: str = Field(default="")
    description: str = Field(default="")

class ProjectCreate(SQLModel):
    name: str = Field(default="")
    slug: str = Field(default="")
    description: str = Field(default="")

class WorkflowRun(SQLModel, table=True):
    id: str = Field(default="", primary_key=True)
    goal: str = Field(default="")
    status: str = Field(default="pending")
    cost_usd: float = Field(default=0.0)
    duration_seconds: float = Field(default=0.0)
    project_id: str = Field(default="", foreign_key="project.id")
    compiled_dsl: str = Field(default="")
    simulation_metrics: str = Field(default="")
    created_at: str = Field(default="")
    updated_at: str = Field(default="")

class WorkflowRunBase(SQLModel):
    goal: str = Field(default="")
    status: str = Field(default="pending")
    cost_usd: float = Field(default=0.0)
    duration_seconds: float = Field(default=0.0)

class WorkflowRunCreate(SQLModel):
    goal: str = Field(default="")
    yaml_dsl: str = Field(default="")

class WorkflowEvent(SQLModel, table=True):
    id: str = Field(default="", primary_key=True)
    run_id: str = Field(default="", foreign_key="workflowrun.id")
    event_type: str = Field(default="")
    message: str = Field(default="")
    metadata_json: str = Field(default="")
    created_at: str = Field(default="")

