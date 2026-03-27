from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uuid
from datetime import datetime
from typing import List, Optional

from app.database import init_db, get_db, async_session
from app.models import Target as TargetModel, Scan as ScanModel, Finding as FindingModel, ScanStatus
from app.schemas import TargetCreate, TargetResponse, ScanCreate, ScanResponse, FindingResponse
from app.celery_app import celery_app
from app.tasks import run_scan_task
from app.ai.triage import AITriageService
from app.reports import routes as report_routes

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="WAPTP Core API",
    description="Web Application Penetration Testing Platform",
    version="0.1.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ai_service = AITriageService()

# Include report routes
app.include_router(report_routes.router)

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}

# Target endpoints
@app.post("/api/v1/targets", response_model=TargetResponse)
async def create_target(target: TargetCreate):
    async with async_session() as session:
        db_target = TargetModel(
            id=uuid.uuid4(),
            url=str(target.url),
            name=target.name,
            description=target.description,
            scope_include=target.scope_include or [str(target.url)],
            scope_exclude=target.scope_exclude or [],
            max_depth=target.max_depth,
            rate_limit=target.rate_limit,
            auth_config=target.auth_config,
            headers=target.headers
        )
        session.add(db_target)
        await session.commit()
        await session.refresh(db_target)
        return TargetResponse.from_orm(db_target)

@app.get("/api/v1/targets", response_model=List[TargetResponse])
async def list_targets(skip: int = 0, limit: int = 100):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(TargetModel).offset(skip).limit(limit)
        )
        targets = result.scalars().all()
        return [TargetResponse.from_orm(t) for t in targets]

@app.get("/api/v1/targets/{target_id}", response_model=TargetResponse)
async def get_target(target_id: str):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(TargetModel).where(TargetModel.id == target_id)
        )
        target = result.scalar_one_or_none()
        if not target:
            raise HTTPException(status_code=404, detail="Target not found")
        return TargetResponse.from_orm(target)

# Scan endpoints
@app.post("/api/v1/scans", response_model=ScanResponse)
async def create_scan(scan: ScanCreate, background_tasks: BackgroundTasks):
    async with async_session() as session:
        from sqlalchemy import select
        
        # Verify target exists
        target_result = await session.execute(
            select(TargetModel).where(TargetModel.id == scan.target_id)
        )
        target = target_result.scalar_one_or_none()
        if not target:
            raise HTTPException(status_code=404, detail="Target not found")
        
        # Create scan record
        db_scan = ScanModel(
            id=uuid.uuid4(),
            target_id=scan.target_id,
            status=ScanStatus.PENDING,
            scan_type=scan.scan_type,
            modules=scan.modules or ["xss", "sqli"],
            config=scan.config or {},
            started_at=datetime.utcnow()
        )
        session.add(db_scan)
        await session.commit()
        await session.refresh(db_scan)
        
        # Trigger scan task
        run_scan_task.delay(str(db_scan.id))
        
        return ScanResponse.from_orm(db_scan)

@app.get("/api/v1/scans", response_model=List[ScanResponse])
async def list_scans(skip: int = 0, limit: int = 100):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(ScanModel).order_by(ScanModel.created_at.desc()).offset(skip).limit(limit)
        )
        scans = result.scalars().all()
        return [ScanResponse.from_orm(s) for s in scans]

@app.get("/api/v1/scans/{scan_id}", response_model=ScanResponse)
async def get_scan(scan_id: str):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(ScanModel).where(ScanModel.id == scan_id)
        )
        scan = result.scalar_one_or_none()
        if not scan:
            raise HTTPException(status_code=404, detail="Scan not found")
        return ScanResponse.from_orm(scan)

@app.post("/api/v1/scans/{scan_id}/cancel")
async def cancel_scan(scan_id: str):
    celery_app.control.revoke(scan_id, terminate=True)
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(ScanModel).where(ScanModel.id == scan_id)
        )
        scan = result.scalar_one_or_none()
        if scan:
            scan.status = ScanStatus.CANCELLED
            await session.commit()
    return {"message": "Scan cancelled"}

# Finding endpoints
@app.get("/api/v1/scans/{scan_id}/findings", response_model=List[FindingResponse])
async def get_scan_findings(scan_id: str, severity: Optional[str] = None):
    async with async_session() as session:
        from sqlalchemy import select, and_
        query = select(FindingModel).where(FindingModel.scan_id == scan_id)
        if severity:
            query = query.where(FindingModel.severity == severity)
        result = await session.execute(query)
        findings = result.scalars().all()
        return [FindingResponse.from_orm(f) for f in findings]

@app.get("/api/v1/findings/{finding_id}", response_model=FindingResponse)
async def get_finding(finding_id: str):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(FindingModel).where(FindingModel.id == finding_id)
        )
        finding = result.scalar_one_or_none()
        if not finding:
            raise HTTPException(status_code=404, detail="Finding not found")
        return FindingResponse.from_orm(finding)

@app.post("/api/v1/findings/{finding_id}/triage")
async def triage_finding(finding_id: str):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(FindingModel).where(FindingModel.id == finding_id)
        )
        finding = result.scalar_one_or_none()
        if not finding:
            raise HTTPException(status_code=404, detail="Finding not found")
        
        # Run AI triage
        triage_result = await ai_service.triage_finding(finding)
        finding.ai_triage = triage_result
        finding.ai_triage_status = "completed"
        await session.commit()
        
        return {"triage": triage_result}

@app.post("/api/v1/findings/{finding_id}/verify")
async def verify_finding(finding_id: str, verdict: str, notes: Optional[str] = None):
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(FindingModel).where(FindingModel.id == finding_id)
        )
        finding = result.scalar_one_or_none()
        if not finding:
            raise HTTPException(status_code=404, detail="Finding not found")
        
        finding.manual_reviewed = True
        finding.manual_verdict = verdict
        await session.commit()
        
        return {"message": "Finding verified", "verdict": verdict}
