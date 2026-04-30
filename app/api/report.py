from fastapi import APIRouter, HTTPException
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from reportlab.pdfgen import canvas
import os
from app.db import SessionLocal
from app.models import ReportRecord

router = APIRouter()

REPORTS_DIR = 'reports'
os.makedirs(REPORTS_DIR, exist_ok=True)


@router.post('/report')
def generate_report(
    patient_id: str = 'TEST123',
    requester_name: str = 'Solicitante Padrão',
    company: str = 'HelixMind BioAI',
    image_path: str = None,
):
    x = np.linspace(0, 10, 100)
    y = np.sin(x)
    plt.figure()
    plt.plot(x, y)
    plt.title('Exemplo de Análise Médica')
    graph_path = os.path.join(REPORTS_DIR, f'{patient_id}_graph.png')
    plt.savefig(graph_path)
    plt.close()

    pdf_path = os.path.join(REPORTS_DIR, f'{patient_id}_report.pdf')
    c = canvas.Canvas(pdf_path)
    c.drawString(100, 820, f'Relatório Médico - Paciente {patient_id}')
    c.drawString(100, 800, f'Solicitante: {requester_name}')
    c.drawString(100, 780, f'Instituição: {company}')
    c.drawString(100, 760, f'Data de geração: {np.datetime64("now")}')
    c.drawString(100, 740, 'Análise Técnica: Detecção de padrões em imagem médica')
    if image_path and os.path.exists(image_path):
        c.drawImage(image_path, 100, 520, width=400, height=200)
    c.drawImage(graph_path, 100, 300, width=400, height=200)
    c.showPage()
    c.save()

    session = SessionLocal()
    try:
        record = ReportRecord(
            patient_id=patient_id,
            pdf_path=pdf_path,
            graph_path=graph_path,
            requester_name=requester_name,
            company=company,
        )
        session.add(record)
        session.commit()
        session.refresh(record)
    except Exception:
        session.rollback()
        raise HTTPException(status_code=500, detail='Erro ao salvar relatório')
    finally:
        session.close()

    return {'status': 'report_generated', 'pdf': pdf_path, 'graph': graph_path, 'record_id': record.id}