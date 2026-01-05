"""
MESG Benchmark Testleri - Zamansal Tutarlılık

Bu modül, sistemin performansını ölçmek için kapsamlı test senaryoları içerir.

Kategoriler:
1. Temporal Extraction - Zaman ifadesi tespiti
2. State Detection - Durum tespiti
3. Constraint Violation - Çelişki tespiti
4. Coreference - Zamir çözümleme

Metrikler:
- Precision: Doğru pozitif / (Doğru pozitif + Yanlış pozitif)
- Recall: Doğru pozitif / (Doğru pozitif + Yanlış negatif)
- F1 Score: 2 * (Precision * Recall) / (Precision + Recall)
"""

import pytest
import json
from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import sys

# Proje kökünü path'e ekle
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.graph import GraphBuilder
from src.constraints import ConstraintSolver
from src.graph.coreference_resolver import CoreferenceResolver
from src.morphology.contextual_mapper import ContextualTemporalMapper


# ═══════════════════════════════════════════════════════════════════════════
# TEST VERİ SETİ
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class TestCase:
    """Test case veri yapısı"""
    id: str
    text: str
    category: str
    expected: Dict[str, Any]
    description: str = ""


# Temporal Extraction Test Cases
TEMPORAL_TEST_CASES = [
    TestCase(
        id="T001",
        text="Ali dün geldi.",
        category="temporal",
        expected={"temporal_offset": -1, "expression": "dün"},
        description="Basit 'dün' ifadesi"
    ),
    TestCase(
        id="T002",
        text="Ayşe bugün okula gitti.",
        category="temporal",
        expected={"temporal_offset": 0, "expression": "bugün"},
        description="Basit 'bugün' ifadesi"
    ),
    TestCase(
        id="T003",
        text="Mehmet yarın gelecek.",
        category="temporal",
        expected={"temporal_offset": 1, "expression": "yarın"},
        description="Basit 'yarın' ifadesi"
    ),
    TestCase(
        id="T004",
        text="Ali 10 yıl önce İstanbul'a taşındı.",
        category="temporal",
        expected={"temporal_offset": -3650, "expression": "10 yıl önce"},
        description="Sayısal zaman ifadesi (yıl)"
    ),
    TestCase(
        id="T005",
        text="Geçen hafta toplantı yaptık.",
        category="temporal",
        expected={"temporal_offset": -7, "expression": "geçen hafta"},
        description="Görece zaman ifadesi"
    ),
    TestCase(
        id="T006",
        text="3 gün sonra tatile çıkacağız.",
        category="temporal",
        expected={"temporal_offset": 3, "expression": "3 gün sonra"},
        description="Gelecek zaman ifadesi"
    ),
    TestCase(
        id="T007",
        text="Az önce telefon çaldı.",
        category="temporal",
        expected={"temporal_offset": -0.01, "expression": "az önce"},
        description="Yakın geçmiş (fuzzy)"
    ),
    TestCase(
        id="T008",
        text="Çocukken İzmir'de yaşıyordum.",
        category="temporal",
        expected={"temporal_offset": -7300, "expression": "çocukken"},
        description="Uzak geçmiş (fuzzy)"
    ),
    TestCase(
        id="T009",
        text="Evvelsi gün sinemaya gittik.",
        category="temporal",
        expected={"temporal_offset": -2, "expression": "evvelsi gün"},
        description="Evvelsi gün ifadesi"
    ),
    TestCase(
        id="T010",
        text="Gelecek ay taşınacağız.",
        category="temporal",
        expected={"temporal_offset": 30, "expression": "gelecek ay"},
        description="Gelecek ay ifadesi"
    ),
]

# State Detection Test Cases
STATE_TEST_CASES = [
    TestCase(
        id="S001",
        text="Ali öldü.",
        category="state",
        expected={"state_name": "ölü", "is_critical": True, "is_permanent": True},
        description="Ölüm durumu - temel"
    ),
    TestCase(
        id="S002",
        text="Ayşe yoruldu.",
        category="state",
        expected={"state_name": "yorgun", "is_critical": False},
        description="Yorgunluk durumu"
    ),
    TestCase(
        id="S003",
        text="Mehmet can verdi.",
        category="state",
        expected={"state_name": "ölü", "is_critical": True},
        description="Ölüm - dolaylı ifade"
    ),
    TestCase(
        id="S004",
        text="Ali vefat etti.",
        category="state",
        expected={"state_name": "ölü", "is_critical": True},
        description="Ölüm - resmi ifade"
    ),
    TestCase(
        id="S005",
        text="Ayşe bayıldı.",
        category="state",
        expected={"state_name": "baygın", "is_critical": True},
        description="Baygınlık durumu"
    ),
    TestCase(
        id="S006",
        text="Mehmet mutlu oldu.",
        category="state",
        expected={"state_name": "mutlu", "is_critical": False},
        description="Duygusal durum"
    ),
    TestCase(
        id="S007",
        text="Ali yemek yedi ve tok oldu.",
        category="state",
        expected={"state_name": "tok", "is_critical": False},
        description="Fiziksel durum"
    ),
    TestCase(
        id="S008",
        text="Ayşe gözlerini hayata yumdu.",
        category="state",
        expected={"state_name": "ölü", "is_critical": True},
        description="Ölüm - edebi ifade"
    ),
    TestCase(
        id="S009",
        text="Mehmet uyudu.",
        category="state",
        expected={"state_name": "uyuyor", "is_critical": False},
        description="Uyku durumu"
    ),
    TestCase(
        id="S010",
        text="Ali hastalandı.",
        category="state",
        expected={"state_name": "hasta", "is_critical": False},
        description="Hastalık durumu"
    ),
]

# Constraint Violation Test Cases
VIOLATION_TEST_CASES = [
    TestCase(
        id="V001",
        text="Ali dün öldü. Ali bugün koştu.",
        category="violation",
        expected={
            "has_violation": True,
            "rule_id": "no_action_after_death",
            "severity": "critical"
        },
        description="Ölü varlık eylem yapamaz"
    ),
    TestCase(
        id="V002",
        text="Ali sabah uyandı. Öğlen yemek yedi. Akşam uyudu.",
        category="violation",
        expected={
            "has_violation": False,
            "rule_id": None
        },
        description="Tutarlı zaman sırası"
    ),
    TestCase(
        id="V003",
        text="Ayşe bayıldı. Ayşe koştu.",
        category="violation",
        expected={
            "has_violation": True,
            "rule_id": "physical_impossibility",
            "severity": "high"
        },
        description="Baygın iken eylem yapamaz"
    ),
    TestCase(
        id="V004",
        text="Mehmet vefat etti. Mehmet yemek yedi.",
        category="violation",
        expected={
            "has_violation": True,
            "rule_id": "no_action_after_death"
        },
        description="Vefat sonrası eylem"
    ),
    TestCase(
        id="V005",
        text="Ali önce koştu sonra yürüdü.",
        category="violation",
        expected={
            "has_violation": False
        },
        description="Normal sıralama"
    ),
    TestCase(
        id="V006",
        text="Ali can verdi. Ali araba sürdü.",
        category="violation",
        expected={
            "has_violation": True,
            "rule_id": "no_action_after_death"
        },
        description="Dolaylı ölüm ifadesi sonrası eylem"
    ),
    TestCase(
        id="V007",
        text="Ayşe 10 yıl önce öldü. Ayşe bugün parkta koştu.",
        category="violation",
        expected={
            "has_violation": True,
            "rule_id": "no_action_after_death"
        },
        description="Uzak geçmişteki ölüm"
    ),
    TestCase(
        id="V008",
        text="Ali uyudu. Ali televizyon izledi.",
        category="violation",
        expected={
            "has_violation": True,
            "rule_id": "physical_impossibility"
        },
        description="Uyurken eylem"
    ),
]

# Story Temporal Consistency Test Cases
STORY_TEST_CASES = [
    TestCase(
        id="ST001",
        text="Yar\u0131n film izledi. D\u00fcn kahvalt\u0131 yapt\u0131.",
        category="story_temporal",
        expected={
            "has_violation": True,
            "rule_id": "temporal_ordering"
        },
        description="Gelecekten sonra gecmis olamaz"
    ),
    TestCase(
        id="ST002",
        text="D\u00fcn kahvalt\u0131 yapt\u0131. Yar\u0131n film izleyecek.",
        category="story_temporal",
        expected={
            "has_violation": False
        },
        description="Gecmis-sonra-gelecek tutarli"
    ),
    TestCase(
        id="ST003",
        text="1 hafta sonra okula gidecek. 1 hafta \u00f6nce kitap okudu.",
        category="story_temporal",
        expected={
            "has_violation": True,
            "rule_id": "temporal_ordering"
        },
        description="Gelecekten sonra gecmis olamaz"
    ),
    TestCase(
        id="ST004",
        text="1 hafta \u00f6nce kitap okudu. 1 hafta sonra okula gidecek.",
        category="story_temporal",
        expected={
            "has_violation": False
        },
        description="Gecmis-sonra-gelecek tutarli"
    ),
]

# Coreference Test Cases
COREFERENCE_TEST_CASES = [
    TestCase(
        id="C001",
        text="Ali eve geldi. Yorgundu. Uyudu.",
        category="coreference",
        expected={
            "subjects": ["Ali", "Ali", "Ali"],
            "resolution_types": ["explicit", "null_subject", "null_subject"]
        },
        description="Ardışık null subject"
    ),
    TestCase(
        id="C002",
        text="Ayşe okula gitti. Ders çalıştı. Eve döndü.",
        category="coreference",
        expected={
            "subjects": ["Ayşe", "Ayşe", "Ayşe"]
        },
        description="3 cümle null subject"
    ),
    TestCase(
        id="C003",
        text="Ali parkta yürüdü. O yoruldu.",
        category="coreference",
        expected={
            "subjects": ["Ali", "Ali"],
            "resolution_types": ["explicit", "pronoun"]
        },
        description="Zamir çözümleme"
    ),
    TestCase(
        id="C004",
        text="Ben eve geldim. Televizyon izledim.",
        category="coreference",
        expected={
            "subjects": ["Ben", "Ben"]
        },
        description="1. şahıs devamlılık"
    ),
    TestCase(
        id="C005",
        text="Ali ve Ayşe buluştu. Konuştular.",
        category="coreference",
        expected={
            "subjects": ["Ali", "Onlar"]  # veya "Ali ve Ayşe"
        },
        description="Çoğul özne"
    ),
]


# ═══════════════════════════════════════════════════════════════════════════
# TEST FIXTURES
# ═══════════════════════════════════════════════════════════════════════════

@pytest.fixture
def graph_builder():
    """Graf oluşturucu fixture"""
    return GraphBuilder()


@pytest.fixture
def constraint_solver():
    """Kısıt çözücü fixture"""
    return ConstraintSolver()


@pytest.fixture
def coreference_resolver():
    """Coreference resolver fixture"""
    return CoreferenceResolver()


@pytest.fixture
def temporal_mapper():
    """Temporal mapper fixture"""
    return ContextualTemporalMapper()


# ═══════════════════════════════════════════════════════════════════════════
# TEMPORAL EXTRACTION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestTemporalExtraction:
    """Zaman ifadesi tespiti testleri"""
    
    @pytest.mark.parametrize("test_case", TEMPORAL_TEST_CASES, ids=lambda t: t.id)
    def test_temporal_extraction(self, temporal_mapper, test_case: TestCase):
        """Zaman ifadesi doğru tespit ediliyor mu?"""
        expressions = temporal_mapper.extract_time_expressions(test_case.text)
        
        if test_case.expected.get("expression"):
            assert len(expressions) > 0, f"[{test_case.id}] Zaman ifadesi bulunamadı: {test_case.text}"
            
            # En yakın offset'i bul
            found_offset = None
            for expr in expressions:
                if test_case.expected["expression"].lower() in expr.text.lower():
                    found_offset = expr.temporal_offset
                    break
            
            if found_offset is None and expressions:
                found_offset = expressions[0].temporal_offset
            
            expected_offset = test_case.expected["temporal_offset"]
            
            # Fuzzy değerler için tolerans
            if abs(expected_offset) > 100:
                tolerance = abs(expected_offset) * 0.1  # %10 tolerans
            else:
                tolerance = 0.5
            
            assert abs(found_offset - expected_offset) <= tolerance, \
                f"[{test_case.id}] Offset hatalı: beklenen={expected_offset}, bulunan={found_offset}"


# ═══════════════════════════════════════════════════════════════════════════
# STATE DETECTION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestStateDetection:
    """Durum tespiti testleri"""
    
    @pytest.mark.parametrize("test_case", STATE_TEST_CASES, ids=lambda t: t.id)
    def test_state_detection(self, graph_builder, test_case: TestCase):
        """Durum doğru tespit ediliyor mu?"""
        graph = graph_builder.build_from_text(test_case.text)
        
        # State node'larını al
        states = list(graph.states.values())
        
        assert len(states) > 0, f"[{test_case.id}] Durum tespit edilemedi: {test_case.text}"
        
        # Beklenen durum adı
        expected_state = test_case.expected["state_name"]
        found_state = states[0].state_name
        
        assert found_state == expected_state, \
            f"[{test_case.id}] Durum hatalı: beklenen='{expected_state}', bulunan='{found_state}'"
        
        # Kritik durum kontrolü
        if "is_critical" in test_case.expected:
            expected_critical = test_case.expected["is_critical"]
            found_critical = states[0].is_critical
            
            assert found_critical == expected_critical, \
                f"[{test_case.id}] Kritik bayrak hatalı: beklenen={expected_critical}, bulunan={found_critical}"


# ═══════════════════════════════════════════════════════════════════════════
# CONSTRAINT VIOLATION TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestConstraintViolation:
    """Çelişki tespiti testleri"""
    
    @pytest.mark.parametrize("test_case", VIOLATION_TEST_CASES, ids=lambda t: t.id)
    def test_violation_detection(self, graph_builder, constraint_solver, test_case: TestCase):
        """Çelişki doğru tespit ediliyor mu?"""
        # Graf oluştur
        graph = graph_builder.build_from_text(test_case.text)
        
        # Kısıtları kontrol et
        violations = constraint_solver.check_graph(graph)
        
        expected_violation = test_case.expected["has_violation"]
        has_violation = len(violations) > 0
        
        if expected_violation:
            assert has_violation, \
                f"[{test_case.id}] Çelişki tespit EDİLMEDİ: {test_case.text}"
            
            # Kural ID kontrolü
            if "rule_id" in test_case.expected and test_case.expected["rule_id"]:
                expected_rule = test_case.expected["rule_id"]
                found_rules = [v.rule_id for v in violations]
                
                assert expected_rule in found_rules, \
                    f"[{test_case.id}] Kural hatalı: beklenen='{expected_rule}', bulunan={found_rules}"
        else:
            assert not has_violation, \
                f"[{test_case.id}] Yanlış pozitif çelişki: {test_case.text}, violations={[v.rule_id for v in violations]}"


# ═══════════════════════════════════════════════════════════════════════════
# STORY TEMPORAL CONSISTENCY TESTS
class TestStoryTemporalConsistency:
    """Hikaye zaman tutarlilik testleri"""

    @pytest.mark.parametrize("test_case", STORY_TEST_CASES, ids=lambda t: t.id)
    def test_story_temporal_consistency(self, graph_builder, constraint_solver, test_case: TestCase):
        """Hikaye geneli zaman sirasi dogru mu?"""
        graph = graph_builder.build_from_text(test_case.text)
        violations = constraint_solver.check_graph(graph)

        expected_violation = test_case.expected["has_violation"]
        has_violation = len(violations) > 0

        if expected_violation:
            assert has_violation, \
                f"[{test_case.id}] Zaman ihlali tespit edilemedi: {test_case.text}"

            if "rule_id" in test_case.expected and test_case.expected["rule_id"]:
                expected_rule = test_case.expected["rule_id"]
                found_rules = [v.rule_id for v in violations]
                assert expected_rule in found_rules, \
                    f"[{test_case.id}] Kural hatali: beklenen='{expected_rule}', bulunan={found_rules}"
        else:
            assert not has_violation, \
                f"[{test_case.id}] Yanlis pozitif ihlal: {test_case.text}, violations={[v.rule_id for v in violations]}"


# COREFERENCE TESTS
# ═══════════════════════════════════════════════════════════════════════════

class TestCoreference:
    """Zamir çözümleme testleri"""
    
    @pytest.mark.parametrize("test_case", COREFERENCE_TEST_CASES, ids=lambda t: t.id)
    def test_coreference_resolution(self, coreference_resolver, test_case: TestCase):
        """Zamir çözümleme doğru mu?"""
        results = coreference_resolver.resolve_text(test_case.text)
        
        expected_subjects = test_case.expected["subjects"]
        found_subjects = [r.resolved_name for r in results]
        
        assert len(found_subjects) == len(expected_subjects), \
            f"[{test_case.id}] Cümle sayısı uyumsuz: beklenen={len(expected_subjects)}, bulunan={len(found_subjects)}"
        
        for i, (expected, found) in enumerate(zip(expected_subjects, found_subjects)):
            assert found == expected, \
                f"[{test_case.id}] Cümle {i}: beklenen='{expected}', bulunan='{found}'"


# ═══════════════════════════════════════════════════════════════════════════
# METRICS HESAPLAMA
# ═══════════════════════════════════════════════════════════════════════════

def calculate_metrics(predictions: List[bool], ground_truth: List[bool]) -> Dict[str, float]:
    """
    Precision, Recall, F1 hesapla
    
    Args:
        predictions: Model tahminleri
        ground_truth: Gerçek değerler
        
    Returns:
        {'precision': float, 'recall': float, 'f1': float, 'accuracy': float}
    """
    assert len(predictions) == len(ground_truth), "Liste uzunlukları eşit olmalı"
    
    tp = sum(1 for p, g in zip(predictions, ground_truth) if p and g)
    fp = sum(1 for p, g in zip(predictions, ground_truth) if p and not g)
    fn = sum(1 for p, g in zip(predictions, ground_truth) if not p and g)
    tn = sum(1 for p, g in zip(predictions, ground_truth) if not p and not g)
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    accuracy = (tp + tn) / len(predictions) if predictions else 0.0
    
    return {
        'precision': precision,
        'recall': recall,
        'f1': f1,
        'accuracy': accuracy,
        'tp': tp,
        'fp': fp,
        'fn': fn,
        'tn': tn
    }


# ═══════════════════════════════════════════════════════════════════════════
# BENCHMARK RUNNER
# ═══════════════════════════════════════════════════════════════════════════

class BenchmarkRunner:
    """Benchmark çalıştırıcı"""
    
    def __init__(self):
        self.graph_builder = GraphBuilder()
        self.constraint_solver = ConstraintSolver()
        self.coreference_resolver = CoreferenceResolver()
        self.temporal_mapper = ContextualTemporalMapper()
        
        self.results = {
            'temporal': [],
            'state': [],
            'violation': [],
            'coreference': []
        }
    
    def run_all(self) -> Dict[str, Any]:
        """Tüm benchmark'ları çalıştır"""
        print("\n" + "="*70)
        print("MESG BENCHMARK TEST SÜİTİ")
        print("="*70)
        
        # Temporal
        print("\n📅 TEMPORAL EXTRACTION TESTS")
        self._run_temporal_tests()
        
        # State
        print("\n🎭 STATE DETECTION TESTS")
        self._run_state_tests()
        
        # Violation
        print("\n⚠️ CONSTRAINT VIOLATION TESTS")
        self._run_violation_tests()
        
        # Coreference
        print("\n👥 COREFERENCE TESTS")
        self._run_coreference_tests()
        
        # Özet
        return self._generate_summary()
    
    def _run_temporal_tests(self):
        """Temporal testleri çalıştır"""
        for tc in TEMPORAL_TEST_CASES:
            try:
                expressions = self.temporal_mapper.extract_time_expressions(tc.text)
                found = len(expressions) > 0
                expected = tc.expected.get("expression") is not None
                
                success = found == expected
                self.results['temporal'].append({
                    'id': tc.id,
                    'success': success,
                    'expected': expected,
                    'found': found
                })
                
                status = "✅" if success else "❌"
                print(f"  {status} [{tc.id}] {tc.description}")
                
            except Exception as e:
                self.results['temporal'].append({'id': tc.id, 'success': False, 'error': str(e)})
                print(f"  ❌ [{tc.id}] HATA: {e}")
    
    def _run_state_tests(self):
        """State testleri çalıştır"""
        for tc in STATE_TEST_CASES:
            try:
                graph = self.graph_builder.build_from_text(tc.text)
                states = list(graph.states.values())
                
                if states:
                    found_state = states[0].state_name
                    expected_state = tc.expected["state_name"]
                    success = found_state == expected_state
                else:
                    success = False
                    found_state = None
                
                self.results['state'].append({
                    'id': tc.id,
                    'success': success,
                    'expected': tc.expected["state_name"],
                    'found': found_state
                })
                
                status = "✅" if success else "❌"
                print(f"  {status} [{tc.id}] {tc.description}")
                
            except Exception as e:
                self.results['state'].append({'id': tc.id, 'success': False, 'error': str(e)})
                print(f"  ❌ [{tc.id}] HATA: {e}")
    
    def _run_violation_tests(self):
        """Violation testleri çalıştır"""
        for tc in VIOLATION_TEST_CASES:
            try:
                graph = self.graph_builder.build_from_text(tc.text)
                violations = self.constraint_solver.check_graph(graph)
                
                has_violation = len(violations) > 0
                expected_violation = tc.expected["has_violation"]
                success = has_violation == expected_violation
                
                self.results['violation'].append({
                    'id': tc.id,
                    'success': success,
                    'expected': expected_violation,
                    'found': has_violation,
                    'violations': [v.rule_id for v in violations]
                })
                
                status = "✅" if success else "❌"
                print(f"  {status} [{tc.id}] {tc.description}")
                
            except Exception as e:
                self.results['violation'].append({'id': tc.id, 'success': False, 'error': str(e)})
                print(f"  ❌ [{tc.id}] HATA: {e}")
    
    def _run_coreference_tests(self):
        """Coreference testleri çalıştır"""
        for tc in COREFERENCE_TEST_CASES:
            try:
                self.coreference_resolver.reset()
                results = self.coreference_resolver.resolve_text(tc.text)
                
                found_subjects = [r.resolved_name for r in results]
                expected_subjects = tc.expected["subjects"]
                
                success = found_subjects == expected_subjects
                
                self.results['coreference'].append({
                    'id': tc.id,
                    'success': success,
                    'expected': expected_subjects,
                    'found': found_subjects
                })
                
                status = "✅" if success else "❌"
                print(f"  {status} [{tc.id}] {tc.description}")
                
            except Exception as e:
                self.results['coreference'].append({'id': tc.id, 'success': False, 'error': str(e)})
                print(f"  ❌ [{tc.id}] HATA: {e}")
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Özet rapor oluştur"""
        summary = {}
        
        print("\n" + "="*70)
        print("ÖZET RAPOR")
        print("="*70)
        
        total_tests = 0
        total_passed = 0
        
        for category, results in self.results.items():
            passed = sum(1 for r in results if r.get('success', False))
            total = len(results)
            percentage = (passed / total * 100) if total > 0 else 0
            
            total_tests += total
            total_passed += passed
            
            summary[category] = {
                'passed': passed,
                'total': total,
                'percentage': percentage
            }
            
            print(f"\n{category.upper()}: {passed}/{total} ({percentage:.1f}%)")
        
        overall = (total_passed / total_tests * 100) if total_tests > 0 else 0
        summary['overall'] = {
            'passed': total_passed,
            'total': total_tests,
            'percentage': overall
        }
        
        print(f"\n{'='*70}")
        print(f"GENEL BAŞARI: {total_passed}/{total_tests} ({overall:.1f}%)")
        print(f"{'='*70}\n")
        
        return summary


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Benchmark çalıştır
    runner = BenchmarkRunner()
    results = runner.run_all()
    
    # Sonuçları JSON olarak kaydet
    output_file = Path(__file__).parent / "benchmark_results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"Sonuçlar kaydedildi: {output_file}")






