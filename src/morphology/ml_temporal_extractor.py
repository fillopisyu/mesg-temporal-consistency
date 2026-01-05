"""ML-based zaman ifadesi tanıma - BERT-NER ile"""

from typing import List, Dict, Optional, Tuple
from loguru import logger
import re
import os

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logger.warning("transformers kütüphanesi bulunamadı. pip install transformers torch")

try:
    from huggingface_hub import InferenceClient
    HF_INFERENCE_AVAILABLE = True
except ImportError:
    HF_INFERENCE_AVAILABLE = False


class BERTTemporalExtractor:
    """
    BERT-NER ile zaman ifadesi tanıma
    
    Fallback: Regex pattern matching (contextual_mapper.py)
    """
    
    def __init__(
        self, 
        model_name: str = "akdeniz27/bert-base-turkish-cased-ner",
        use_inference_api: bool = False
    ):
        """
        Args:
            model_name: HuggingFace model adı
                - akdeniz27/bert-base-turkish-cased-ner (önerilir, en güncel)
                - savasy/bert-turkish-ner (alternatif)
                - None: BERT kullanma, sadece regex
            use_inference_api: HuggingFace Inference API kullan (HF_TOKEN gerekli)
        """
        self.model_name = model_name
        self.ner_pipeline = None
        self.inference_client = None
        self.use_inference_api = use_inference_api
        self.available = False
        
        # BERT'i devre dışı bırak (regex yeterli + hız avantajı)
        # Aktifleştirmek için: use_bert=True parametresi ekle
        use_bert = os.environ.get("USE_BERT_NER", "false").lower() == "true"
        
        if use_bert:
            if use_inference_api and HF_INFERENCE_AVAILABLE:
                # Inference API kullan (yerel model indirme gerektirmez)
                try:
                    self._load_inference_api()
                    self.available = True
                    logger.info(f"BERT-NER Inference API yüklendi: {model_name}")
                except Exception as e:
                    logger.warning(f"Inference API yüklenemedi: {e}. Regex fallback.")
            elif TRANSFORMERS_AVAILABLE and model_name:
                # Yerel model kullan
                try:
                    self._load_model()
                    self.available = True
                    logger.info(f"BERT-NER modeli yüklendi: {model_name}")
                except Exception as e:
                    logger.debug(f"BERT model yüklenemedi (regex fallback): {e}")
            else:
                logger.debug("BERT-NER devre dışı, regex kullanılacak")
        else:
            logger.debug("BERT-NER devre dışı (regex mode), aktifleştirmek için: USE_BERT_NER=true")
    
    def _load_model(self):
        """BERT-NER modelini yükle (yerel)"""
        logger.info(f"BERT-NER modeli yükleniyor: {self.model_name}")
        
        # NER pipeline
        self.ner_pipeline = pipeline(
            "token-classification",
            model=self.model_name,
            aggregation_strategy="simple",  # Entity'leri birleştir
            device=0 if torch.cuda.is_available() else -1  # GPU varsa kullan
        )
        
        logger.info("BERT-NER modeli yüklendi")
    
    def _load_inference_api(self):
        """HuggingFace Inference API'yi yükle"""
        hf_token = os.environ.get("HF_TOKEN")
        if not hf_token:
            raise ValueError("HF_TOKEN environment variable gerekli")
        
        self.inference_client = InferenceClient(
            provider="hf-inference",
            api_key=hf_token
        )
        logger.info("HuggingFace Inference API hazır")
    
    def is_available(self) -> bool:
        """Model kullanılabilir mi?"""
        return self.available
    
    def extract_temporal_entities(self, text: str) -> List[Dict]:
        """
        Metinden zaman entity'lerini çıkar
        
        Args:
            text: Analiz edilecek metin
            
        Returns:
            [
                {
                    'text': '10 yıl önce',
                    'entity_type': 'TIME',
                    'score': 0.95,
                    'start': 5,
                    'end': 17
                },
                ...
            ]
        """
        if not self.is_available():
            return []
        
        try:
            # Inference API kullanıyorsak
            if self.inference_client:
                result = self.inference_client.token_classification(
                    text,
                    model=self.model_name
                )
                entities = result
            else:
                # Yerel BERT-NER çalıştır
                entities = self.ner_pipeline(text)
            
            # Sadece zaman/tarih entity'leri
            temporal_entities = []
            
            for entity in entities:
                entity_group = entity.get('entity_group', '').upper()
                
                # TIME, DATE, DURATION gibi temporal entity'ler
                if any(keyword in entity_group for keyword in ['TIME', 'DATE', 'TEMPORAL', 'DURATION']):
                    temporal_entities.append({
                        'text': entity.get('word', entity.get('entity', '')),
                        'entity_type': entity_group,
                        'score': entity['score'],
                        'start': entity['start'],
                        'end': entity['end']
                    })
            
            logger.debug(f"BERT-NER buldu: {len(temporal_entities)} temporal entity")
            return temporal_entities
        
        except Exception as e:
            logger.error(f"BERT-NER hatası: {e}")
            return []
    
    def extract_and_normalize(
        self,
        text: str,
        fallback_mapper=None
    ) -> Tuple[List[Dict], Optional[float]]:
        """
        Zaman ifadelerini çıkar ve normalize et
        
        Args:
            text: Metin
            fallback_mapper: ContextualTemporalMapper instance (fallback için)
            
        Returns:
            (entities, best_temporal_offset)
        """
        # BERT-NER ile çıkar
        entities = self.extract_temporal_entities(text)
        
        if not entities and fallback_mapper:
            # Fallback: Regex pattern
            logger.debug("BERT-NER bulamadı, regex fallback kullanılıyor")
            from .contextual_mapper import ContextualTemporalMapper
            
            if isinstance(fallback_mapper, ContextualTemporalMapper):
                fallback_entities = fallback_mapper.extract_time_expressions(text)
                return fallback_entities, None
        
        # En iyi temporal offset'i hesapla
        best_offset = None
        if entities:
            # Entity metinlerini parse et
            for entity in entities:
                offset = self._parse_temporal_text(entity['text'])
                if offset is not None:
                    best_offset = offset
                    entity['temporal_offset'] = offset
        
        return entities, best_offset
    
    def _parse_temporal_text(self, text: str) -> Optional[float]:
        """
        Temporal entity metnini sayısal değere çevir
        
        Args:
            text: "10 yıl önce", "dün", "yarın" gibi
            
        Returns:
            Temporal offset (gün cinsinden)
        """
        text_lower = text.lower()
        
        # Basit pattern'ler (regex fallback gibi)
        patterns = [
            (r'(\d+)\s*yıl\s+önce', lambda m: -int(m.group(1)) * 365),
            (r'(\d+)\s*ay\s+önce', lambda m: -int(m.group(1)) * 30),
            (r'(\d+)\s*hafta\s+önce', lambda m: -int(m.group(1)) * 7),
            (r'(\d+)\s*gün\s+önce', lambda m: -int(m.group(1))),
            (r'dün', -1),
            (r'bugün', 0),
            (r'yarın', 1),
        ]
        
        for pattern, value_fn in patterns:
            match = re.search(pattern, text_lower)
            if match:
                if callable(value_fn):
                    return value_fn(match)
                return value_fn
        
        return None


class HybridTemporalExtractor:
    """
    Hybrid zaman ifadesi çıkarıcı
    
    Stratejisi:
    1. Önce BERT-NER dene (ML-based)
    2. Bulamazsa Regex pattern (rule-based)
    3. İkisini de birleştir (ensemble)
    """
    
    def __init__(self):
        self.bert_extractor = BERTTemporalExtractor()
        
        # Fallback
        from .contextual_mapper import ContextualTemporalMapper
        self.regex_extractor = ContextualTemporalMapper()
        
        self.mode = 'bert' if self.bert_extractor.is_available() else 'regex'
        
        logger.info(f"HybridTemporalExtractor başlatıldı (mode={self.mode})")
    
    def extract(self, text: str) -> Tuple[List, Optional[float]]:
        """
        Hybrid extraction
        
        Returns:
            (time_expressions, best_temporal_offset)
        """
        bert_entities = []
        regex_entities = []
        
        # BERT-NER
        if self.bert_extractor.is_available():
            bert_entities, bert_offset = self.bert_extractor.extract_and_normalize(text)
        
        # Regex (her zaman çalıştır, ensemble için)
        regex_entities = self.regex_extractor.extract_time_expressions(text)
        
        # Ensemble: Her ikisini de birleştir
        all_entities = []
        
        # BERT entity'leri ekle
        for entity in bert_entities:
            all_entities.append({
                'text': entity['text'],
                'temporal_offset': entity.get('temporal_offset'),
                'source': 'bert',
                'confidence': entity['score']
            })
        
        # Regex entity'leri ekle (çakışmayanlar)
        for entity in regex_entities:
            # Çakışma kontrolü
            overlaps = any(
                self._overlaps(entity, bert_entity)
                for bert_entity in bert_entities
            )
            
            if not overlaps:
                all_entities.append({
                    'text': entity.text,
                    'temporal_offset': entity.temporal_offset,
                    'source': 'regex',
                    'confidence': 0.9  # Regex high confidence
                })
        
        # En iyi temporal offset (en yüksek confidence)
        best_offset = None
        if all_entities:
            best_entity = max(all_entities, key=lambda e: e['confidence'])
            best_offset = best_entity.get('temporal_offset')
        
        logger.debug(
            f"Hybrid extraction: {len(bert_entities)} BERT + "
            f"{len(regex_entities)} regex = {len(all_entities)} toplam"
        )
        
        return all_entities, best_offset
    
    def _overlaps(self, entity1, entity2) -> bool:
        """İki entity çakışıyor mu?"""
        # Basit string overlap kontrolü
        text1 = entity1.text if hasattr(entity1, 'text') else entity1.get('text', '')
        text2 = entity2.get('text', '')
        
        return text1.lower() in text2.lower() or text2.lower() in text1.lower()
    
    def adjust_temporal_value(
        self,
        base_temporal_value: float,
        sentence: str
    ) -> Tuple[float, Optional[Dict]]:
        """
        Wrapper for contextual_mapper.adjust_temporal_value
        
        Hybrid extraction kullanır
        """
        entities, best_offset = self.extract(sentence)
        
        if best_offset is not None:
            # ML/Regex'ten gelen değer
            adjusted = best_offset
            best_entity = max(entities, key=lambda e: e['confidence']) if entities else None
        else:
            # Fallback: base değer
            adjusted = base_temporal_value
            best_entity = None
        
        return adjusted, best_entity


# Global instance
_hybrid_extractor = None


def get_hybrid_extractor() -> HybridTemporalExtractor:
    """Global hybrid extractor instance"""
    global _hybrid_extractor
    if _hybrid_extractor is None:
        _hybrid_extractor = HybridTemporalExtractor()
    return _hybrid_extractor










