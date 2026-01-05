"""Graf veri modelleri - Node ve Edge tipleri"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any, Set
from datetime import datetime
import uuid


class NodeType(Enum):
    """Node tipleri"""
    ENTITY = "entity"      # Varlık (Ali, araba, ev)
    EVENT = "event"        # Olay (koşmak, yemek, uyumak)
    STATE = "state"        # Durum (yorgun, mutlu, ölü)


class EdgeType(Enum):
    """Edge (ilişki) tipleri"""
    PERFORMS = "performs"          # Entity → Event (Ali koştu)
    HAS_STATE = "has_state"        # Entity → State (Ali yorgun)
    CAUSES = "causes"              # Event → State (koşmak → yorgun)
    PRECEDES = "precedes"          # Event → Event (koştu SONRA uyudu)
    PREVENTS = "prevents"          # State → Event (yorgun → koşamaz)
    ENABLES = "enables"            # State → Event (dinlenmiş → koşabilir)
    LOCATED_AT = "located_at"      # Entity → Location (Ali İstanbul'da)
    PART_OF = "part_of"            # Entity → Entity (kardeş → aile)


class EntityType(Enum):
    """Varlık tipleri (NER kategorileri)"""
    PERSON = "person"              # İnsan (Ali, Ayşe)
    ORGANIZATION = "organization"  # Organizasyon (şirket, üniversite)
    LOCATION = "location"          # Yer (İstanbul, park)
    OBJECT = "object"              # Nesne (araba, kitap)
    ABSTRACT = "abstract"          # Soyut (fikir, plan)
    UNKNOWN = "unknown"


@dataclass
class TimeInterval:
    """Zaman aralığı - State'lerin geçerlilik süresi"""
    
    start: float                   # Başlangıç zamanı
    end: Optional[float] = None    # Bitiş zamanı (None = hala aktif)
    is_active: bool = True         # Aktif mi?
    
    def contains(self, timestamp: float) -> bool:
        """Verilen zaman bu aralıkta mı?"""
        if self.end is None:
            return timestamp >= self.start
        return self.start <= timestamp <= self.end
    
    def overlaps(self, other: 'TimeInterval') -> bool:
        """İki aralık çakışıyor mu?"""
        if self.end is None or other.end is None:
            return True  # Açık uçlu aralıklar her zaman çakışabilir
        return not (self.end < other.start or other.end < self.start)
    
    def __repr__(self):
        if self.end is None:
            return f"[{self.start}, ∞)"
        return f"[{self.start}, {self.end}]"


@dataclass
class BaseNode:
    """Temel node sınıfı"""
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    node_type: NodeType = NodeType.ENTITY
    label: str = ""                # Node etiketi (gösterim için)
    timestamp: float = 0.0         # Oluşturulma zamanı
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Meta bilgiler
    confidence: float = 1.0        # Çıkarım güven skoru
    source: str = "extraction"     # Nereden geldi? (extraction, inference, user)
    
    def to_dict(self) -> Dict[str, Any]:
        """Dictionary formatına çevir"""
        return {
            'id': self.id,
            'type': self.node_type.value,
            'label': self.label,
            'timestamp': self.timestamp,
            'properties': self.properties,
            'confidence': self.confidence,
            'source': self.source,
        }


@dataclass
class EntityNode(BaseNode):
    """Varlık node'u (Ali, araba, ev, vb.)"""
    
    node_type: NodeType = field(default=NodeType.ENTITY, init=False)
    entity_type: EntityType = EntityType.UNKNOWN
    name: str = ""                 # Varlık adı
    aliases: List[str] = field(default_factory=list)  # "Ali", "o", "kardeşi"
    
    def __post_init__(self):
        if not self.label:
            self.label = self.name
    
    def add_alias(self, alias: str):
        """Takma ad ekle (zamir çözümleme için)"""
        if alias not in self.aliases:
            self.aliases.append(alias)


@dataclass
class EventNode(BaseNode):
    """Olay node'u (koşmak, yemek, uyumak, vb.)"""
    
    node_type: NodeType = field(default=NodeType.EVENT, init=False)
    action: str = ""               # Eylem (fiil kökü)
    verb: str = ""                 # Tam fiil formu (koştu, koşmuştu)
    
    # Zamansal özellikler
    duration: Optional[float] = None  # Süre (saat cinsinden)
    completed: bool = False        # Tamamlanmış mı? (aspect=perfective)
    
    # Fiil özellikleri
    tense: str = ""                # Zaman (past, present, future)
    aspect: str = ""               # Görünüş (perfective, imperfective)
    polarity: str = "positive"     # Olumlu/olumsuz
    
    def __post_init__(self):
        if not self.label:
            self.label = self.action or self.verb
    
    def is_ongoing(self) -> bool:
        """Devam ediyor mu?"""
        return not self.completed


@dataclass
class StateNode(BaseNode):
    """Durum node'u (yorgun, mutlu, ölü, vb.) - FACTTRACK benzeri validity intervals"""
    
    node_type: NodeType = field(default=NodeType.STATE, init=False)
    state_name: str = ""           # Durum adı
    validity: TimeInterval = field(default_factory=lambda: TimeInterval(0.0))
    
    # Durum özellikleri
    is_critical: bool = False      # Kritik durum mu? (ölü, yaralı)
    is_permanent: bool = False     # Kalıcı mı? (ölü = kalıcı)
    intensity: Optional[float] = None  # Yoğunluk (çok yorgun = 0.9)
    
    # YENİ: Tipik süre (saat cinsinden) - Belge Bölüm 4.2
    typical_duration: Optional[float] = None
    
    # YENİ: Durum süreleri kataloğu (saat)
    STATE_DURATIONS = {
        # === FİZİKSEL DURUMLAR ===
        'yorgun': 2.0,          # 2 saat dinlenmeli
        'dinlenmiş': 12.0,      # 12 saat zinde kalır
        'bitkin': 4.0,           # 4 saat çok yorgun
        'zinde': 12.0,           # 12 saat enerji dolu
        'terli': 1.0,            # 1 saat ter kurur
        'nefes_nefese': 0.5,     # 30 dakika nefes düzelir
        
        # === BESLENME ===
        'aç': 4.0,              # 4 saat açlık hisseder
        'tok': 3.0,              # 3 saat tok kalır
        'doygun': 4.0,           # 4 saat doygunluk
        'susuz': 2.0,            # 2 saat susuzluk
        'susuz_değil': 3.0,     # 3 saat susuz kalmaz
        
        # === UYKU ===
        'uykulu': 1.0,           # 1 saat sonra uyumalı
        'uykuda': 8.0,           # 8 saat uyur
        'uyanık': 16.0,          # 16 saat uyanık kalabilir
        
        # === SAĞLIK (KRİTİK) ===
        'ölü': float('inf'),    # Kalıcı
        'baygın': 0.5,           # 30 dakika
        'hasta': 72.0,          # 3 gün
        'yaralı': 168.0,         # 1 hafta (7 gün)
        'sağlıklı': float('inf'),  # Kalıcı (hastalık olmadıkça)
        'iyileşmiş': float('inf'),
        
        # === DUYGUSAL (KISA ÖMÜRLÜ) ===
        'mutlu': 6.0,            # 6 saat mutluluk
        'üzgün': 4.0,            # 4 saat üzgünlük
        'kızgın': 2.0,           # 2 saat öfke
        'korkmuş': 1.0,          # 1 saat korku
        'gururlu': 12.0,         # 12 saat gurur
        'hayal_kırıklığı': 8.0,  # 8 saat hayal kırıklığı
        'memnun': 6.0,           # 6 saat memnuniyet
        
        # === YAŞAM DÖNGÜSÜ (KALİCI) ===
        'canlı': float('inf'),
        'bebek': 1.0 * 365 * 24,   # ~1 yıl
        'yaşlı': float('inf'),
        'genç': 10.0 * 365 * 24,  # ~10 yıl
    }
    
    def __post_init__(self):
        if not self.label:
            self.label = self.state_name
        
        # YENİ: Tipik süreyi otomatik ata
        if self.typical_duration is None:
            self.typical_duration = self.STATE_DURATIONS.get(self.state_name)
        
        # Kalıcı durumları işaretle
        if self.typical_duration == float('inf'):
            self.is_permanent = True
    
    def is_valid_at(self, timestamp: float) -> bool:
        """Bu zamanda durum hala geçerli mi? (Belge Bölüm 4.2)"""
        if self.is_permanent:
            return timestamp >= self.validity.start
        
        return self.validity.contains(timestamp)
    
    def expires_at(self) -> Optional[float]:
        """Durum ne zaman sona erer? (gün cinsinden)"""
        if self.is_permanent:
            return None
        
        if self.validity.end:
            return self.validity.end
        
        if self.typical_duration:
            # Saatten güne çevir
            return self.validity.start + (self.typical_duration / 24.0)
        
        return None
    
    def update_validity_end(self):
        """Geçerlilik bitiş zamanını tipik süreye göre güncelle"""
        expire_time = self.expires_at()
        if expire_time is not None:
            self.validity.end = expire_time
            if self.timestamp > expire_time:
                self.validity.is_active = False
    
    def is_active_at(self, timestamp: float) -> bool:
        """Verilen zamanda aktif mi?"""
        return self.validity.contains(timestamp)
    
    def deactivate(self, end_time: float):
        """Durumu sonlandır"""
        self.validity.end = end_time
        self.validity.is_active = False


@dataclass
class Edge:
    """Graf kenarı (ilişki)"""
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_id: str = ""            # Kaynak node ID
    target_id: str = ""            # Hedef node ID
    edge_type: EdgeType = EdgeType.PERFORMS
    
    # Zamansal özellikler
    timestamp: float = 0.0         # İlişki zamanı
    temporal_relation: Optional[str] = None  # "before", "after", "during"
    
    # İlişki özellikleri
    weight: float = 1.0            # İlişki ağırlığı/güveni
    properties: Dict[str, Any] = field(default_factory=dict)
    
    # Meta
    source: str = "extraction"     # Nereden geldi?
    confidence: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Dictionary formatına çevir"""
        return {
            'id': self.id,
            'source': self.source_id,
            'target': self.target_id,
            'type': self.edge_type.value,
            'timestamp': self.timestamp,
            'temporal_relation': self.temporal_relation,
            'weight': self.weight,
            'properties': self.properties,
            'confidence': self.confidence,
        }
    
    def __repr__(self):
        return f"Edge({self.source_id} --{self.edge_type.value}--> {self.target_id})"


# Type aliases
Node = EntityNode | EventNode | StateNode










