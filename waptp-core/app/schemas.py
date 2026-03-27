from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

class TargetCreate(BaseModel):
    url: HttpUrl
    name: Optional[str] = None
    description: Optional[str] = None
    scope_include: Optional[List[str]] = None
    scope_exclude: Optional[List[str]] = None
    max_depth: int = 3
    rate_limit: int = 10
    auth_config: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, str]] = None

class TargetResponse(BaseModel):
    id: UUID
    url: str
    name: Optional[str]
    description: Optional[str]
    scope_include: List[str]
    scope_exclude: List[str]
    max_depth: int
    rate_limit: int
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

class ScanCreate(BaseModel):
    target_id: UUID
    scan_type: str = "full"
    modules: Optional[List[str]] = None
    config: Optional[Dict[str, Any]] = None

class ScanResponse(BaseModel):
    id: UUID
    target_id: UUID
    status: str
    scan_type: str
    modules: List[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class POC(BaseModel):
    description: str
    curl_command: Optional[str] = None
    reproduction_steps: List[str] = Field(default_factory=list)
    request_raw: Optional[str] = None
    response_raw: Optional[str] = None
    exploit_script: Optional[str] = None
    verified: bool = False

class Evidence(BaseModel):
    type: str
    data: Any
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)

class AITriageResult(BaseModel):
    is_false_positive: bool
    confidence: str
    reasoning: str
    suggested_severity: Optional[str] = None
    suggested_title: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    model_used: str
    triaged_at: datetime

class FindingResponse(BaseModel):
    id: UUID
    scan_id: UUID
    target_id: UUID
    module_name: str
    title: str
    description: str
    severity: str
    confidence: str
    cvss_score: Optional[float]
    cwe_id: Optional[str]
    owasp_category: Optional[str]
    url: str
    parameter: Optional[str]
    method: str
    evidence: List[Evidence] = Field(default_factory=list)
    poc: Optional[POC] = None
    ai_triage: Optional[AITriageResult] = None
    manual_reviewed: bool
    manual_verdict: Optional[str]
    tags: List[str]
    references: List[str]
    remediation: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
