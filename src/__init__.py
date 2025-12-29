"""
MESG - Morfoloji Destekli Olay-Durum Grafiği
Türkçe LLM'ler için Zamansal Tutarlılık Sistemi
"""

__version__ = "0.1.0"
__author__ = "MESG Research Team"

from .morphology import MorphologyAnalyzer
from .graph import MESGraph, EventNode, StateNode, EntityNode
from .constraints import ConstraintSolver
# from .llm import LLMInterface, EventExtractor  # TODO: Henüz yazılmadı
from .utils import load_config, setup_logging

__all__ = [
    "MorphologyAnalyzer",
    "MESGraph",
    "EventNode",
    "StateNode",
    "EntityNode",
    "ConstraintSolver",
    # "LLMInterface",  # TODO
    # "EventExtractor",  # TODO
    "load_config",
    "setup_logging",
]

