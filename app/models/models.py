from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.db import Base


class UploadRecord(Base):
    __tablename__ = 'uploads'

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ProcessResult(Base):
    __tablename__ = 'process_results'

    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, nullable=True)
    method = Column(String, nullable=False)
    status = Column(String, nullable=False)
    shape = Column(String, nullable=False)
    edge_pixels = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ReportRecord(Base):
    __tablename__ = 'reports'

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, nullable=False)
    pdf_path = Column(String, nullable=False)
    graph_path = Column(String, nullable=False)
    requester_name = Column(String, nullable=True)
    company = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class RepoAnalysisRecord(Base):
    __tablename__ = 'repo_analyses'

    id = Column(Integer, primary_key=True, index=True)
    repo_url = Column(String, nullable=False)
    repo_name = Column(String, nullable=True)
    stars = Column(Integer, nullable=True)
    forks = Column(Integer, nullable=True)
    languages = Column(Text, nullable=True)
    pylint_score = Column(String, nullable=True)
    ai_frameworks = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
