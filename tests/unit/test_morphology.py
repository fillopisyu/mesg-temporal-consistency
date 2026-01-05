"""Morfolojik analiz modülü için unit testler"""

import pytest
from src.morphology import MorphologyAnalyzer, TemporalMapper
from src.morphology.models import TenseType, AspectType, MoodType


class TestMorphologyAnalyzer:
    """MorphologyAnalyzer test suite"""
    
    @pytest.fixture
    def analyzer(self):
        """Test için analyzer instance"""
        return MorphologyAnalyzer(use_cache=False)  # Test için cache kapalı
    
    def test_analyze_past_definite(self, analyzer):
        """Görülen geçmiş zaman testi: -DI"""
        word = "koştu"
        results = analyzer.analyze_word(word)
        
        assert len(results) > 0
        token = results[0]
        
        assert token.word == word
        assert token.pos == "VERB"
        assert token.tense in [TenseType.PAST_DEFINITE, TenseType.UNKNOWN]
        assert token.temporal_value is not None
        assert token.temporal_value < 0  # Geçmiş
    
    def test_analyze_past_narrative(self, analyzer):
        """Duyulan geçmiş zaman testi: -MIŞ"""
        word = "koşmuş"
        results = analyzer.analyze_word(word)
        
        assert len(results) > 0
        token = results[0]
        
        assert token.pos == "VERB"
        # Pattern matcher veya Zeyrek bunu bulmalı
        assert token.tense in [TenseType.PAST_NARRATIVE, TenseType.UNKNOWN]
    
    def test_analyze_present_progressive(self, analyzer):
        """Şimdiki zaman testi: -IYOR"""
        word = "koşuyor"
        results = analyzer.analyze_word(word)
        
        assert len(results) > 0
        token = results[0]
        
        assert token.pos == "VERB"
        assert token.tense in [TenseType.PROGRESSIVE, TenseType.PRESENT, TenseType.UNKNOWN]
        if token.temporal_value is not None:
            assert token.temporal_value == 0  # Şimdiki zaman
    
    def test_analyze_future(self, analyzer):
        """Gelecek zaman testi: -ECEK"""
        word = "koşacak"
        results = analyzer.analyze_word(word)
        
        assert len(results) > 0
        token = results[0]
        
        assert token.pos == "VERB"
        assert token.tense in [TenseType.FUTURE, TenseType.UNKNOWN]
        if token.temporal_value is not None:
            assert token.temporal_value > 0  # Gelecek
    
    def test_analyze_sentence(self, analyzer):
        """Cümle analizi testi"""
        sentence = "Ali koştu ve yoruldu."
        analysis = analyzer.analyze_sentence(sentence)
        
        assert analysis.raw_text == sentence
        assert len(analysis.tokens) > 0
        
        # En az 2 fiil olmalı (koştu, yoruldu)
        verbs = analysis.get_verbs()
        assert len(verbs) >= 2
    
    def test_temporal_sequence(self, analyzer):
        """Zamansal sıralama testi"""
        sentence = "Ali koşacak çünkü dün yürümüştü."
        analysis = analyzer.analyze_sentence(sentence)
        
        sequence = analysis.get_temporal_sequence()
        
        # Zamansal değerler küçükten büyüğe sıralı olmalı
        if len(sequence) > 1:
            temporal_values = [v.temporal_value for v in sequence]
            assert temporal_values == sorted(temporal_values)


class TestTemporalMapper:
    """TemporalMapper test suite"""
    
    def test_past_definite_value(self):
        """Görülen geçmiş zaman değeri"""
        value = TemporalMapper.get_discrete_temporal_value(TenseType.PAST_DEFINITE)
        assert value == -1
    
    def test_past_narrative_value(self):
        """Duyulan geçmiş zaman değeri"""
        value = TemporalMapper.get_discrete_temporal_value(TenseType.PAST_NARRATIVE)
        assert value == -2
    
    def test_present_value(self):
        """Şimdiki zaman değeri"""
        value = TemporalMapper.get_discrete_temporal_value(TenseType.PRESENT)
        assert value == 0
    
    def test_future_value(self):
        """Gelecek zaman değeri"""
        value = TemporalMapper.get_discrete_temporal_value(TenseType.FUTURE)
        assert value == 1
    
    def test_stative_verb_detection(self):
        """Durum fiili tespiti"""
        assert TemporalMapper.is_stative_verb("ol") == True
        assert TemporalMapper.is_stative_verb("sev") == True
        assert TemporalMapper.is_stative_verb("koş") == False
        assert TemporalMapper.is_stative_verb("yürü") == False
    
    def test_duration_estimation(self):
        """Süre tahmini"""
        # Anlık eylem
        duration = TemporalMapper.estimate_duration("bak", TenseType.PAST_DEFINITE)
        assert duration is not None
        assert duration < 1.0  # 1 saatten az
        
        # Uzun eylem
        duration = TemporalMapper.estimate_duration("uyu", TenseType.PAST_DEFINITE)
        assert duration is not None
        assert duration > 4.0  # 4 saatten fazla
    
    def test_timeline_labels(self):
        """Zaman çizelgesi etiketleri"""
        assert "Geçmiş" in TemporalMapper.get_timeline_label(-2)
        assert "Şimdiki" in TemporalMapper.get_timeline_label(0)
        assert "Gelecek" in TemporalMapper.get_timeline_label(1)


class TestCache:
    """Cache sistemi testleri"""
    
    def test_cache_hit(self):
        """Cache hit testi"""
        analyzer = MorphologyAnalyzer(use_cache=True, cache_size=100)
        
        word = "koştu"
        
        # İlk analiz
        result1 = analyzer.analyze_word(word)
        stats1 = analyzer.get_cache_stats()
        
        # İkinci analiz (cache'den)
        result2 = analyzer.analyze_word(word)
        stats2 = analyzer.get_cache_stats()
        
        assert result1[0].word == result2[0].word
        assert stats2['hits'] > stats1['hits']  # Cache hit arttı
    
    def test_cache_size_limit(self):
        """Cache boyut limiti testi"""
        cache_size = 10
        analyzer = MorphologyAnalyzer(use_cache=True, cache_size=cache_size)
        
        # Cache'i doldur
        for i in range(cache_size + 5):
            analyzer.analyze_word(f"test{i}")
        
        stats = analyzer.get_cache_stats()
        assert stats['size'] <= cache_size


if __name__ == "__main__":
    pytest.main([__file__, "-v"])










