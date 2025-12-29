"""Bilgi çıkarıcılar - Özne, nesne, ilişki tespiti"""

import re
from typing import List, Optional, Tuple, Dict
from loguru import logger

from ..morphology.models import MorphToken, SentenceAnalysis


class SubjectExtractor:
    """
    Özne çıkarıcı - Türkçe söz dizimi kurallarına göre
    
    Türkçe SOV (Subject-Object-Verb) dilidir:
    "Ali kitabı okudu" → Subject: Ali, Object: kitabı, Verb: okudu
    """
    
    # Türkçe zamirler
    PRONOUNS = {
        'ben', 'sen', 'o', 'biz', 'siz', 'onlar',
        'bu', 'şu', 'bunlar', 'şunlar', 'onlar'
    }
    
    # Soru kelimeleri (özne olamaz)
    QUESTION_WORDS = {
        'ne', 'kim', 'nerede', 'nereye', 'nereden',
        'nasıl', 'neden', 'niçin', 'hangi'
    }
    
    # Bağlaçlar (cümle parçaları)
    CONJUNCTIONS = {
        've', 'veya', 'ya', 'ama', 'fakat', 'ancak',
        'çünkü', 'için', 'ki', 'de', 'da'
    }
    
    def __init__(self):
        logger.info("SubjectExtractor başlatıldı")
    
    def extract_subject(
        self,
        sentence: str,
        verb_token: Optional[MorphToken] = None
    ) -> Tuple[Optional[str], str]:
        """
        Cümleden özne çıkar
        
        Args:
            sentence: Analiz edilecek cümle
            verb_token: Fiilin morfolojik analizi (şahıs eki için)
            
        Returns:
            (özne, özne_tipi) tuple
            özne_tipi: 'explicit', 'implicit', 'pronoun'
        """
        tokens = self._tokenize(sentence)
        
        # Strateji 1: İsim özel eki (büyük harfle başlayan)
        for i, token in enumerate(tokens):
            if self._is_proper_noun(token):
                # İyelik eki var mı? "Ali'nin kardeşi koştu" → kardeşi özne
                if i + 1 < len(tokens) and self._has_possessive(tokens[i]):
                    # Bir sonraki kelime özne olabilir
                    if i + 2 < len(tokens):
                        return tokens[i + 1], 'explicit'
                return token, 'explicit'
        
        # Strateji 2: Zamir
        for token in tokens:
            if token.lower() in self.PRONOUNS and token.lower() not in self.QUESTION_WORDS:
                return token, 'pronoun'
        
        # Strateji 3: Gizli özne (fiil şahıs ekinden çıkar)
        if verb_token and verb_token.person:
            person_map = {
                '1sg': 'Ben',
                '2sg': 'Sen', 
                '3sg': 'O',
                '1pl': 'Biz',
                '2pl': 'Siz',
                '3pl': 'Onlar'
            }
            subject = person_map.get(verb_token.person.value, 'O')
            return subject, 'implicit'
        
        # Strateji 4: İlk kelime (eğer fiil değilse)
        if tokens and not self._is_verb_like(tokens[0]):
            return tokens[0], 'explicit'
        
        # Bulunamadı - varsayılan
        return 'O', 'implicit'
    
    def _tokenize(self, sentence: str) -> List[str]:
        """Basit tokenization"""
        # Noktalama işaretlerini temizle
        cleaned = re.sub(r'[.,!?;:]', '', sentence)
        tokens = cleaned.split()
        return [t for t in tokens if t and t.lower() not in self.CONJUNCTIONS]
    
    def _is_proper_noun(self, word: str) -> bool:
        """İsim özel mi? (Büyük harfle başlıyor mu?)"""
        if not word:
            return False
        # Türkçe büyük harfler: İ, Ş, Ğ, Ü, Ö, Ç
        return word[0].isupper() or word[0] in ['İ', 'Ş', 'Ğ', 'Ü', 'Ö', 'Ç']
    
    def _has_possessive(self, word: str) -> bool:
        """İyelik eki var mı? (Ali'nin, Ayşe'nin)"""
        possessive_patterns = [
            r"'(n)?in$",  # 'nin, 'in
            r"'(n)?ın$",  # 'nın, 'ın
            r"'(n)?un$",  # 'nun, 'un
            r"'(n)?ün$",  # 'nün, 'ün
        ]
        return any(re.search(pattern, word, re.IGNORECASE) for pattern in possessive_patterns)
    
    def _is_verb_like(self, word: str) -> bool:
        """Kelime fiil gibi görünüyor mu? (basit heuristic)"""
        # Fiil ekleri
        verb_suffixes = ['dı', 'di', 'du', 'dü', 'mış', 'miş', 'muş', 'müş',
                        'yor', 'iyor', 'uyor', 'üyor', 'ecek', 'acak']
        word_lower = word.lower()
        return any(word_lower.endswith(suffix) for suffix in verb_suffixes)


class RelationExtractor:
    """
    İlişki çıkarıcı - Bağlaç ve pattern analizi
    
    Örnekler:
    - "koştu ve uyudu" → koştu PRECEDES uyudu
    - "koştu çünkü geç kaldı" → geç_kal CAUSES koş
    - "yorgun oldu" → yorgun STATE
    """
    
    # Zamansal sıralama bağlaçları
    TEMPORAL_MARKERS = {
        'sonra': 'after',
        'önce': 'before',
        'ardından': 'after',
        'peşinden': 'after',
        'akabinde': 'after',
        'ertesi': 'after',
        'daha sonra': 'after',
        'bundan önce': 'before',
        'bundan sonra': 'after',
    }
    
    # Nedensellik bağlaçları
    CAUSAL_MARKERS = {
        'çünkü': 'because',
        'için': 'for',
        'dolayısıyla': 'therefore',
        'bu yüzden': 'therefore',
        'bu nedenle': 'therefore',
        'nedeniyle': 'because_of',
        'sebebiyle': 'because_of',
        'sayesinde': 'thanks_to',
    }
    
    # Durum bildirme pattern'leri
    STATE_PATTERNS = [
        # Sıfat + ol
        (r'(\w+)\s+(oldu|olmuş|olacak)', 'become_state'),
        # Sıfat + kal
        (r'(\w+)\s+(kaldı|kalmış|kalacak)', 'remain_state'),
        # Durum fiilleri (genişletilmiş)
        (r'(yoruldu|yorulmuş|yorulacak)', 'state_verb'),
        (r'(üzüldü|üzülmüş|üzülecek)', 'state_verb'),
        (r'(sevindi|sevinmiş|sevinecek)', 'state_verb'),
        (r'(korktu|korkmuş|korkacak)', 'state_verb'),
        (r'(utandı|utanmış|utanacak)', 'state_verb'),
        # KRİTİK: Yaşam döngüsü
        (r'(öldü|ölmüş|ölecek|öldür)', 'critical_state'),
        (r'(doğdu|doğmuş|doğacak)', 'critical_state'),
        (r'(yaralandı|yaralanmış|yaralanacak)', 'critical_state'),
        (r'(hastalandı|hastalanmış|hastalanacak)', 'state_verb'),
        (r'(iyileşti|iyileşmiş|iyileşecek)', 'state_verb'),
    ]
    
    def __init__(self):
        self.compiled_patterns = [
            (re.compile(pattern, re.IGNORECASE), state_type)
            for pattern, state_type in self.STATE_PATTERNS
        ]
        logger.info("RelationExtractor başlatıldı")
    
    def extract_temporal_relation(
        self,
        sentence: str
    ) -> Optional[Tuple[str, str]]:
        """
        Zamansal ilişki bul (precedes, follows)
        
        Args:
            sentence: Cümle
            
        Returns:
            (relation_type, marker) veya None
        """
        sentence_lower = sentence.lower()
        
        for marker, relation in self.TEMPORAL_MARKERS.items():
            if marker in sentence_lower:
                return relation, marker
        
        return None
    
    def extract_causal_relation(
        self,
        sentence: str
    ) -> Optional[Tuple[str, str]]:
        """
        Nedensellik ilişkisi bul (causes, because_of)
        
        Args:
            sentence: Cümle
            
        Returns:
            (relation_type, marker) veya None
        """
        sentence_lower = sentence.lower()
        
        for marker, relation in self.CAUSAL_MARKERS.items():
            if marker in sentence_lower:
                return relation, marker
        
        return None
    
    def extract_state_info(
        self,
        sentence: str
    ) -> Optional[Dict[str, str]]:
        """
        Durum bilgisi çıkar
        
        Args:
            sentence: Cümle
            
        Returns:
            {'state_name': '...', 'type': '...'} veya None
        """
        for pattern, state_type in self.compiled_patterns:
            match = pattern.search(sentence)
            if match:
                if state_type in ['become_state', 'remain_state']:
                    state_name = match.group(1)
                    return {
                        'state_name': state_name,
                        'type': state_type,
                        'verb': match.group(2)
                    }
                elif state_type == 'state_verb':
                    # Durum fiilinden sıfat çıkar
                    verb = match.group(1)
                    state_map = {
                        'yoruldu': 'yorgun',
                        'yorulmuş': 'yorgun',
                        'üzüldü': 'üzgün',
                        'üzülmüş': 'üzgün',
                        'sevindi': 'mutlu',
                        'sevinmiş': 'mutlu',
                        'korktu': 'korkmuş',
                        'korkmuş': 'korkmuş',
                        'utandı': 'utanmış',
                        'utanmış': 'utanmış',
                        'hastalandı': 'hasta',
                        'hastalanmış': 'hasta',
                        'iyileşti': 'sağlıklı',
                        'iyileşmiş': 'sağlıklı',
                    }
                    state_name = state_map.get(verb, verb)
                    return {
                        'state_name': state_name,
                        'type': state_type,
                        'verb': verb,
                        'is_critical': False
                    }
                
                elif state_type == 'critical_state':
                    # Kritik durum fiilleri (ölü, yaralı, vs.)
                    verb = match.group(1)
                    critical_state_map = {
                        'öldü': 'ölü',
                        'ölmüş': 'ölü',
                        'ölecek': 'ölü',  # Gelecekte ölü
                        'öldür': 'ölü',   # Öldürüldü
                        'doğdu': 'canlı',
                        'doğmuş': 'canlı',
                        'yaralandı': 'yaralı',
                        'yaralanmış': 'yaralı',
                    }
                    state_name = critical_state_map.get(verb, verb)
                    return {
                        'state_name': state_name,
                        'type': state_type,
                        'verb': verb,
                        'is_critical': True,  # ÖNEMLİ: Kritik durum
                        'is_permanent': 'ölü' in state_name  # Ölü kalıcı
                    }
        
        return None
    
    def split_by_conjunction(
        self,
        sentence: str
    ) -> List[Tuple[str, Optional[str]]]:
        """
        Cümleyi bağlaçlardan böl
        
        Args:
            sentence: Cümle
            
        Returns:
            [(sub_sentence, conjunction), ...] listesi
        """
        # Basit bağlaç bölme
        conjunctions = ['ve', 'ama', 'fakat', 'ancak', 'sonra', 'çünkü']
        
        result = []
        current = sentence
        
        for conj in conjunctions:
            pattern = f'\\s+{conj}\\s+'
            parts = re.split(pattern, current, maxsplit=1, flags=re.IGNORECASE)
            
            if len(parts) > 1:
                result.append((parts[0].strip(), conj))
                current = parts[1]
            
        # Son parça
        result.append((current.strip(), None))
        
        return result if len(result) > 1 else [(sentence, None)]

