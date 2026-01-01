"""
Semantic Similarity-based Temporal Detection
Örnek tabanlı temporal expression matching
"""

from typing import List, Dict, Optional, Tuple
from loguru import logger

try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity
    DEPENDENCIES_AVAILABLE = True
except ImportError:
    DEPENDENCIES_AVAILABLE = False
    logger.warning("sentence-transformers veya sklearn eksik. pip install sentence-transformers")


# Temporal Expression Örnekleri (embedded)
TEMPORAL_EXAMPLES = {
    "simple": [
        {"text": "dün", "offset": -1},
        {"text": "bugün", "offset": 0},
        {"text": "yarın", "offset": 1},
        {"text": "evvelsi gün", "offset": -2},
        {"text": "öbür gün", "offset": 2}
    ],
    "relative": [
        {"text": "geçen hafta", "offset": -7},
        {"text": "geçen ay", "offset": -30},
        {"text": "gelecek hafta", "offset": 7},
        {"text": "gelecek ay", "offset": 30},
        {"text": "önümüzdeki hafta", "offset": 7}
    ],
    "complex": [
        {"text": "3 gün önce", "offset": -3},
        {"text": "5 gün sonra", "offset": 5},
        {"text": "2 hafta önce", "offset": -14},
        {"text": "10 yıl önce", "offset": -3650},
        {"text": "bundan 3 gün evvel", "offset": -3}
    ],
    "fuzzy": [
        {"text": "az önce", "offset": -0.01},
        {"text": "birazdan", "offset": 0.01"},
        {"text": "yakında", "offset": 7},
        {"text": "eskiden", "offset": -3650},
        {"text": "çocukken", "offset": -7300}
    ]
}


class SemanticTemporalDetector:
    """
    Semantic similarity ile temporal expression detection
    
    Bilinmeyen temporal expression'ları bilinen örneklere benzerliğine göre
    sınıflandırır.
    """
    
    def __init__(self, model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
        """
        Args:
            model_name: SentenceTransformer model adı
        """
        self.model_name = model_name
        self.model = None
        self.examples = []
        self.example_embeddings = None
        self.available = False
        
        if DEPENDENCIES_AVAILABLE:
            try:
                self._load_model()
                self.available = True
            except Exception as e:
                logger.error(f"Semantic model yüklenemedi: {e}")
        else:
            logger.warning("Semantic Temporal Detector kullanılamıyor (dependencies eksik)")
    
    def _load_model(self):
        """Model ve örnek veritabanını yükle"""
        logger.info(f"Semantic model yükleniyor: {self.model_name}")
        
        # Model yükle
        self.model = SentenceTransformer(self.model_name)
        
        # Örnekleri düzleştir
        for category, examples in TEMPORAL_EXAMPLES.items():
            for example in examples:
                self.examples.append({
                    **example,
                    'category': category
                })
        
        # Embedding'leri hesapla
        example_texts = [e['text'] for e in self.examples]
        self.example_embeddings = self.model.encode(example_texts, show_progress_bar=False)
        
        logger.info(f"Semantic model yüklendi: {len(self.examples)} örnek")
    
    def is_available(self) -> bool:
        """Model kullanılabilir mi?"""
        return self.available
    
    def detect_temporal_expression(
        self, 
        text: str, 
        threshold: float = 0.7
    ) -> Optional[Dict]:
        """
        Semantic similarity ile temporal expression bulma
        
        Args:
            text: Analiz edilecek metin
            threshold: Benzerlik eşiği (0-1)
            
        Returns:
            {
                'text': '...',
                'matched_example': '...',
                'offset': float,
                'confidence': float,
                'method': 'semantic_similarity'
            } veya None
        """
        if not self.is_available():
            return None
        
        try:
            # Metin embedding'i
            text_embedding = self.model.encode([text], show_progress_bar=False)
            
            # Benzerlik hesapla
            similarities = cosine_similarity(text_embedding, self.example_embeddings)[0]
            
            # En benzer örnek
            best_idx = np.argmax(similarities)
            best_score = similarities[best_idx]
            
            if best_score >= threshold:
                match = self.examples[best_idx]
                result = {
                    'text': text,
                    'matched_example': match['text'],
                    'offset': match['offset'],
                    'confidence': float(best_score),
                    'method': 'semantic_similarity',
                    'category': match.get('category', 'unknown')
                }
                
                logger.debug(
                    f"Semantic match: '{text}' → '{match['text']}' "
                    f"(sim={best_score:.2f}, offset={match['offset']})"
                )
                
                return result
            else:
                logger.debug(f"Semantic benzerlik düşük: {best_score:.2f} < {threshold}")
                return None
        
        except Exception as e:
            logger.error(f"Semantic detection hatası: {e}")
            return None
    
    def get_examples_by_category(self, category: str) -> List[Dict]:
        """Kategoriye göre örnekleri getir"""
        return [e for e in self.examples if e.get('category') == category]


# Global instance
_semantic_detector = None


def get_semantic_detector() -> SemanticTemporalDetector:
    """Global semantic detector instance"""
    global _semantic_detector
    if _semantic_detector is None:
        _semantic_detector = SemanticTemporalDetector()
    return _semantic_detector


# Convenience function
def detect_with_semantic(text: str, threshold: float = 0.7) -> Optional[Dict]:
    """
    Convenience function - Semantic similarity ile temporal detection
    
    Args:
        text: Analiz edilecek ifade
        threshold: Benzerlik eşiği
        
    Returns:
        Detection sonucu veya None
    """
    detector = get_semantic_detector()
    return detector.detect_temporal_expression(text, threshold)
