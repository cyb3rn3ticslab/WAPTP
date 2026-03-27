from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean, JSON, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

Base = declarative_base()


class Severity(enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Confidence(enum.Enum):
    CERTAIN = "certain"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNKNOWN = "unknown"


class ScanStatus(enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Target(Base):
    __tablename__ = "targets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(String(2048), nullable=False)
    name = Column(String(255))
    description = Column(Text)
    scope_include = Column(ARRAY(String), default=list)
    scope_exclude = Column(ARRAY(String), default=list)
    max_depth = Column(Integer, default=3)
    rate_limit = Column(Integer, default=10)
    auth_config = Column(JSON)
    headers = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    scans = relationship("Scan", back_populates="target")


class Scan(Base):
    __tablename__ = "scans"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    target_id = Column(UUID(as_uuid=True), ForeignKey("targets.id"))
    status = Column(SQLEnum(ScanStatus), default=ScanStatus.PENDING)
    scan_type = Column(String(50), default="full")
    modules = Column(ARRAY(String), default=list)
    config = Column(JSON)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    target = relationship("Target", back_populates="scans")
    findings = relationship("Finding", back_populates="scan")


class Finding(Base):
    __tablename__ = "findings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scan_id = Column(UUID(as_uuid=True), ForeignKey("scans.id"))
    target_id = Column(UUID(as_uuid=True), ForeignKey("targets.id"))
    
    # Module info
    module_name = Column(String(100))
    module_type = Column(String(20))
    
    # Vulnerability details
    title = Column(String(500))
    description = Column(Text)
    severity = Column(SQLEnum(Severity))
    confidence = Column(SQLEnum(Confidence), default=Confidence.UNKNOWN)
    cvss_score = Column(Float)
    cvss_vector = Column(String(100))
    cwe_id = Column(String(50))
    owasp_category = Column(String(100))
    
    # Location
    url = Column(String(2048))
    parameter = Column(String(255))
    method = Column(String(10))
    
    # Evidence and POC
    evidence = Column(JSON)
    poc = Column(JSON)
    
    # AI Triage
    ai_triage = Column(JSON)
    ai_triage_status = Column(String(20), default="pending")  # pending, completed, failed
    manual_reviewed = Column(Boolean, default=False)
    manual_verdict = Column(String(20))
    
    # Metadata
    tags = Column(ARRAY(String), default=list)
    references = Column(ARRAY(String), default=list)
    remediation = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    scan = relationship("Scan", back_populates="findings")


class Module(Base):
    __tablename__ = "modules"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), unique=True, nullable=False)
    version = Column(String(50))
    description = Column(Text)
    module_type = Column(String(20))  # core, external
    owasp_categories = Column(ARRAY(String), default=list)
    cwe_ids = Column(ARRAY(String), default=list)
    config_schema = Column(JSON)
    enabled = Column(Boolean, default=True)
    endpoint = Column(String(500))  # For external modules (gRPC/HTTP)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
