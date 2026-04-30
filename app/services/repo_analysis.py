import os
import re
import shutil
import subprocess
import sys
import tempfile
from typing import List, Dict

os.environ.setdefault('GIT_PYTHON_REFRESH', 'quiet')
try:
    from git import Repo
except Exception:
    Repo = None

AI_FRAMEWORK_PATTERNS = {
    'PyTorch': [r'\bimport\s+torch', r'\bfrom\s+torch', r'\btorch\.nn\b'],
    'TensorFlow': [r'\bimport\s+tensorflow', r'\bfrom\s+tensorflow', r'\bkeras\b'],
    'Keras': [r'\bimport\s+keras', r'\bfrom\s+keras'],
    'Scikit-learn': [r'\bimport\s+sklearn', r'\bfrom\s+sklearn'],
    'OpenCV': [r'\bimport\s+cv2', r'\bfrom\s+cv2'],
    'MONAI': [r'\bimport\s+monai', r'\bfrom\s+monai'],
}


def get_git_executable() -> str | None:
    env_path = os.environ.get('GIT_PYTHON_GIT_EXECUTABLE')
    if env_path and os.path.exists(env_path):
        return env_path
    system_git = shutil.which('git')
    if system_git:
        return system_git
    return None


def clone_repository(github_url: str, target_dir: str) -> str:
    git_executable = get_git_executable()
    if not git_executable:
        raise RuntimeError('git executable not found in PATH or GIT_PYTHON_GIT_EXECUTABLE')

    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)

    if Repo is not None:
        try:
            Repo.GIT_PYTHON_GIT_EXECUTABLE = git_executable
            Repo.clone_from(github_url, target_dir, depth=1)
            return target_dir
        except Exception:
            pass

    subprocess.run([git_executable, 'clone', '--depth', '1', github_url, target_dir], check=True)
    return target_dir


def gather_repo_files(repo_path: str) -> List[str]:
    py_files = []
    for root, _, files in os.walk(repo_path):
        for name in files:
            if name.endswith(('.py', '.ipynb', '.md', '.yml', '.yaml')):
                py_files.append(os.path.join(root, name))
    return py_files


def detect_ai_frameworks(repo_path: str) -> List[str]:
    frameworks = set()
    files = gather_repo_files(repo_path)
    for file_path in files:
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as fh:
                content = fh.read()
        except OSError:
            continue
        for framework, patterns in AI_FRAMEWORK_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, content):
                    frameworks.add(framework)
                    break
    return sorted(frameworks)


def count_by_extension(repo_path: str) -> Dict[str, int]:
    counts = {}
    for root, _, files in os.walk(repo_path):
        for file in files:
            ext = os.path.splitext(file)[1].lower()
            counts[ext] = counts.get(ext, 0) + 1
    return counts


def run_pylint(repo_path: str) -> float | None:
    python_files = []
    for root, _, files in os.walk(repo_path):
        for name in files:
            if name.endswith('.py'):
                python_files.append(os.path.join(root, name))
    if not python_files:
        return None
    try:
        proc = subprocess.run(
            [sys.executable, '-m', 'pylint', '--score=y', '--output-format=text'] + python_files,
            capture_output=True,
            text=True,
            timeout=120,
        )
        match = re.search(r'Your code has been rated at\s+([-0-9\.]+)/10', proc.stdout)
        if match:
            return float(match.group(1))
    except (subprocess.SubprocessError, ValueError):
        return None
    return None


def analyze_repository(github_url: str) -> dict:
    temp_dir = tempfile.mkdtemp(prefix='helixmind_repo_')
    try:
        clone_repository(github_url, temp_dir)
        frameworks = detect_ai_frameworks(temp_dir)
        pylint_score = run_pylint(temp_dir)
        extension_counts = count_by_extension(temp_dir)
        return {
            'repo_url': github_url,
            'repo_name': os.path.basename(github_url).replace('.git', ''),
            'extensions': extension_counts,
            'ai_frameworks': frameworks,
            'pylint_score': pylint_score,
        }
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
