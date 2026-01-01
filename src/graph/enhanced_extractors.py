"""
Çoklu Varlık ve Edilgen Fiil Detection
Multi-entity support ve passive voice handling
"""

import re
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class MultiEntity:
    """Çoklu varlık (koordinasyon)"""
    entities: List[str] = field(default_factory=list)
    conjunction: str = ""  # "ve", "ile", "veya"
    is_compound: bool = False  # Tek özne gibi mi davransın?


@dataclass 
class PassiveVerbInfo:
    """Edilgen fiil bilgisi"""
    verb_root: str
    is_passive: bool = False
    is_reflexive: bool = False  # Dönüşlü
    is_causative: bool = False  # Ettirgen
    has_agent: bool = False  # "Ali tarafından" gibi
    agent: Optional[str] = None
    theme: Optional[str] = None  # Etkilenen varlık


class MultiEntityDetector:
    """
    Çoklu varlık tespiti
    
    Örnek:
    - "Ali ve Ayşe koştu" → [Ali, Ayşe]
    - "Mehmet ile Zeynep geldi" → [Mehmet, Zeynep]
    """
    
    # Koordinasyon bağlaçları
    CONJUNCTIONS = {
        've': 'and',
        'ile': 'with',
        'veya': 'or',
        'ya da': 'or',
        'hem ... hem': 'both',
        ',': 'list'
    }
    
    def detect_multi_entity(self, text: str) -> MultiEntity:
        """
        Çoklu varlık tespit et
        
        Args:
            text: Cümle
            
        Returns:
            MultiEntity objesi
        """
        result = MultiEntity()
        
        # Temporal expression'lar (özne olamaz!)
        temporal_expressions = {
            'bugün', 'dün', 'yarın', 'şimdi', 'sonra', 'önce',
            'sabah', 'akşam', 'gece', 'öğlen', 'evvelsi', 'öbür'
        }
        
        # "Ali ve Ayşe" pattern
        pattern_and = r'([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)\s+(ve|ile)\s+([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)'
        match = re.search(pattern_and, text, re.UNICODE)
        
        if match:
            entities = [match.group(1), match.group(3)]
            # Temporal filtreleme
            filtered = [e for e in entities if e.lower() not in temporal_expressions]
            if filtered:
                result.entities = filtered
                result.conjunction = match.group(2)
                result.is_compound = len(filtered) > 1
                logger.debug(f"Çoklu varlık tespit: {result.entities} ({result.conjunction})")
                return result
        
        # "Ali, Ayşe ve Mehmet" pattern (listeli)
        pattern_list = r'([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)(?:\s*,\s*([A-ZÇĞİÖŞÜ][a-zçğıöşü]+))+\s+ve\s+([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)'
        match_list = re.search(pattern_list, text, re.UNICODE)
        
        if match_list:
            # Tüm isimleri çıkar
            names = re.findall(r'[A-ZÇĞİÖŞÜ][a-zçğıöşü]+', text[:match_list.end()])
            # Temporal filtreleme
            filtered = [n for n in names if n.lower() not in temporal_expressions]
            if filtered:
                result.entities = filtered
                result.conjunction = 've'
                result.is_compound = len(filtered) > 1
                logger.debug(f"Listeli çoklu varlık: {result.entities}")
                return result
        
        # Tek varlık (proper noun) - TÜM proper noun'ları bul ve temporal olmayan ilkini al
        all_proper = re.findall(r'[A-ZÇĞİÖŞÜ][a-zçğıöşü]+', text)
        for proper in all_proper:
            if proper.lower() not in temporal_expressions:
                result.entities = [proper]
                result.is_compound = False
                return result
        
        return result


class PassiveVoiceDetector:
    """
    Edilgen fiil tespiti (Zemberek çıktısından)
    
    Türkçe edilgen ekleri:
    - -ıl, -il, -ul, -ül (kapandı, açıldı)
    - -ın, -in, -un, -ün (kırın-)
    - -n (yıkan-)
    
    Dönüşlü ekler:
    - -ın, -in, -un, -ün (giyindi, yıkandı)
    """
    
    # Edilgen ek pattern'leri
    PASSIVE_PATTERNS = [
        r'[ıiuü]l[dmt][ıiuüaeıo]',  # kapandı, açıldı
        r'[ıiuü]n[dmt][ıiuüaeıo]',  # kırındı
    ]
    
    # Bilinen edilgen kökler
    KNOWN_PASSIVES = {
        'kapan': ('kapa', 'passive'),     # kapandı < kapattı
        'açıl': ('aç', 'passive'),        # açıldı < açtı
        'kırıl': ('kır', 'passive'),      # kırıldı < kırdı
        'yıkıl': ('yık', 'passive'),      # yıkıldı < yıktı
        'satıl': ('sat', 'passive'),      # satıldı < sattı
    }
    
    # Dönüşlü fiiller (reflexive)  
    REFLEXIVE_VERBS = [
        'giyindi', 'yıkandı', 'tarandı', 'süslendi',
        'giyin', 'yıkan', 'taran', 'svslen'
    ]
    
    def detect_passive(
        self, 
        verb: str, 
        morphology_output: Optional[str] = None
    ) -> PassiveVerbInfo:
        """
        Edilgen fiil tespit et
        
        Args:
            verb: Fiil (çekimli)
            morphology_output: Zemberek çıktısı (varsa)
            
        Returns:
            PassiveVerbInfo objesi
        """
        result = PassiveVerbInfo(verb_root=verb)
        verb_lower = verb.lower()
        
        # 1. Zemberek çıktısında Passive varsa
        if morphology_output and 'Pass' in morphology_output:
            result.is_passive = True
            logger.debug(f"Edilgen (Zemberek): {verb}")
            return result
        
        # 2. Bilinen edilgen köklerden mi?
        for passive_root, (active_root, voice_type) in self.KNOWN_PASSIVES.items():
            if passive_root in verb_lower:
                result.is_passive = True
                result.verb_root = active_root
                logger.debug(f"Edilgen (bilinen): {verb} → {active_root}")
                return result
        
        # 3. Dönüşlü fiil mi?
        for reflexive in self.REFLEXIVE_VERBS:
            if reflexive in verb_lower:
                result.is_reflexive = True
                logger.debug(f"Dönüşlü: {verb}")
                return result
        
        # 4. Pattern matching
        for pattern in self.PASSIVE_PATTERNS:
            if re.search(pattern, verb_lower):
                result.is_passive = True
                logger.debug(f"Edilgen (pattern): {verb}")
                return result
        
        return result
    
    def extract_agent_theme(
        self, 
        sentence: str, 
        passive_info: PassiveVerbInfo
    ) -> PassiveVerbInfo:
        """
        Edilgen cümlede agent (yapan) ve theme (etkilenen) çıkar
        
        Örnek:
        - "Kapı kapandı" → theme=Kapı, agent=None
        - "Kapı Ali tarafından kapandı" → theme=Kapı, agent=Ali
        """
        
        if not passive_info.is_passive:
            return passive_info
        
        # "... tarafından" pattern (agent)
        agent_pattern = r'([A-ZÇĞİÖŞÜ][a-zçğıöşü]+)\s+tarafından'
        agent_match = re.search(agent_pattern, sentence, re.UNICODE)
        
        if agent_match:
            passive_info.agent = agent_match.group(1)
            passive_info.has_agent = True
            logger.debug(f"Agent bulundu: {passive_info.agent}")
        
        # Theme: Cümle başındaki isim (genelde)
        # "Kapı kapandı" → Kapı = theme
        words = sentence.split()
        if words:
            first_word = words[0]
            if first_word[0].isupper() and first_word != passive_info.agent:
                passive_info.theme = first_word
                logger.debug(f"Theme: {passive_info.theme}")
        
        return passive_info


class EnhancedSubjectExtractor:
    """
    Geliştirilmiş özne çıkarıcı
    - Çoklu varlık desteği
    - Edilgen fiil handling
    - Zemberek entegrasyonu
    """
    
    def __init__(self):
        self.multi_detector = MultiEntityDetector()
        self.passive_detector = PassiveVoiceDetector()
        
        # Temporal expression'lar (özne olamaz!)
        self.temporal_expressions = {
            'bugün', 'dün', 'yarın', 'şimdi', 'sonra', 'önce',
            'sabah', 'akşam', 'gece', 'öğlen', 'evvelsi', 'öbür'
        }
    
    def extract_subject(
        self,
        sentence: str,
        verb_info: Optional[Dict] = None
    ) -> Tuple[List[str], str, float]:
        """
        Özne çıkar (geliştirilmiş)
        
        Args:
            sentence: Cümle
            verb_info: Zemberek fiil bilgisi (opsiyonel)
            
        Returns:
            (subject_list, subject_type, confidence)
        """
        
        # 1. Edilgen fiil kontrolü
        if verb_info and 'Pass' in str(verb_info):
            passive_info = self.passive_detector.detect_passive(
                verb_info.get('word', ''),
                str(verb_info)
            )
            passive_info = self.passive_detector.extract_agent_theme(
                sentence, passive_info
            )
            
            if passive_info.is_passive:
                if passive_info.agent:
                    # Agent var → özne = agent
                    return [passive_info.agent], 'passive_agent', 0.85
                elif passive_info.theme:
                    # Agent yok → tema döndür (özne değil, ama entity olabilir)
                    return [passive_info.theme], 'passive_theme', 0.70
                else:
                    # Hiç bulunamadı
                    return [], 'passive_no_subject', 0.0
        
        # 2. Çoklu varlık kontrolü
        multi = self.multi_detector.detect_multi_entity(sentence)
        
        if multi.is_compound and len(multi.entities) > 1:
            # Temporal filtreleme
            filtered = [
                e for e in multi.entities 
                if e.lower() not in self.temporal_expressions
            ]
            if filtered:
                return filtered, 'multi_entity', 0.90
        
        # 3. Tek varlık
        if multi.entities:
            entity = multi.entities[0]
            if entity.lower() not in self.temporal_expressions:
                return [entity], 'single_entity', 0.85
        
        # 4. Bulunamadı
        return [], 'unknown', 0.0


# Global instances
multi_entity_detector = MultiEntityDetector()
passive_voice_detector = PassiveVoiceDetector()
enhanced_subject_extractor = EnhancedSubjectExtractor()


# Convenience functions
def detect_multi_entity(text: str) -> MultiEntity:
    """Çoklu varlık tespit et"""
    return multi_entity_detector.detect_multi_entity(text)


def detect_passive_voice(verb: str, morph_output: str = None) -> PassiveVerbInfo:
    """Edilgen fiil tespit et"""
    return passive_voice_detector.detect_passive(verb, morph_output)


def extract_enhanced_subject(sentence: str, verb_info: Dict = None) -> Tuple[List[str], str, float]:
    """Geliştirilmiş özne çıkar"""
    return enhanced_subject_extractor.extract_subject(sentence, verb_info)
