"""
Semantic State Detector - Word Embeddings ile Durum Tespiti

LLM OLMADAN akıllı durum tespiti:
1. Morfolojik kök analizi
2. Sentence embeddings ile semantic similarity
3. Commonsense KB lookup

Bu sayede:
- "öldü" = "can verdi" = "hayatını kaybetti" = "vefat etti" → "ölü"
- Kural tabanlı değil, ANLAM tabanlı!
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from loguru import logger
import re

# Sentence Transformers (local, ücretsiz, hızlı)
try:
    from sentence_transformers import SentenceTransformer, util
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logger.warning("sentence-transformers bulunamadı. pip install sentence-transformers")


@dataclass
class StateCandidate:
    """Durum adayı"""
    state_name: str
    confidence: float
    source: str  # 'morphological', 'semantic', 'kb'
    matched_phrase: Optional[str] = None


class SemanticStateDetector:
    """
    Semantic similarity ile durum tespiti
    
    Avantajlar:
    - LLM gerektirmez (local model)
    - Tüm varyasyonları yakalar
    - Hızlı (~50ms per query)
    - Ücretsiz
    
    Kullanılan model: paraphrase-multilingual-MiniLM-L12-v2
    - Türkçe dahil 50+ dil
    - 384 boyutlu embedding
    - ~120MB model
    """
    
    # ═══════════════════════════════════════════════════════════════
    # DURUM SÖZLÜĞÜ - Tüm bilinen durumlar ve varyasyonları
    # ═══════════════════════════════════════════════════════════════
    
    STATE_DEFINITIONS = {
        # ────────────────────────────────────────────────────────────
        # KRİTİK DURUMLAR (Mantıksal kısıtlar için önemli)
        # ────────────────────────────────────────────────────────────
        'ölü': {
            'category': 'yaşam',
            'is_critical': True,
            'is_permanent': True,
            'prevents_actions': True,
            'phrases': [
                # Doğrudan ifadeler
                'öldü', 'can verdi', 'hayatını kaybetti', 'vefat etti',
                'son nefesini verdi', 'ruhunu teslim etti', 'göçtü',
                'aramızdan ayrıldı', 'ebediyete intikal etti', 'yaşamını yitirdi',
                # ASCII varyantları
                'hayatini kaybetti', 'yasamini yitirdi', 'oldu',
                'toprağa verildi', 'defnedildi', 'cenazesi kaldırıldı',
                'ölmüş', 'ölen', 'merhum', 'rahmetli', 'müteveffa',
                'katledildi', 'öldürüldü', 'infaz edildi', 'idam edildi',
                'boğuldu', 'intihar etti', 'kendini öldürdü',
                'kaza sonucu öldü', 'hayatını kaybetmiş', 'ölü bulundu',
                # Edebi/dolaylı ifadeler
                'gözlerini hayata yumdu', 'gözlerini kapadı', 'gözlerini yumdu',
                'dünyaya veda etti', 'dünyadan göçtü', 'fani dünyayı terk etti',
                'son yolculuğuna çıktı', 'ebedi yolculuğuna çıktı',
                "Hakk'ın rahmetine kavuştu", 'rahmetli oldu', 'rahmete kavuştu',
                # Askeri terminoloji
                'şehit düştü', 'şehit oldu', 'şehadet', 'şehitlik',
                # Tıbbi ifadeler
                'kalbi durdu', 'kalp krizi geçirdi', 'nabzı yok', 'nabız yok',
                'nefesi kesildi', 'soluk alamadı', 'hayati fonksiyonları durdu',
                'beyin ölümü gerçekleşti', 'klinik olarak öldü',
                # Diğer
                'ahirete göçtü', 'öbür dünyaya göçtü', 'öte tarafa geçti',
                'beka alemine göçtü', 'dara-ı bekaya irtihal etti'
            ],
            'verb_roots': ['öl', 'vefat', 'göç', 'can ver', 'şehit']
        },
        
        'ağır yaralı': {
            'category': 'sağlık',
            'is_critical': True,
            'is_permanent': False,
            'prevents_actions': True,
            'phrases': [
                'ağır yaralandı', 'can çekişiyor', 'yoğun bakımda',
                'hayati tehlikesi var', 'durumu kritik', 'komada',
                'bitkisel hayatta', 'bitkisel hayata girdi', 'felç geçirdi', 'kıpırdayamıyor',
                'yatağa mahkum', 'hareket edemiyor', 'ölüm döşeğinde'
            ],
            'verb_roots': ['yaralan', 'felç']
        },
        
        'baygın': {
            'category': 'bilinç',
            'is_critical': True,
            'is_permanent': False,
            'prevents_actions': True,
            'phrases': [
                'bayıldı', 'kendinden geçti', 'bilincini kaybetti',
                'yere yığıldı', 'baygın düştü', 'fenalaştı'
            ],
            'verb_roots': ['bayıl', 'fenalaş']
        },
        
        # ────────────────────────────────────────────────────────────
        # FİZİKSEL DURUMLAR
        # ────────────────────────────────────────────────────────────
        'yorgun': {
            'category': 'fiziksel',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'yoruldu', 'bitkin düştü', 'halsiz kaldı', 'takati kesildi',
                'yorgun argın', 'tükenmiş', 'enerjisi bitti', 'canı çıktı',
                'nefes nefese kaldı', 'soluk soluğa'
            ],
            'verb_roots': ['yorul', 'bitkin', 'tüken', 'halsizleş']
        },
        
        'dinlenmiş': {
            'category': 'fiziksel',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'dinlendi', 'kendine geldi', 'toparlandı',
                'enerjik', 'zinde', 'formda', 'güç topladı'
            ],
            'verb_roots': ['dinlen', 'topla']  # 'uyan' kaldırıldı - ayrı state
        },
        
        'aç': {
            'category': 'fiziksel',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'acıktı', 'karnı aç', 'açlıktan ölüyor', 'midesi kazınıyor',
                'midem kazınıyor', 'mide kazınıyor', 'karnım aç',
                'yemek yemedi', 'aç kaldı', 'karnı gurulduyor',
                'kahvaltı yapmadım', 'yemek yemedim', 'aç susuz'
            ],
            'verb_roots': ['acık', 'aç kal']
        },
        
        'tok': {
            'category': 'fiziksel',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'yedi', 'yemek yedi', 'karnını doyurdu', 'tok',
                'tıka basa doydu', 'midesini doldurdu'
            ],
            'verb_roots': ['ye', 'doyur', 'doy']
        },
        
        'hasta': {
            'category': 'sağlık',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'hastalandı', 'rahatsızlandı', 'hasta düştü', 'ateşi çıktı',
                'grip oldu', 'nezle oldu', 'hasta yatıyor', 'yatağa düştü'
            ],
            'verb_roots': ['hastalan', 'rahatsızlan']
        },
        
        'uyuyor': {
            'category': 'bilinç',
            'is_critical': False,
            'is_permanent': False,
            'prevents_actions': True,
            'phrases': [
                'uyudu', 'uykuya daldı', 'uyuyor', 'uykuda',
                'gözleri kapandı', 'derin uykuda', 'horluyor'
            ],
            'verb_roots': ['uyu', 'dal']
        },
        
        'uyanık': {
            'category': 'bilinç',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'uyandı', 'gözlerini açtı', 'uyanık', 'ayakta',
                'kalktı', 'yataktan kalktı'
            ],
            'verb_roots': ['uyan', 'kalk']
        },
        
        'sarhoş': {
            'category': 'bilinç',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'sarhoş oldu', 'kafayı buldu', 'içti', 'zil zurna',
                'ayakta duramıyor', 'alkollü', 'içkili'
            ],
            'verb_roots': ['sarhoş ol', 'iç']
        },
        
        # ────────────────────────────────────────────────────────────
        # DUYGUSAL DURUMLAR
        # ────────────────────────────────────────────────────────────
        'mutlu': {
            'category': 'duygusal',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'mutlu oldu', 'sevindi', 'neşelendi', 'keyiflendi',
                'gülümsedi', 'kahkaha attı', 'sevinçten uçuyor',
                'havalarda', 'çok mutlu', 'bayram etti'
            ],
            'verb_roots': ['mutlu ol', 'sevin', 'neşelen', 'gül']
        },
        
        'üzgün': {
            'category': 'duygusal',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'üzüldü', 'kederli', 'mutsuz', 'hüzünlü', 'mahzun',
                'ağladı', 'gözyaşı döktü', 'morali bozuldu',
                'yıkıldı', 'perişan oldu', 'dertli'
            ],
            'verb_roots': ['üzül', 'ağla', 'kedirlen']
        },
        
        'kızgın': {
            'category': 'duygusal',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'kızdı', 'sinirlendi', 'öfkelendi', 'çıldırdı',
                'köpürdü', 'tepesi attı', 'çılgına döndü', 'deliye döndü',
                'küplere bindi', 'ateş püskürdü'
            ],
            'verb_roots': ['kız', 'sinirlen', 'öfkelen']
        },
        
        'korkmuş': {
            'category': 'duygusal',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'korktu', 'ürktü', 'paniğe kapıldı', 'dehşete düştü',
                'tir tir titriyor', 'korkudan dondu', 'taş kesildi',
                'korkudan öldü', 'korkudan bayıldı'
            ],
            'verb_roots': ['kork', 'ürk', 'panikle']
        },
        
        'şaşkın': {
            'category': 'duygusal',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'şaşırdı', 'hayret etti', 'afallıdı', 'dona kaldı',
                'ağzı açık kaldı', 'şok oldu', 'inanamadı'
            ],
            'verb_roots': ['şaşır', 'hayret et', 'afalla']
        },
        
        # ────────────────────────────────────────────────────────────
        # KONUM/POZİSYON DURUMLARI
        # ────────────────────────────────────────────────────────────
        'oturuyor': {
            'category': 'pozisyon',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'oturdu', 'oturuyor', 'oturmuş', 'koltuğa oturdu',
                'yere oturdu', 'çömeldi'
            ],
            'verb_roots': ['otur', 'çömel']
        },
        
        'ayakta': {
            'category': 'pozisyon',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'kalktı', 'ayağa kalktı', 'dikiliyor', 'ayakta duruyor'
            ],
            'verb_roots': ['kalk', 'ayaklan', 'dikil']
        },
        
        'yatıyor': {
            'category': 'pozisyon',
            'is_critical': False,
            'is_permanent': False,
            'phrases': [
                'yattı', 'uzandı', 'yere uzandı', 'yatağa yattı',
                'sırtüstü yatıyor', 'yüzükoyun yatıyor'
            ],
            'verb_roots': ['yat', 'uzan']
        }
    }
    
    def __init__(self, model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
        """
        Args:
            model_name: Sentence transformer model
                - paraphrase-multilingual-MiniLM-L12-v2 (önerilen, 50+ dil)
                - distiluse-base-multilingual-cased-v2 (alternatif)
        """
        self.model_name = model_name
        self.model = None
        self.available = False
        
        # Önceden hesaplanmış embeddings (cache)
        self._phrase_embeddings = {}
        self._state_embeddings = {}
        
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self._load_model()
                self.available = True
            except Exception as e:
                logger.error(f"Semantic model yüklenemedi: {e}")
        else:
            logger.warning("Semantic detection kullanılamıyor. Fallback: morfolojik pattern")
    
    def _load_model(self):
        """Model yükle ve phrase embeddings hesapla"""
        logger.info(f"Semantic model yükleniyor: {self.model_name}")
        
        self.model = SentenceTransformer(self.model_name)
        
        # Tüm phrase'lerin embedding'lerini önceden hesapla
        all_phrases = []
        phrase_to_state = {}
        
        for state_name, state_info in self.STATE_DEFINITIONS.items():
            for phrase in state_info['phrases']:
                all_phrases.append(phrase)
                phrase_to_state[phrase] = state_name
        
        # Batch embedding (çok daha hızlı)
        logger.info(f"{len(all_phrases)} phrase için embedding hesaplanıyor...")
        embeddings = self.model.encode(all_phrases, convert_to_tensor=True)
        
        for i, phrase in enumerate(all_phrases):
            self._phrase_embeddings[phrase] = {
                'embedding': embeddings[i],
                'state': phrase_to_state[phrase]
            }
        
        logger.info(f"Semantic State Detector yüklendi ({len(all_phrases)} phrase)")
    
    def is_available(self) -> bool:
        return self.available
    
    def detect_state(
        self,
        sentence: str,
        verb_root: Optional[str] = None,
        threshold: float = 0.5
    ) -> Optional[Dict]:
        """
        Cümleden durum tespit et (3 katmanlı)
        
        Katmanlar:
        1. Morfolojik: Fiil kökü → durum
        2. Exact match: Phrase eşleşme
        3. Semantic: Embedding similarity
        
        Args:
            sentence: Analiz edilecek cümle
            verb_root: Fiil kökü (varsa)
            threshold: Semantic similarity threshold
            
        Returns:
            {
                'state_name': 'ölü',
                'confidence': 0.95,
                'source': 'morphological/exact/semantic',
                'is_critical': True,
                'category': 'yaşam',
                ...
            }
        """
        results = []
        
        # ═══════════════════════════════════════════════════════════
        # KATMAN 1: Morfolojik Kök Eşleşme (En güvenilir)
        # ═══════════════════════════════════════════════════════════
        if verb_root:
            morphological_result = self._detect_by_verb_root(verb_root)
            if morphological_result:
                results.append(morphological_result)
                logger.debug(f"Morfolojik tespit: {verb_root} → {morphological_result.state_name}")
        
        # ═══════════════════════════════════════════════════════════
        # KATMAN 2: Exact Phrase Match
        # ═══════════════════════════════════════════════════════════
        exact_result = self._detect_by_exact_match(sentence)
        if exact_result:
            results.append(exact_result)
            logger.debug(f"Exact match: {exact_result.matched_phrase} → {exact_result.state_name}")
        
        # ═══════════════════════════════════════════════════════════
        # KATMAN 3: Semantic Similarity (Embeddings)
        # ═══════════════════════════════════════════════════════════
        if self.is_available():
            semantic_result = self._detect_by_semantic(sentence, threshold)
            if semantic_result:
                state_info = self.STATE_DEFINITIONS.get(semantic_result.state_name, {})
                is_critical = state_info.get('is_critical', False)
                if is_critical and semantic_result.source == 'semantic_similarity' and semantic_result.confidence < 0.60:
                    logger.debug(
                        f"Skip low-confidence critical state: {semantic_result.state_name} "
                        f"(conf={semantic_result.confidence:.2f})"
                    )
                else:
                    results.append(semantic_result)
                    logger.debug(
                        f"Semantic: {semantic_result.matched_phrase} → "
                        f"{semantic_result.state_name} (conf={semantic_result.confidence:.2f})"
                    )
        
        # En yüksek confidence'ı seç
        if results:
            best = max(results, key=lambda r: r.confidence)
            state_info = self.STATE_DEFINITIONS.get(best.state_name, {})
            
            return {
                'state_name': best.state_name,
                'confidence': best.confidence,
                'source': best.source,
                'matched_phrase': best.matched_phrase,
                'is_critical': state_info.get('is_critical', False),
                'is_permanent': state_info.get('is_permanent', False),
                'category': state_info.get('category', 'diğer'),
                'prevents_actions': state_info.get('prevents_actions', False)
            }
        
        return None
    
    def _detect_by_verb_root(self, verb_root: str) -> Optional[StateCandidate]:
        """Fiil kökünden durum tespit et"""
        verb_root_lower = verb_root.lower().strip()
        
        for state_name, state_info in self.STATE_DEFINITIONS.items():
            verb_roots = state_info.get('verb_roots', [])
            for root in verb_roots:
                if verb_root_lower == root or verb_root_lower.startswith(root):
                    return StateCandidate(
                        state_name=state_name,
                        confidence=0.98,  # Morfolojik = çok güvenilir
                        source='morphological',
                        matched_phrase=verb_root
                    )
        
        return None
    
    def _detect_by_exact_match(self, sentence: str) -> Optional[StateCandidate]:
        """Exact phrase eşleşme"""
        sentence_lower = sentence.lower()
        
        for state_name, state_info in self.STATE_DEFINITIONS.items():
            for phrase in state_info['phrases']:
                if phrase.lower() in sentence_lower:
                    return StateCandidate(
                        state_name=state_name,
                        confidence=0.95,  # Exact match = güvenilir
                        source='exact_match',
                        matched_phrase=phrase
                    )
        
        return None
    
    def _detect_by_semantic(
        self,
        sentence: str,
        threshold: float
    ) -> Optional[StateCandidate]:
        """Semantic similarity ile tespit"""
        if not self.model:
            return None
        
        # Cümle embedding'i
        sentence_embedding = self.model.encode(sentence, convert_to_tensor=True)
        
        # Tüm phrase'lerle karşılaştır
        best_match = None
        best_score = 0.0
        best_state = None
        
        for phrase, info in self._phrase_embeddings.items():
            score = util.cos_sim(sentence_embedding, info['embedding']).item()
            
            if score > best_score:
                best_score = score
                best_match = phrase
                best_state = info['state']
        
        if best_score >= threshold:
            return StateCandidate(
                state_name=best_state,
                confidence=best_score,
                source='semantic_similarity',
                matched_phrase=best_match
            )
        
        return None
    
    def get_all_states(self) -> List[str]:
        """Tüm bilinen durumların listesi"""
        return list(self.STATE_DEFINITIONS.keys())
    
    def get_critical_states(self) -> List[str]:
        """Kritik durumların listesi"""
        return [
            name for name, info in self.STATE_DEFINITIONS.items()
            if info.get('is_critical', False)
        ]
    
    def add_state_definition(
        self,
        state_name: str,
        phrases: List[str],
        category: str = 'diğer',
        is_critical: bool = False,
        is_permanent: bool = False,
        verb_roots: List[str] = None
    ):
        """Yeni durum tanımı ekle"""
        self.STATE_DEFINITIONS[state_name] = {
            'category': category,
            'is_critical': is_critical,
            'is_permanent': is_permanent,
            'phrases': phrases,
            'verb_roots': verb_roots or []
        }
        
        # Embeddings güncelle (eğer model yüklüyse)
        if self.model:
            for phrase in phrases:
                embedding = self.model.encode(phrase, convert_to_tensor=True)
                self._phrase_embeddings[phrase] = {
                    'embedding': embedding,
                    'state': state_name
                }
        
        logger.info(f"Yeni durum eklendi: {state_name} ({len(phrases)} phrase)")


# ═══════════════════════════════════════════════════════════════════════
# COMMONSENSE KNOWLEDGE BASE (Genişletilmiş)
# ═══════════════════════════════════════════════════════════════════════

class ExtendedCommonsenseKB:
    """
    Genişletilmiş Commonsense Knowledge Base
    
    Eylem → Sonuç Durumları mapping
    """
    
    # Eylem → [olası sonuç durumları]
    ACTION_EFFECTS = {
        # ─────────────────────────────────────────────────────
        # ÖLÜM İLE İLGİLİ
        # ─────────────────────────────────────────────────────
        'öl': ['ölü'],
        'öldür': ['ölü'],  # nesne için
        'vefat et': ['ölü'],
        'can ver': ['ölü'],
        'hayatını kaybet': ['ölü'],
        'intihar et': ['ölü'],
        'boğul': ['ölü'],
        'katlet': ['ölü'],
        'infaz et': ['ölü'],
        
        # ─────────────────────────────────────────────────────
        # FİZİKSEL AKTİVİTELER
        # ─────────────────────────────────────────────────────
        'koş': ['yorgun', 'terli', 'nefes nefese'],
        'yürü': ['yorgun'],  # uzun süre
        'çalış': ['yorgun'],
        'spor yap': ['yorgun', 'terli'],
        'egzersiz yap': ['yorgun'],
        'maraton koş': ['çok yorgun', 'bitkin'],
        'ağırlık kaldır': ['yorgun'],
        'yüz': ['yorgun', 'ıslak'],
        'dans et': ['yorgun', 'terli'],
        
        # ─────────────────────────────────────────────────────
        # DİNLENME
        # ─────────────────────────────────────────────────────
        'dinlen': ['dinlenmiş', 'zinde'],
        'uyu': ['uyuyor'],
        'uyan': ['uyanık'],
        'kestir': ['dinlenmiş'],
        'tatil yap': ['dinlenmiş'],
        'mola ver': ['dinlenmiş'],
        
        # ─────────────────────────────────────────────────────
        # YEME İÇME
        # ─────────────────────────────────────────────────────
        'ye': ['tok'],
        'yemek ye': ['tok'],
        'doyur': ['tok'],
        'acık': ['aç'],
        'aç kal': ['aç'],
        'iç': ['susuzluğu giderilmiş'],  # su
        'alkol al': ['sarhoş'],
        'sarhoş ol': ['sarhoş'],
        'kafa bul': ['sarhoş'],
        
        # ─────────────────────────────────────────────────────
        # SAĞLIK
        # ─────────────────────────────────────────────────────
        'hastalan': ['hasta'],
        'rahatsızlan': ['hasta'],
        'grip ol': ['hasta'],
        'iyileş': ['sağlıklı'],
        'tedavi ol': ['sağlıklı'],
        'ameliyat ol': ['ağır yaralı'],  # sonra iyileşir
        'yaralan': ['yaralı'],
        'kaza geçir': ['yaralı', 'ağır yaralı'],
        
        # ─────────────────────────────────────────────────────
        # BİLİNÇ DURUMLARI
        # ─────────────────────────────────────────────────────
        'bayıl': ['baygın'],
        'kendinden geç': ['baygın'],
        'fenalaş': ['baygın', 'hasta'],
        'ayıl': ['uyanık'],
        'kendine gel': ['uyanık'],
        
        # ─────────────────────────────────────────────────────
        # DUYGUSAL
        # ─────────────────────────────────────────────────────
        'sevin': ['mutlu'],
        'mutlu ol': ['mutlu'],
        'gül': ['mutlu'],
        'eğlen': ['mutlu'],
        'üzül': ['üzgün'],
        'ağla': ['üzgün'],
        'kedirlen': ['üzgün'],
        'yas tut': ['üzgün'],
        'sinirlien': ['kızgın'],
        'öfkelen': ['kızgın'],
        'kız': ['kızgın'],
        'kork': ['korkmuş'],
        'ürk': ['korkmuş'],
        'panikle': ['korkmuş'],
        'şaşır': ['şaşkın'],
        'hayret et': ['şaşkın'],
        'şok ol': ['şaşkın'],
        
        # ─────────────────────────────────────────────────────
        # POZİSYON
        # ─────────────────────────────────────────────────────
        'otur': ['oturuyor'],
        'kalk': ['ayakta'],
        'yat': ['yatıyor'],
        'uzan': ['yatıyor'],
        'çömel': ['oturuyor'],
        'diz çök': ['oturuyor'],
    }
    
    # Durum uyumsuzlukları (aynı anda olamaz)
    INCOMPATIBLE_STATES = [
        {'ölü', 'canlı'},
        {'uyuyor', 'uyanık'},
        {'aç', 'tok'},
        {'yorgun', 'dinlenmiş'},
        {'mutlu', 'üzgün'},
        {'oturuyor', 'ayakta', 'yatıyor'},
        {'baygın', 'uyanık'},
        {'sarhoş', 'ayık'},
        {'hasta', 'sağlıklı'},
    ]
    
    # Eylem engelleyen durumlar
    STATE_PREVENTS_ACTION = {
        'ölü': ['*'],  # Tüm eylemler
        'baygın': ['*'],  # Tüm eylemler
        'uyuyor': ['koş', 'yürü', 'konuş', 'ye', 'çalış'],  # Bazı eylemler
        'ağır yaralı': ['koş', 'yürü', 'spor yap'],
        'kör': ['gör', 'oku', 'bak'],
        'sağır': ['duy', 'dinle'],
        'felçli': ['yürü', 'koş', 'zıpla'],
    }
    
    def __init__(self):
        logger.info(f"ExtendedCommonsenseKB başlatıldı ({len(self.ACTION_EFFECTS)} eylem)")
    
    def get_effects(self, action: str) -> List[str]:
        """Eylemin olası sonuç durumlarını getir"""
        action_lower = action.lower().strip()
        
        # Exact match
        if action_lower in self.ACTION_EFFECTS:
            return self.ACTION_EFFECTS[action_lower]
        
        # Partial match (başlangıç)
        for key, effects in self.ACTION_EFFECTS.items():
            if action_lower.startswith(key) or key.startswith(action_lower):
                return effects
        
        return []
    
    def is_action_possible(
        self,
        action: str,
        current_states: List[str]
    ) -> Tuple[bool, Optional[str]]:
        """
        Bu durumlarda bu eylem mümkün mü?
        
        Returns:
            (possible, reason)
        """
        action_lower = action.lower().strip()
        
        for state in current_states:
            state_lower = state.lower()
            
            if state_lower in self.STATE_PREVENTS_ACTION:
                prevented = self.STATE_PREVENTS_ACTION[state_lower]
                
                if '*' in prevented:
                    return False, f"'{state}' durumunda hiçbir eylem yapılamaz"
                
                if action_lower in prevented:
                    return False, f"'{state}' durumunda '{action}' yapılamaz"
        
        return True, None
    
    def are_states_compatible(self, state1: str, state2: str) -> bool:
        """İki durum aynı anda olabilir mi?"""
        s1, s2 = state1.lower(), state2.lower()
        
        for incompatible_set in self.INCOMPATIBLE_STATES:
            if s1 in incompatible_set and s2 in incompatible_set and s1 != s2:
                return False
        
        return True


# ═══════════════════════════════════════════════════════════════════════
# UNIFIED STATE DETECTOR (Tüm yöntemleri birleştirir)
# ═══════════════════════════════════════════════════════════════════════

class UnifiedStateDetector:
    """
    Birleşik Durum Dedektörü
    
    LLM OLMADAN çalışır!
    
    Stratejisi (sırasıyla):
    1. Morfolojik kök → durum
    2. Exact phrase match
    3. Semantic similarity (embeddings)
    4. Commonsense KB (action → effect)
    """
    
    def __init__(self):
        self.semantic_detector = SemanticStateDetector()
        self.commonsense_kb = ExtendedCommonsenseKB()
        
        mode = 'semantic' if self.semantic_detector.is_available() else 'pattern_only'
        logger.info(f"UnifiedStateDetector başlatıldı (mode={mode})")
    
    def detect(
        self,
        sentence: str,
        verb_root: Optional[str] = None,
        threshold: float = 0.5
    ) -> Optional[Dict]:
        """
        Durum tespit et (LLM'siz)
        
        Args:
            sentence: Cümle
            verb_root: Fiil kökü
            threshold: Semantic threshold
        """
        # Yöntem 1: Semantic detector (morfolojik + exact + semantic)
        result = self.semantic_detector.detect_state(
            sentence=sentence,
            verb_root=verb_root,
            threshold=threshold
        )
        
        if result:
            return result
        
        # Yöntem 2: Commonsense KB (verb → effect)
        if verb_root:
            effects = self.commonsense_kb.get_effects(verb_root)
            if effects:
                state_name = effects[0]
                state_info = self.semantic_detector.STATE_DEFINITIONS.get(state_name, {})
                
                return {
                    'state_name': state_name,
                    'confidence': 0.75,  # KB = medium confidence
                    'source': 'commonsense_kb',
                    'is_critical': state_info.get('is_critical', False),
                    'is_permanent': state_info.get('is_permanent', False),
                    'category': state_info.get('category', 'diğer'),
                    'verb': verb_root
                }
        
        return None
    
    def is_action_possible(
        self,
        action: str,
        current_states: List[str]
    ) -> Tuple[bool, Optional[str]]:
        """Bu eylem mevcut durumlarda mümkün mü?"""
        return self.commonsense_kb.is_action_possible(action, current_states)


# Global instance
_unified_detector = None


def get_unified_state_detector() -> UnifiedStateDetector:
    """Global unified detector"""
    global _unified_detector
    if _unified_detector is None:
        _unified_detector = UnifiedStateDetector()
    return _unified_detector
