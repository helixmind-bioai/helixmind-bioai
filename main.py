from fastapi import FastAPI
from app.api import upload, process, report, repo, segment, video
from app.db import init_db

app = FastAPI(title='HELIXMIND BioAI Repository Intelligence')

init_db()

@app.get('/')
def root():
    return {'message': 'HELIXMIND BioAI API funcionando 🚀'}

app.include_router(upload.router, prefix='/api')
app.include_router(process.router, prefix='/api')
app.include_router(report.router, prefix='/api')
app.include_router(repo.router, prefix='/api')
app.include_router(segment.router, prefix='/api')
app.include_router(video.router, prefix='/api')