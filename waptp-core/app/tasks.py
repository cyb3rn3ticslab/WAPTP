import asyncio
from typing import List
from app.celery_app import celery_app
from app.modules.xss_scanner import XSSScanner
from app.modules.sqli_scanner import SQLiScanner
from app.database import async_session
from app.models import Scan as ScanModel, Finding as FindingModel, ScanStatus
from sqlalchemy import select

@celery_app.task(bind=True, max_retries=3)
def run_scan_task(self, scan_id: str):
    """Main scan orchestration task"""
    asyncio.run(_run_scan(scan_id, self))

async def _run_scan(scan_id: str, task):
    async with async_session() as session:
        # Get scan details
        result = await session.execute(
            select(ScanModel).where(ScanModel.id == scan_id)
        )
        scan = result.scalar_one_or_none()
        if not scan:
            return {"error": "Scan not found"}
        
        # Update status
        scan.status = ScanStatus.RUNNING
        await session.commit()
        
        try:
            # Get target
            from app.models import Target as TargetModel
            target_result = await session.execute(
                select(TargetModel).where(TargetModel.id == scan.target_id)
            )
            target = target_result.scalar_one()
            
            findings = []
            
            # Run each module
            for module_name in scan.modules:
                if module_name == "xss":
                    scanner = XSSScanner()
                    module_findings = await scanner.scan(target, scan.config or {})
                    findings.extend(module_findings)
                elif module_name == "sqli":
                    scanner = SQLiScanner()
                    module_findings = await scanner.scan(target, scan.config or {})
                    findings.extend(module_findings)
            
            # Save findings
            for finding_data in findings:
                finding = FindingModel(
                    scan_id=scan_id,
                    target_id=target.id,
                    **finding_data
                )
                session.add(finding)
            
            # Update scan status
            scan.status = ScanStatus.COMPLETED
            from datetime import datetime
            scan.completed_at = datetime.utcnow()
            await session.commit()
            
            return {
                "scan_id": scan_id,
                "findings_count": len(findings),
                "status": "completed"
            }
            
        except Exception as e:
            scan.status = ScanStatus.FAILED
            await session.commit()
            raise task.retry(exc=e, countdown=60)
