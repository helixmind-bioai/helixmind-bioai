import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root():
    response = client.get('/')
    assert response.status_code == 200
    assert response.json()['message'] == 'HELIXMIND BioAI API funcionando 🚀'


def test_report_generation():
    response = client.post('/api/report', params={'patient_id': 'TEST123', 'requester_name': 'Test User', 'company': 'HelixMind'})
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'report_generated'
    assert data['pdf'].endswith('_report.pdf')
    assert os.path.exists(data['pdf'])


def test_process_endpoint():
    image_path = 'image/logo.jpeg'
    response = client.get('/api/process', params={'path': image_path, 'method': 'canny'})
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'processed'
    assert 'shape' in data
    assert data['edge_pixels'] >= 0


def test_upload_endpoint():
    file_content = b'Hello HelixMind'
    response = client.post('/api/upload', files={'file': ('test.txt', file_content, 'text/plain')})
    assert response.status_code == 400
    assert 'Formato não suportado' in response.json()['detail']
