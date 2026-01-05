"""Morfolojik Analiz Modülü - Türkçe fiil çekimi ve ek ayrıştırma"""

from .analyzer import MorphologyAnalyzer
from .temporal_mapper import TemporalMapper
from .models import MorphToken, TenseType, AspectType

__all__ = [
    "MorphologyAnalyzer",
    "TemporalMapper",
    "MorphToken",
    "TenseType",
    "AspectType",
]










