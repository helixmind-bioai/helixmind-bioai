from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from app.services.repo_analysis import analyze_repository
from app.db import SessionLocal
from app.models import RepoAnalysisRecord

router = APIRouter()

@router.post('/analyze')
def analyze_repo(github_url: str):
    if not github_url:
        raise HTTPException(status_code=400, detail='github_url is required')

    try:
        result = analyze_repository(github_url)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    session = SessionLocal()
    try:
        record = RepoAnalysisRecord(
            repo_url=result.get('repo_url', github_url),
            repo_name=result.get('repo_name'),
            stars=0,
            forks=0,
            languages=str(result.get('extensions', {})),
            pylint_score=str(result.get('pylint_score')) if result.get('pylint_score') is not None else None,
            ai_frameworks=','.join(result.get('ai_frameworks', [])),
        )
        session.add(record)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
    finally:
        session.close()

    return result
