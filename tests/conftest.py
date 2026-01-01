"""
pytest global fixtures and configuration
Test başlatma ve teardown işlemleri için global fixtures
"""

import pytest
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Test data directory
TEST_DATA_DIR = Path(__file__).parent / "data"
BASELINE_RESULTS_FILE = Path(__file__).parent / "benchmark" / "baseline_results.json"


@pytest.fixture(scope="session")
def test_data_dir():
    """Test data dizini"""
    TEST_DATA_DIR.mkdir(parents=True, exist_ok=True)
    return TEST_DATA_DIR


@pytest.fixture(scope="session")
def baseline_results():
    """Baseline test sonuçları (varsa)"""
    if BASELINE_RESULTS_FILE.exists():
        with open(BASELINE_RESULTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


@pytest.fixture(scope="session")
def test_session_results():
    """Test session boyunca sonuçları topla"""
    results = {
        'start_time': datetime.now().isoformat(),
        'tests': [],
        'summary': {}
    }
    yield results
    results['end_time'] = datetime.now().isoformat()


@pytest.fixture
def sample_texts():
    """Test için örnek metinler"""
    return {
        'simple': "Ali eve geldi.",
        'null_subject': "Ali eve geldi. Yorgundu. Uyudu.",
        'temporal': "Ali dün İstanbul'a gitti. Bugün Ankara'da.",
        'contradiction': "Ali öldü. Ali koştu.",
        'complex': "Ayşe sabah uyandı. Kahvaltı yaptı. Okula gitti. Ders çalıştı."
    }


def pytest_configure(config):
    """pytest başlatma konfigürasyonu"""
    # Test çıktı dizinlerini oluştur
    output_dirs = [
        Path(__file__).parent / "benchmark" / "results",
        Path(__file__).parent / "data",
    ]
    
    for dir_path in output_dirs:
        dir_path.mkdir(parents=True, exist_ok=True)


def pytest_collection_modifyitems(config, items):
    """Test toplama sonrası modifikasyon"""
    # Slow testleri işaretle
    for item in items:
        # Integration testleri yavaş olabilir
        if "integration" in item.keywords:
            item.add_marker(pytest.mark.slow)


def pytest_sessionfinish(session, exitstatus):
    """Test session bittiğinde"""
    # Test sonuçlarını kaydet (opsiyonel)
    print(f"\n{'='*70}")
    print(f"Test session tamamlandı. Exit status: {exitstatus}")
    print(f"{'='*70}")


def save_test_results(results: Dict[str, Any], filename: str = "latest_results.json"):
    """Test sonuçlarını JSON olarak kaydet"""
    results_dir = Path(__file__).parent / "benchmark" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = results_dir / filename
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    return output_file
