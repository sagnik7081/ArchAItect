from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.db.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)

    projects = relationship("Project", back_populates="owner")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    requirements = Column(Text, nullable=False)

    # ✅ STORED AI OUTPUTS
    analysis = Column(Text, nullable=True)
    architecture = Column(Text, nullable=True)

    # ✅ VERSIONING
    architecture_version = Column(Integer, default=1)

    user_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="projects")

    versions = relationship(
        "ArchitectureVersion",
        back_populates="project",
        cascade="all, delete-orphan"
    )


class ArchitectureVersion(Base):
    __tablename__ = "architecture_versions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    version = Column(Integer, nullable=False)
    architecture = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="versions")
