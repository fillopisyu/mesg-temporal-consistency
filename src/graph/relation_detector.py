"""Gelişmiş ilişki tespiti - Implicit ilişkiler, commonsense, semantic"""

from typing import List, Optional, Tuple, Dict
from loguru import logger
import re


class CommonsenseKnowledgeBase:
    """
    Genişletilmiş Commonsense KB - Eylem → Sonuç + Süre ilişkileri
    
    Belge Bölüm 4.4 - KB Genişletme (69 → 200+ eylem)
    
    Format: {
        'eylem': {
            'effects': ['durum1', 'durum2'],
            'duration': 2.0,  # saat
            'category': 'movement'
        }
    }
    """
    
    # === KATEGORİ 1: HAREKET (MOVEMENT) ===
    MOVEMENT_ACTIONS = {
        'koş': {'effects': ['yorgun', 'terli', 'nefes_nefese'], 'duration': 0.5, 'intensity': 'high'},
        'yürü': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'low'},
        'yüz': {'effects': ['ıslak', 'yorgun', 'terli'], 'duration': 0.5, 'intensity': 'high'},
        'tırman': {'effects': ['yorgun', 'terli', 'nefes_nefese'], 'duration': 1.0, 'intensity': 'high'},
        'zıpla': {'effects': ['yorgun'], 'duration': 0.2, 'intensity': 'medium'},
        'sıçra': {'effects': ['yorgun'], 'duration': 0.1, 'intensity': 'medium'},
        'dans_et': {'effects': ['yorgun', 'mutlu', 'terli'], 'duration': 2.0, 'intensity': 'medium'},
        'kayak_yap': {'effects': ['yorgun', 'terli', 'mutlu'], 'duration': 3.0, 'intensity': 'high'},
        'bisiklet_sür': {'effects': ['yorgun', 'terli'], 'duration': 2.0, 'intensity': 'medium'},
        'koşu_yap': {'effects': ['yorgun', 'terli', 'nefes_nefese'], 'duration': 1.0, 'intensity': 'high'},
        'spor_yap': {'effects': ['yorgun', 'terli', 'zinde'], 'duration': 2.0, 'intensity': 'high'},
        'jimnastik_yap': {'effects': ['yorgun', 'esnek'], 'duration': 1.5, 'intensity': 'medium'},
        'yoga_yap': {'effects': ['dinlenmiş', 'rahat'], 'duration': 1.0, 'intensity': 'low'},
    }
    
    # === KATEGORİ 2: DİNLENME (REST) ===
    REST_ACTIONS = {
        'uyu': {'effects': ['dinlenmiş', 'zinde'], 'duration': 8.0, 'intensity': 'recovery'},
        'dinlen': {'effects': ['dinlenmiş', 'zinde'], 'duration': 2.0, 'intensity': 'recovery'},
        'otur': {'effects': ['rahat'], 'duration': 0.5, 'intensity': 'low'},
        'uzan': {'effects': ['rahat', 'dinlenmiş'], 'duration': 1.0, 'intensity': 'low'},
        'meditasyon_yap': {'effects': ['rahat', 'huzurlu'], 'duration': 0.5, 'intensity': 'recovery'},
        'kestir': {'effects': ['dinlenmiş'], 'duration': 1.0, 'intensity': 'recovery'},
        'gevşe': {'effects': ['rahat'], 'duration': 0.5, 'intensity': 'recovery'},
    }
    
    # === KATEGORİ 3: BESLENME (CONSUMPTION) ===
    CONSUMPTION_ACTIONS = {
        'ye': {'effects': ['tok', 'doygun'], 'duration': 0.5, 'intensity': 'medium'},
        'iç': {'effects': ['susuz_değil'], 'duration': 0.1, 'intensity': 'low'},
        'kahvaltı_yap': {'effects': ['tok', 'zinde'], 'duration': 0.5, 'intensity': 'medium'},
        'öğle_ye': {'effects': ['tok', 'doygun'], 'duration': 0.5, 'intensity': 'medium'},
        'akşam_ye': {'effects': ['tok', 'doygun'], 'duration': 1.0, 'intensity': 'medium'},
        'atıştır': {'effects': ['tok'], 'duration': 0.2, 'intensity': 'low'},
        'su_iç': {'effects': ['susuz_değil'], 'duration': 0.05, 'intensity': 'low'},
        'çay_iç': {'effects': ['susuz_değil', 'uyanık'], 'duration': 0.3, 'intensity': 'low'},
        'kahve_iç': {'effects': ['uyanık', 'zinde'], 'duration': 0.3, 'intensity': 'medium'},
        'içki_iç': {'effects': ['sarhoş'], 'duration': 2.0, 'intensity': 'high'},
        'aç_kal': {'effects': ['aç', 'zayıf', 'yorgun'], 'duration': 4.0, 'intensity': 'negative'},
        'tok_ol': {'effects': ['tok', 'doygun'], 'duration': 3.0, 'intensity': 'positive'},
    }
    
    # === KATEGORİ 4: İŞ/EĞİTİM (WORK & EDUCATION) ===
    WORK_ACTIONS = {
        'çalış': {'effects': ['yorgun', 'bitkin'], 'duration': 8.0, 'intensity': 'high'},
        'oku': {'effects': ['bilgili', 'yorgun'], 'duration': 2.0, 'intensity': 'medium'},
        'yaz': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'medium'},
        'kod_yaz': {'effects': ['yorgun', 'yoğunlaşmış'], 'duration': 4.0, 'intensity': 'high'},
        'ders_çalış': {'effects': ['yorgun', 'bilgili'], 'duration': 3.0, 'intensity': 'high'},
        'sınav_ol': {'effects': ['yorgun', 'stresli'], 'duration': 2.0, 'intensity': 'high'},
        'toplantı_yap': {'effects': ['yorgun'], 'duration': 2.0, 'intensity': 'medium'},
        'sunum_yap': {'effects': ['yorgun', 'stresli'], 'duration': 1.0, 'intensity': 'high'},
        'araştır': {'effects': ['yorgun', 'bilgili'], 'duration': 3.0, 'intensity': 'medium'},
        'öğren': {'effects': ['bilgili'], 'duration': 2.0, 'intensity': 'medium'},
        'öğret': {'effects': ['yorgun', 'memnun'], 'duration': 2.0, 'intensity': 'medium'},
        'hesapla': {'effects': ['yorgun', 'yoğunlaşmış'], 'duration': 1.0, 'intensity': 'medium'},
        'düşün': {'effects': ['yorgun', 'yoğunlaşmış'], 'duration': 1.0, 'intensity': 'low'},
    }
    
    # === KATEGORİ 5: SOSYAL/EĞLENCE (SOCIAL & ENTERTAINMENT) ===
    SOCIAL_ACTIONS = {
        'konuş': {'effects': ['rahat'], 'duration': 1.0, 'intensity': 'low'},
        'sohbet_et': {'effects': ['mutlu', 'rahat'], 'duration': 2.0, 'intensity': 'low'},
        'gül': {'effects': ['mutlu'], 'duration': 0.1, 'intensity': 'positive'},
        'ağla': {'effects': ['üzgün', 'yorgun'], 'duration': 0.5, 'intensity': 'negative'},
        'bağır': {'effects': ['öfkeli', 'yorgun'], 'duration': 0.1, 'intensity': 'high'},
        'tartış': {'effects': ['öfkeli', 'stresli'], 'duration': 1.0, 'intensity': 'high'},
        'kavga_et': {'effects': ['öfkeli', 'yorgun', 'yaralı'], 'duration': 0.5, 'intensity': 'high'},
        'oyna': {'effects': ['mutlu', 'yorgun'], 'duration': 2.0, 'intensity': 'medium'},
        'izle': {'effects': ['rahat'], 'duration': 2.0, 'intensity': 'low'},
        'dinle': {'effects': ['rahat'], 'duration': 1.0, 'intensity': 'low'},
        'oku_kitap': {'effects': ['rahat', 'bilgili'], 'duration': 2.0, 'intensity': 'low'},
        'film_izle': {'effects': ['rahat', 'mutlu'], 'duration': 2.0, 'intensity': 'low'},
        'müzik_dinle': {'effects': ['rahat', 'mutlu'], 'duration': 1.0, 'intensity': 'low'},
        'oyun_oyna': {'effects': ['mutlu', 'yorgun'], 'duration': 3.0, 'intensity': 'medium'},
        'gez': {'effects': ['yorgun', 'mutlu'], 'duration': 3.0, 'intensity': 'medium'},
        'tatil_yap': {'effects': ['dinlenmiş', 'mutlu'], 'duration': 72.0, 'intensity': 'recovery'},
    }
    
    # === KATEGORİ 6: DUYGUSAL (EMOTIONAL) ===
    EMOTIONAL_ACTIONS = {
        'sevin': {'effects': ['mutlu'], 'duration': 2.0, 'intensity': 'positive'},
        'üzül': {'effects': ['üzgün'], 'duration': 4.0, 'intensity': 'negative'},
        'kork': {'effects': ['korkmuş'], 'duration': 1.0, 'intensity': 'negative'},
        'öfkelen': {'effects': ['öfkeli'], 'duration': 2.0, 'intensity': 'negative'},
        'sakinleş': {'effects': ['rahat'], 'duration': 0.5, 'intensity': 'positive'},
        'heyecanlan': {'effects': ['heyecanlı'], 'duration': 1.0, 'intensity': 'positive'},
        'şaşır': {'effects': ['şaşkın'], 'duration': 0.2, 'intensity': 'neutral'},
        'utanç_duy': {'effects': ['utanmış'], 'duration': 2.0, 'intensity': 'negative'},
        'gurur_duy': {'effects': ['gururlu'], 'duration': 6.0, 'intensity': 'positive'},
        'kazan': {'effects': ['mutlu', 'memnun', 'gururlu'], 'duration': 6.0, 'intensity': 'positive'},
        'kaybet': {'effects': ['üzgün', 'hayal_kırıklığı'], 'duration': 8.0, 'intensity': 'negative'},
        'başar': {'effects': ['mutlu', 'gururlu', 'memnun'], 'duration': 12.0, 'intensity': 'positive'},
        'başarısız_ol': {'effects': ['üzgün', 'hayal_kırıklığı'], 'duration': 8.0, 'intensity': 'negative'},
    }
    
    # === KATEGORİ 7: SAĞLIK (HEALTH & BIOLOGICAL) ===
    HEALTH_ACTIONS = {
        'öl': {'effects': ['ölü'], 'duration': float('inf'), 'intensity': 'critical'},
        'doğ': {'effects': ['canlı', 'bebek'], 'duration': float('inf'), 'intensity': 'critical'},
        'büyü': {'effects': ['yaşlı'], 'duration': float('inf'), 'intensity': 'critical'},
        'hastalanç': {'effects': ['hasta', 'zayıf', 'yorgun'], 'duration': 72.0, 'intensity': 'critical'},
        'iyileş': {'effects': ['sağlıklı', 'zinde'], 'duration': float('inf'), 'intensity': 'recovery'},
        'yara_al': {'effects': ['yaralı', 'acı_çek'], 'duration': 168.0, 'intensity': 'critical'},
        'düş': {'effects': ['yaralı'], 'duration': 24.0, 'intensity': 'medium'},
        'çarp': {'effects': ['yaralı', 'acı_çek'], 'duration': 48.0, 'intensity': 'high'},
        'bayıl': {'effects': ['baygın'], 'duration': 0.5, 'intensity': 'critical'},
        'kendine_gel': {'effects': ['uyanık'], 'duration': 1.0, 'intensity': 'recovery'},
        'nefes_al': {'effects': ['rahat'], 'duration': 0.05, 'intensity': 'low'},
        'öksür': {'effects': ['hasta'], 'duration': 0.1, 'intensity': 'low'},
        'hapşır': {'effects': ['hasta'], 'duration': 0.05, 'intensity': 'low'},
        'tedavi_ol': {'effects': ['iyileşmiş'], 'duration': 168.0, 'intensity': 'recovery'},
        'ameliyat_ol': {'effects': ['yorgun', 'yaralı'], 'duration': 336.0, 'intensity': 'critical'},
    }
    
    # === KATEGORİ 8: EV İŞLERİ (HOUSEHOLD) ===
    HOUSEHOLD_ACTIONS = {
        'temizle': {'effects': ['yorgun'], 'duration': 2.0, 'intensity': 'medium'},
        'yıka': {'effects': ['yorgun', 'ıslak'], 'duration': 1.0, 'intensity': 'medium'},
        'pişir': {'effects': ['yorgun'], 'duration': 1.5, 'intensity': 'medium'},
        'bulaşık_yıka': {'effects': ['yorgun', 'ıslak'], 'duration': 0.5, 'intensity': 'low'},
        'çamaşır_yıka': {'effects': ['yorgun'], 'duration': 0.3, 'intensity': 'low'},
        'ütü_yap': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'medium'},
        'alışveriş_yap': {'effects': ['yorgun'], 'duration': 2.0, 'intensity': 'medium'},
        'düzenle': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'low'},
        'tamir_et': {'effects': ['yorgun'], 'duration': 2.0, 'intensity': 'medium'},
    }
    
    # === KATEGORİ 9: ULAŞIM (TRANSPORTATION) ===
    TRANSPORT_ACTIONS = {
        'git': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'medium'},
        'gel': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'medium'},
        'sür': {'effects': ['yorgun', 'yoğunlaşmış'], 'duration': 2.0, 'intensity': 'medium'},
        'uç': {'effects': ['yorgun'], 'duration': 4.0, 'intensity': 'medium'},
        'bin': {'effects': [], 'duration': 0.1, 'intensity': 'low'},
        'in': {'effects': [], 'duration': 0.05, 'intensity': 'low'},
        'çık': {'effects': [], 'duration': 0.05, 'intensity': 'low'},
        'ulaş': {'effects': ['yorgun'], 'duration': 2.0, 'intensity': 'medium'},
        'var': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'low'},
        'dön': {'effects': ['yorgun'], 'duration': 1.0, 'intensity': 'medium'},
    }
    
    # İmkansız eylemler (duruma göre)
    IMPOSSIBLE_ACTIONS = {
        '\u00f6l\u00fc': ['ko\u015f', 'y\u00fcr\u00fc', 'ye', 'i\u00e7', 'konu\u015f', '\u00e7al\u0131\u015f', 'oyna'],
        'hasta': [],
        'bayg\u0131n': ['ko\u015f', 'y\u00fcr\u00fc', 'konu\u015f', 'ye', 'i\u00e7', 'izle', '\u00e7al\u0131\u015f'],
        'uyuyor': ['ko\u015f', 'y\u00fcr\u00fc', 'konu\u015f', 'ye', 'i\u00e7', 'izle', '\u00e7al\u0131\u015f'],
    }
    
    
    # Önkoşullar (X yapmak için Y gerekli) - GENİŞLETİLDİ
    PREREQUISITES = {
        'uyu': ['yorgun', 'uykulu'],
        'ye': ['aç'],
        'iç': ['susuz'],
        'oku': ['görebilir', 'okuma_bil'],
        'yaz': ['yaz_bil'],
        'koş': ['sağlıklı', 'zinde'],
        'sür': ['sürücü_belgesi', 'araba_var'],
        'pişir': ['malzeme_var'],
    }
    
    
    def __init__(self):
        """Tüm kategorileri birleştir ve KB'yi yükle"""
        
        # Tüm kategorileri birleştir
        self.knowledge_base = {
            **self.MOVEMENT_ACTIONS,
            **self.REST_ACTIONS,
            **self.CONSUMPTION_ACTIONS,
            **self.WORK_ACTIONS,
            **self.SOCIAL_ACTIONS,
            **self.EMOTIONAL_ACTIONS,
            **self.HEALTH_ACTIONS,
            **self.HOUSEHOLD_ACTIONS,
            **self.TRANSPORT_ACTIONS,
        }
        
        # Geriye uyumluluk için eski format (sadece effects)
        self.effects = {
            action: info['effects'] 
            for action, info in self.knowledge_base.items()
        }
        
        # İstatistikler
        total_actions = len(self.knowledge_base)
        total_effects = sum(len(info['effects']) for info in self.knowledge_base.values())
        
        logger.info(
            f"Commonsense KB yüklendi: {total_actions} eylem, "
            f"{total_effects} etki, 9 kategori (Belge Bölüm 4.4)"
        )
    
    
    def get_effects(self, action: str) -> List[str]:
        """Eylemin olası sonuçlarını getir (geriye uyumluluk)"""
        return self.effects.get(action, [])
    
    def get_action_info(self, action: str) -> Optional[Dict]:
        """Eylem hakkında detaylı bilgi - YENİ (Belge Bölüm 4.4)
        
        Returns:
            {
                'effects': ['yorgun', 'terli'],
                'duration': 0.5,  # saat
                'intensity': 'high',
                'category': 'movement'
            }
        """
        info = self.knowledge_base.get(action)
        if info:
            # Kategoriyi bul
            category = self._find_category(action)
            return {
                **info,
                'category': category
            }
        return None
    
    def _find_category(self, action: str) -> str:
        """Eylemin kategorisini bul"""
        category_maps = [
            (self.MOVEMENT_ACTIONS, 'movement'),
            (self.REST_ACTIONS, 'rest'),
            (self.CONSUMPTION_ACTIONS, 'consumption'),
            (self.WORK_ACTIONS, 'work'),
            (self.SOCIAL_ACTIONS, 'social'),
            (self.EMOTIONAL_ACTIONS, 'emotional'),
            (self.HEALTH_ACTIONS, 'health'),
            (self.HOUSEHOLD_ACTIONS, 'household'),
            (self.TRANSPORT_ACTIONS, 'transport'),
        ]
        
        for category_dict, category_name in category_maps:
            if action in category_dict:
                return category_name
        
        return 'unknown'
    
    def is_action_possible(self, action: str, entity_states: List[str]) -> Tuple[bool, Optional[str]]:
        """
        Eylem bu durumda mümkün mü?
        
        Returns:
            (is_possible, reason)
        """
        action_norm = action.lower() if action else ""
        for state in entity_states:
            impossible = self.IMPOSSIBLE_ACTIONS.get(state, [])
            for root in impossible:
                if action_norm == root or action_norm.startswith(root):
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










