from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import json
import time

from app.db.database import get_db
from app.db.models import Project, ArchitectureVersion
from app.projects.schemas import ProjectCreate, ProjectResponse
from app.core.security import get_current_user

from app.agents.requirement_agent import analyze_requirements
from app.agents.architecture_agent import generate_architecture
from app.agents.diagram_agent import generate_mermaid_diagram
from app.agents.architecture_explainer_agent import explain_architecture
from app.agents.architecture_scorer_agent import score_architecture
from app.agents.architecture_improver_agent import improve_architecture
from app.agents.cloud_cost_agent import estimate_cloud_cost
from app.agents.architecture_diff_explainer_agent import explain_architecture_diff
from fastapi import HTTPException, Depends

from app.db.models import User


router = APIRouter()

# =========================================================
# FRONTEND DEMO SCHEMA (UNCHANGED)
# =========================================================
class ProjectRequest(BaseModel):
    name: str
    requirements: str


# =========================================================
# AUTH + DB ROUTES
# =========================================================

@router.get("/protected")
def protected_route(current_user=Depends(get_current_user)):
    return {"message": "You are authorized", "user": current_user.email}


@router.post("/", response_model=ProjectResponse)
def create_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    new_project = Project(
        name=project.name,
        requirements=project.requirements,
        user_id=current_user.id
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project


@router.get("/", response_model=list[ProjectResponse])
def list_my_projects(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return db.query(Project).filter(Project.user_id == current_user.id).all()


# =========================================================
# ANALYZE
# =========================================================
@router.get("/{project_id}/analyze")
def analyze_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    analysis = analyze_requirements(project.requirements)
    project.analysis = json.dumps(analysis)
    db.commit()

    return {"analysis": analysis}


# =========================================================
# ARCHITECTURE + VERSIONING
# =========================================================
@router.get("/{project_id}/architecture")
def generate_project_architecture(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    analysis = json.loads(project.analysis)
    architecture = generate_architecture(analysis)

    project.architecture_version += 1

    version_entry = ArchitectureVersion(
        project_id=project.id,
        version=project.architecture_version,
        architecture=json.dumps(architecture)
    )

    project.architecture = json.dumps(architecture)

    db.add(version_entry)
    db.commit()

    return {
        "version": project.architecture_version,
        "architecture": architecture
    }


# =========================================================
# LIST VERSIONS
# =========================================================
@router.get("/{project_id}/architecture/versions")
def list_architecture_versions(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    versions = db.query(ArchitectureVersion).filter(
        ArchitectureVersion.project_id == project_id
    ).order_by(ArchitectureVersion.version.desc()).all()

    return [
        {"version": v.version, "created_at": v.created_at}
        for v in versions
    ]


# =========================================================
# GET SPECIFIC VERSION
# =========================================================
@router.get("/{project_id}/architecture/version/{version}")
def get_architecture_version(
    project_id: int,
    version: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    record = db.query(ArchitectureVersion).filter(
        ArchitectureVersion.project_id == project_id,
        ArchitectureVersion.version == version
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Version not found")

    architecture = json.loads(record.architecture)
    diagram = generate_mermaid_diagram(architecture)
    explanation = explain_architecture({}, architecture)

    return {
        "version": version,
        "architecture": architecture,
        "diagram": diagram,
        "explanation": explanation
    }


# =========================================================
# DIAGRAM (LATEST)
# =========================================================
@router.get("/{project_id}/architecture/diagram")
def generate_architecture_diagram(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.architecture:
        raise HTTPException(status_code=404, detail="Architecture not found")

    architecture = json.loads(project.architecture)
    diagram = generate_mermaid_diagram(architecture)

    return {"diagram": diagram}


# =========================================================
# EXPLAIN (LATEST)
# =========================================================
@router.get("/{project_id}/architecture/explain")
def explain_project_architecture(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.architecture:
        raise HTTPException(status_code=404, detail="Data missing")

    architecture = json.loads(project.architecture)
    explanation = explain_architecture({}, architecture)

    return {"explanation": explanation}


# =========================================================
# 🔥 VERSION COMPARISON (FIXED + AI DIFF)
# =========================================================
@router.get("/{project_id}/architecture/compare")
def compare_architecture_versions(
    project_id: int,
    from_version: int,
    to_version: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    v1 = db.query(ArchitectureVersion).filter(
        ArchitectureVersion.project_id == project_id,
        ArchitectureVersion.version == from_version
    ).first()

    v2 = db.query(ArchitectureVersion).filter(
        ArchitectureVersion.project_id == project_id,
        ArchitectureVersion.version == to_version
    ).first()

    if not v1 or not v2:
        raise HTTPException(status_code=404, detail="Version not found")

    arch1 = json.loads(v1.architecture)
    arch2 = json.loads(v2.architecture)

    diff = {
        "added": list(set(arch2.keys()) - set(arch1.keys())),
        "removed": list(set(arch1.keys()) - set(arch2.keys())),
        "modified": [
            k for k in arch1.keys() & arch2.keys()
            if arch1[k] != arch2[k]
        ]
    }

    ai_summary = explain_architecture_diff(arch1, arch2, diff)

    return {
        "from_version": from_version,
        "to_version": to_version,
        **diff,
        "ai_summary": ai_summary
    }


@router.get("/{project_id}/architecture/score")
def score_project_architecture(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.architecture:
        raise HTTPException(status_code=404, detail="Architecture not found")

    architecture = json.loads(project.architecture)
    score = score_architecture(architecture)

    return score



# =========================================================
# 🔥 A. IMPROVE ARCHITECTURE (NEW)
# =========================================================

@router.get("/{project_id}/architecture/improve")
def improve_project_architecture(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.architecture:
        raise HTTPException(status_code=404, detail="Architecture not found")

    architecture = json.loads(project.architecture)
    score = score_architecture(architecture)

    improved_arch = improve_architecture(architecture, score)

    project.architecture_version += 1

    version_entry = ArchitectureVersion(
        project_id=project.id,
        version=project.architecture_version,
        architecture=json.dumps(improved_arch)
    )

    project.architecture = json.dumps(improved_arch)

    db.add(version_entry)
    db.commit()

    return {
        "version": project.architecture_version,
        "architecture": improved_arch
    }


# =========================================================
# 💰 C. CLOUD COST ESTIMATION (NEW)
# =========================================================

@router.get("/{project_id}/architecture/cost")
def estimate_architecture_cost(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.architecture:
        raise HTTPException(status_code=404, detail="Architecture not found")

    architecture = json.loads(project.architecture)
    cost = estimate_cloud_cost(architecture)

    return cost


@router.get("/{project_id}/architecture/score-trend")
def architecture_score_trend(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    versions = (
        db.query(ArchitectureVersion)
        .filter(ArchitectureVersion.project_id == project_id)
        .order_by(ArchitectureVersion.version.asc())
        .all()
    )

    trend = []

    for v in versions[-5:]:  # 🔥 LIMIT TO LAST 5 VERSIONS ONLY
        architecture = json.loads(v.architecture)

        score = score_architecture(architecture)

        trend.append({
            "version": v.version,
            "scalability": score.get("scalability_score", 0),
            "security": score.get("security_score", 0),
            "cost": score.get("cost_score", 0),
            "reliability": score.get("reliability_score", 0),
            "maintainability": score.get("maintainability_score", 0),
        })

        time.sleep(1)  # 🔥 throttle calls

    return {"trend": trend}



@router.get("/{project_id}/architecture/report")
def architecture_report(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == current_user.id
    ).first()

    if not project or not project.architecture:
        raise HTTPException(status_code=404, detail="Architecture not found")

    architecture = json.loads(project.architecture)
    score = score_architecture(architecture)
    cost = estimate_cloud_cost(architecture)
    explanation = explain_architecture({}, architecture)

    return {
        "project": project.name,
        "architecture": architecture,
        "score": score,
        "cost": cost,
        "explanation": explanation
    }



@router.delete("/{project_id}/architecture/version/{version}")
def delete_architecture_version(
    project_id: int,
    version: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    architecture = db.query(ArchitectureVersion).filter(
        ArchitectureVersion.project_id == project_id,
        ArchitectureVersion.version == version
    ).first()

    if not architecture:
        raise HTTPException(status_code=404, detail="Architecture version not found")

    db.delete(architecture)
    db.commit()

    return {"message": f"Architecture version v{version} deleted successfully"}
