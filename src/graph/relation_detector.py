"""Gelişmiş ilişki tespiti - Implicit ilişkiler, commonsense, semantic"""

from typing import List, Optional, Tuple, Dict
from loguru import logger
import re


class CommonsenseKnowledgeBase:
    """
    Commonsense bilgi tabanı - Eylem → Sonuç ilişkileri
    
    Örnek: koş → yorgun, ye → tok, çalış → para kazan
    """
    
    # Fiziksel etkiler
    PHYSICAL_EFFECTS = {
        'koş': ['yorgun', 'terli', 'nefes_nefese'],
        'yürü': ['yorgun'],
        'çalış': ['yorgun', 'bitkin'],
        'uyu': ['dinlenmiş', 'zinde'],
        'dinlen': ['dinlenmiş', 'zinde'],
        'ye': ['tok', 'doygun'],
        'iç': ['tok'],
        'aç_kal': ['aç', 'zayıf'],
        'hastalanç': ['hasta', 'zayıf'],
        'iyileş': ['sağlıklı', 'zinde'],
        'öl': ['ölü'],  # Kritik!
        'yara_al': ['yaralı', 'acı_çek'],
    }
    
    # Duygusal etkiler
    EMOTIONAL_EFFECTS = {
        'kazan': ['mutlu', 'memnun'],
        'kaybet': ['üzgün', 'mutsuz'],
        'başar': ['mutlu', 'gururlu'],
        'başarısız_ol': ['üzgün', 'hayal_kırıklığı'],
        'üzül': ['üzgün'],
        'sevin': ['mutlu'],
        'kork': ['korkmuş'],
        'öfkelen': ['öfkeli'],
    }
    
    # İmkansız eylemler (duruma göre)
    IMPOSSIBLE_ACTIONS = {
        'ölü': ['koş', 'yürü', 'ye', 'iç', 'konuş', 'çalış', 'oyna'],  # Ölü → hiçbir eylem
        'hasta': [],  # Hasta bazı şeyler yapabilir
        'yorgun': ['koş', 'yürü'],  # Yorgun → ağır eylemler zor (soft constraint)
    }
    
    # Önkoşullar (X yapmak için Y gerekli)
    PREREQUISITES = {
        'uyu': ['yorgun', 'gece'],
        'ye': ['aç', 'yemek_var'],
        'oku': ['kitap_var', 'okuma_bil'],
    }
    
    def __init__(self):
        # Tüm etkiler tek sözlükte
        self.effects = {**self.PHYSICAL_EFFECTS, **self.EMOTIONAL_EFFECTS}
        logger.info(f"Commonsense KB yüklendi: {len(self.effects)} eylem")
    
    def get_effects(self, action: str) -> List[str]:
        """Eylemin olası sonuçlarını getir"""
        return self.effects.get(action, [])
    
    def is_action_possible(self, action: str, entity_states: List[str]) -> Tuple[bool, Optional[str]]:
        """
        Eylem bu durumda mümkün mü?
        
        Returns:
            (is_possible, reason)
        """
        for state in entity_states:
            impossible = self.IMPOSSIBLE_ACTIONS.get(state, [])
            if action in impossible:
                return False, f"{state} durumunda {action} yapılamaz"
        
        return True, None
    
    def infer_implicit_causality(
        self,
        event1_action: str,
        event2_state: str
    ) -> Optional[float]:
        """
        İki olay arasında implicit nedensellik var mı?
        
        Returns:
            Confidence score (0.0-1.0) veya None
        """
        effects = self.get_effects(event1_action)
        
        if event2_state in effects:
            # Direkt etki
            return 0.9
        
        # Semantic benzerlik (basit)
        if self._are_similar(event2_state, effects):
            return 0.6
        
        return None
    
    def _are_similar(self, state: str, state_list: List[str]) -> bool:
        """İki durum semantik olarak benzer mi? (basit heuristic)"""
        # Basit benzerlik: kök kelime aynı
        state_root = state.split('_')[0]
        for s in state_list:
            s_root = s.split('_')[0]
            if state_root == s_root:
                return True
        return False


class ImplicitRelationDetector:
    """
    Bağlaç olmadan da ilişkileri tespit eder
    
    Stratejiler:
    1. Commonsense KB (koş → yorgun)
    2. Discourse markers ("ama", "ancak" → kontrast)
    3. Zamansal sıralama (cümle sırası)
    4. Semantic patterns
    """
    
    def __init__(self):
        self.kb = CommonsenseKnowledgeBase()
        
        # Discourse markers (zayıf ilişkiler)
        self.CONTRAST_MARKERS = {'ama', 'fakat', 'ancak', 'oysa', 'halbuki'}
        self.ADDITION_MARKERS = {'ve', 'da', 'de', 'hem', 'ayrıca'}
        
        logger.info("ImplicitRelationDetector başlatıldı")
    
    def detect_causality(
        self,
        event1: Dict,  # {'action': 'koş', 'timestamp': -1}
        event2: Dict,  # {'action': 'yorul', 'timestamp': -1, 'is_state': True}
        sentence_context: str = ""
    ) -> Optional[Dict]:
        """
        İki olay arasında nedensellik var mı?
        
        Returns:
            {
                'type': 'causes',
                'confidence': 0.9,
                'source': 'commonsense',
                'explanation': 'koşmak yorgunluğa sebep olur'
            }
        """
        # Strateji 1: Commonsense KB
        if event2.get('is_state'):
            confidence = self.kb.infer_implicit_causality(
                event1['action'],
                event2.get('state_name', event2['action'])
            )
            
            if confidence and confidence > 0.5:
                return {
                    'type': 'causes',
                    'confidence': confidence,
                    'source': 'commonsense',
                    'explanation': f"{event1['action']} → {event2.get('state_name', event2['action'])}"
                }
        
        # Strateji 2: Explicit markers (bağlaç)
        if sentence_context:
            if 'çünkü' in sentence_context or 'için' in sentence_context:
                return {
                    'type': 'causes',
                    'confidence': 0.95,
                    'source': 'explicit_marker',
                    'explanation': 'Explicit nedensellik bağlacı'
                }
            
            if 'bu yüzden' in sentence_context or 'dolayısıyla' in sentence_context:
                return {
                    'type': 'caused_by',
                    'confidence': 0.95,
                    'source': 'explicit_marker',
                    'explanation': 'Explicit sonuç bağlacı'
                }
        
        return None
    
    def detect_temporal_order(
        self,
        event1: Dict,
        event2: Dict,
        sentence_context: str = ""
    ) -> Optional[Dict]:
        """
        Zamansal sıralama tespit et
        
        Returns:
            {'type': 'precedes', 'confidence': ..., 'source': ...}
        """
        # Strateji 1: Explicit markers
        if sentence_context:
            if 'sonra' in sentence_context or 'ardından' in sentence_context:
                return {
                    'type': 'precedes',
                    'confidence': 0.95,
                    'source': 'explicit_marker',
                    'explanation': 'Zamansal sıra bağlacı'
                }
            
            if 'önce' in sentence_context:
                return {
                    'type': 'follows',  # Ters sıra!
                    'confidence': 0.95,
                    'source': 'explicit_marker',
                    'explanation': 'Ters zamansal sıra'
                }
        
        # Strateji 2: Timestamp karşılaştırma
        t1 = event1.get('timestamp')
        t2 = event2.get('timestamp')
        
        if t1 is not None and t2 is not None:
            if t1 < t2:
                return {
                    'type': 'precedes',
                    'confidence': 0.7,
                    'source': 'timestamp',
                    'explanation': f't1={t1} < t2={t2}'
                }
            elif t1 == t2:
                # Aynı zamanda - cümle sırasına bak
                return {
                    'type': 'precedes',
                    'confidence': 0.5,
                    'source': 'sentence_order',
                    'explanation': 'Aynı zaman, cümle sırası'
                }
        
        return None
    
    def detect_contrast(
        self,
        event1: Dict,
        event2: Dict,
        sentence_context: str = ""
    ) -> Optional[Dict]:
        """
        Kontrast ilişki (ama, fakat)
        
        Returns:
            {'type': 'contrast', 'confidence': ..., 'source': ...}
        """
        if sentence_context:
            for marker in self.CONTRAST_MARKERS:
                if marker in sentence_context:
                    return {
                        'type': 'contrast',
                        'confidence': 0.9,
                        'source': 'discourse_marker',
                        'explanation': f'Kontrast marker: {marker}'
                    }
        
        return None
    
    def infer_all_relations(
        self,
        event1: Dict,
        event2: Dict,
        context: str = ""
    ) -> List[Dict]:
        """
        Tüm olası ilişkileri tespit et
        
        Returns:
            İlişki listesi (confidence'a göre sıralı)
        """
        relations = []
        
        # 1. Nedensellik
        causal = self.detect_causality(event1, event2, context)
        if causal:
            relations.append(causal)
        
        # 2. Zamansal sıra
        temporal = self.detect_temporal_order(event1, event2, context)
        if temporal:
            relations.append(temporal)
        
        # 3. Kontrast
        contrast = self.detect_contrast(event1, event2, context)
        if contrast:
            relations.append(contrast)
        
        # Confidence'a göre sırala
        relations.sort(key=lambda r: r['confidence'], reverse=True)
        
        return relations


# Test fonksiyonu
def test_implicit_detection():
    """İmplicit ilişki tespitini test et"""
    detector = ImplicitRelationDetector()
    
    # Test 1: Commonsense nedensellik
    event1 = {'action': 'koş', 'timestamp': -1}
    event2 = {'action': 'yorul', 'timestamp': -1, 'is_state': True, 'state_name': 'yorgun'}
    
    result = detector.detect_causality(event1, event2)
    print("Test 1 (Commonsense):", result)
    
    # Test 2: Explicit bağlaç
    context = "Ali koştu çünkü geç kaldı"
    result = detector.detect_causality(
        {'action': 'geç_kal', 'timestamp': -1},
        {'action': 'koş', 'timestamp': -1},
        context
    )
    print("Test 2 (Explicit):", result)
    
    # Test 3: Zamansal sıra
    result = detector.detect_temporal_order(
        {'action': 'koş', 'timestamp': -2},
        {'action': 'uyu', 'timestamp': -1},
        "Ali koştu. Sonra uyudu."
    )
    print("Test 3 (Temporal):", result)


if __name__ == "__main__":
    test_implicit_detection()



