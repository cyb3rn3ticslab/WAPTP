from enum import Enum
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl, validator


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Confidence(str, Enum):
    CERTAIN = "certain"      # Confirmed via exploitation
    HIGH = "high"            # Strong evidence, likely true
    MEDIUM = "medium"        # Some evidence, needs review
    LOW = "low"              # Weak evidence, likely false positive
    UNKNOWN = "unknown"      # Not yet triaged


class ScanStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ModuleType(str, Enum):
    CORE = "core"            # Built-in Celery workers
    EXTERNAL = "external"    # Containerized microservices


class AuthType(str, Enum):
    NONE = "none"
    BASIC = "basic"
    BEARER = "bearer"
    API_KEY = "api_key"
    COOKIE = "cookie"
    FORM = "form"


class Target(BaseModel):
    """Target definition with scope validation"""
    id: Optional[str] = None
    url: HttpUrl
    name: Optional[str] = None
    description: Optional[str] = None
    scope_include: List[str] = Field(default_factory=list, description="URL patterns to include")
    scope_exclude: List[str] = Field(default_factory=list, description="URL patterns to exclude")
    max_depth: int = Field(default=3, ge=1, le=10)
    rate_limit: int = Field(default=10, ge=1, le=1000, description="Requests per second")
    auth_config: Optional[Dict[str, Any]] = None
    headers: Optional[Dict[str, str]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @validator('scope_include')
    def validate_scope(cls, v, values):
        if not v and 'url' in values:
            # Default scope is the target domain
            return [str(values['url'])]
        return v


class ScopeValidation(BaseModel):
    """Scope validation result"""
    url: str
    is_in_scope: bool
    matched_pattern: Optional[str] = None
    excluded_by: Optional[str] = None


class POC(BaseModel):
    """Proof of Concept for a vulnerability"""
    description: str
    curl_command: Optional[str] = None
    reproduction_steps: List[str] = Field(default_factory=list)
    request_raw: Optional[str] = None
    response_raw: Optional[str] = None
    screenshot_path: Optional[str] = None
    video_path: Optional[str] = None
    exploit_script: Optional[str] = None  # Python/bash script to reproduce
    verified: bool = False
    verification_method: Optional[str] = None  # "exploitation", "pattern_match", "manual"


class Evidence(BaseModel):
    """Evidence collected for a finding"""
    type: str  # "request", "response", "screenshot", "log", "error"
    data: Any
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AITriageResult(BaseModel):
    """AI triage analysis result"""
    is_false_positive: bool
    confidence: Confidence
    reasoning: str
    suggested_severity: Optional[Severity] = None
    suggested_title: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    model_used: str
    triaged_at: datetime = Field(default_factory=datetime.utcnow)


class Finding(BaseModel):
    """Vulnerability finding"""
    id: Optional[str] = None
    scan_id: str
    target_id: str
    module_name: str
    module_type: ModuleType
    
    # Vulnerability details
    title: str
    description: str
    severity: Severity
    confidence: Confidence = Confidence.UNKNOWN
    cvss_score: Optional[float] = None
    cvss_vector: Optional[str] = None
    cwe_id: Optional[str] = None
    owasp_category: Optional[str] = None
    
    # Location
    url: str
    parameter: Optional[str] = None
    method: str = "GET"
    
    # Evidence and POC
    evidence: List[Evidence] = Field(default_factory=list)
    poc: Optional[POC] = None
    
    # AI Triage
    ai_triage: Optional[AITriageResult] = None
    manual_reviewed: bool = False
    manual_verdict: Optional[str] = None  # "confirmed", "false_positive", "duplicate"
    
    # Metadata
    tags: List[str] = Field(default_factory=list)
    references: List[str] = Field(default_factory=list)
    remediation: Optional[str] = None
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None


class ScanConfig(BaseModel):
    """Scan configuration"""
    target: Target
    modules: List[str]  # List of module names to run
    scan_type: str = "full"  # "full", "quick", "custom"
    parallel_modules: int = Field(default=3, ge=1, le=10)
    enable_ai_triage: bool = True
    ai_triage_mode: str = "realtime"  # "realtime", "batch", "both"
    enable_poc_generation: bool = True
    enable_exploitation: bool = True  # Careful exploitation
    custom_payloads: Optional[List[str]] = None
    custom_headers: Optional[Dict[str, str]] = None


class ScanResult(BaseModel):
    """Complete scan result"""
    scan_id: str
    target: Target
    status: ScanStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    findings: List[Finding] = Field(default_factory=list)
    summary: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)


class ModuleInfo(BaseModel):
    """Module metadata"""
    name: str
    version: str
    description: str
    module_type: ModuleType
    owasp_categories: List[str] = Field(default_factory=list)
    cwe_ids: List[str] = Field(default_factory=list)
    config_schema: Optional[Dict[str, Any]] = None
    enabled: bool = True
