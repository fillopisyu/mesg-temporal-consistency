"""Ana kısıt çözücü - Tüm kuralları uygular"""

from dataclasses import dataclass
from typing import List, Dict, Optional
from loguru import logger

from ..graph.graph_builder import MESGraph
from .rules import RuleEngine, RulePriority


@dataclass
class ConstraintViolation:
    """Kısıt ihlali"""
    
    rule_id: str
    rule_name: str
    severity: str  # 'critical', 'high', 'medium', 'low'
    message: str
    entity: Optional[str] = None
    timestamp: Optional[float] = None
    details: Dict = None
    
    def __post_init__(self):
        if self.details is None:
            self.details = {}
    
    def to_dict(self) -> Dict:
        return {
            'rule_id': self.rule_id,
            'rule_name': self.rule_name,
            'severity': self.severity,
            'message': self.message,
            'entity': self.entity,
            'timestamp': self.timestamp,
            'details': self.details
        }


class ConstraintSolver:
    """
    Kısıt çözücü - Graf'taki mantıksal ihlalleri tespit eder
    
    Modlar:
    - strict: İhlal bulunca hemen dur
    - permissive: Tüm ihlalleri topla, devam et
    - fix: İhlalleri otomatik düzelt (gelecek)
    """
    
    def __init__(
        self,
        mode: str = 'permissive',
        enable_all_rules: bool = True
    ):
        """
        Args:
            mode: 'strict', 'permissive', 'fix'
            enable_all_rules: Tüm kuralları aktif et mi?
        """
        self.mode = mode
        self.rule_engine = RuleEngine()
        
        if not enable_all_rules:
            # Sadece kritik kuralları aktif tut
            for rule in self.rule_engine.rules.values():
                if rule.priority not in [RulePriority.CRITICAL, RulePriority.HIGH]:
                    rule.enabled = False
        
        logger.info(f"ConstraintSolver başlatıldı (mode={mode})")
    
    def check_graph(
        self,
        graph: MESGraph,
        context: Optional[Dict] = None
    ) -> List[ConstraintViolation]:
        """
        Graf'ı tüm kurallara göre kontrol et
        
        Args:
            graph: MESG grafiği
            context: Ekstra bağlam bilgisi
            
        Returns:
            İhlal listesi
        """
        if context is None:
            context = {}
        
        violations = []
        
        # Her kuralı uygula
        for rule in self.rule_engine.rules.values():
            if not rule.enabled:
                continue
            
            try:
                # Kuralı çalıştır
                rule_violations = rule.check_function(graph, context)
                
                # Violation'ları dönüştür
                for v in rule_violations:
                    violation = ConstraintViolation(
                        rule_id=v.get('rule_id', rule.id),
                        rule_name=rule.name,
                        severity=v.get('severity', 'medium'),
                        message=v.get('message', 'Kural ihlali'),
                        entity=v.get('entity'),
                        timestamp=v.get('timestamp'),
                        details=v
                    )
                    violations.append(violation)
                    
                    # Strict mode: İlk ihlalde dur
                    if self.mode == 'strict' and violation.severity == 'critical':
                        logger.error(f"CRITICAL VIOLATION: {violation.message}")
                        return violations
            
            except Exception as e:
                logger.error(f"Kural kontrolü hatası ({rule.id}): {e}")
        
        logger.info(f"Kısıt kontrolü tamamlandı: {len(violations)} ihlal")
        return violations
    
    def get_summary(self, violations: List[ConstraintViolation]) -> Dict:
        """
        İhlal özeti
        
        Returns:
            {
                'total': 10,
                'by_severity': {'critical': 2, 'high': 3, ...},
                'by_rule': {...},
                'by_entity': {...}
            }
        """
        if not violations:
            return {
                'total': 0,
                'by_severity': {},
                'by_rule': {},
                'by_entity': {},
                'is_valid': True
            }
        
        summary = {
            'total': len(violations),
            'by_severity': {},
            'by_rule': {},
            'by_entity': {},
            'is_valid': False
        }
        
        for v in violations:
            # Severity
            summary['by_severity'][v.severity] = summary['by_severity'].get(v.severity, 0) + 1
            
            # Rule
            summary['by_rule'][v.rule_id] = summary['by_rule'].get(v.rule_id, 0) + 1
            
            # Entity
            if v.entity:
                summary['by_entity'][v.entity] = summary['by_entity'].get(v.entity, 0) + 1
        
        return summary
    
    def format_report(self, violations: List[ConstraintViolation]) -> str:
        """
        İhlal raporunu formatla (insan okunabilir)
        
        Returns:
            Metin formatında rapor
        """
        if not violations:
            return "✅ Kısıt ihlali bulunamadı. Graf tutarlı."
        
        summary = self.get_summary(violations)
        
        lines = []
        lines.append("=" * 80)
        lines.append(" KISIT İHLAL RAPORU")
        lines.append("=" * 80)
        lines.append(f"\nToplam İhlal: {summary['total']}")
        lines.append(f"\nŞiddet Dağılımı:")
        for severity, count in sorted(summary['by_severity'].items()):
            icon = "🔴" if severity == 'critical' else "🟠" if severity == 'high' else "🟡"
            lines.append(f"  {icon} {severity.upper()}: {count}")
        
        lines.append(f"\n{'─' * 80}\n")
        lines.append("DETAYLAR:\n")
        
        # Severity'e göre sırala
        sorted_violations = sorted(violations, key=lambda v: (
            0 if v.severity == 'critical' else 1 if v.severity == 'high' else 2,
            v.rule_id
        ))
        
        for i, v in enumerate(sorted_violations, 1):
            icon = "🔴" if v.severity == 'critical' else "🟠" if v.severity == 'high' else "🟡"
            lines.append(f"{i}. {icon} [{v.rule_id}] {v.rule_name}")
            lines.append(f"   {v.message}")
            
            if v.entity:
                lines.append(f"   Varlık: {v.entity}")
            if v.timestamp is not None:
                lines.append(f"   Zaman: t={v.timestamp}")
            
            lines.append("")
        
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def enable_rule(self, rule_id: str):
        """Kuralı aktif et"""
        rule = self.rule_engine.get_rule(rule_id)
        if rule:
            rule.enabled = True
            logger.info(f"Kural aktif edildi: {rule_id}")
    
    def disable_rule(self, rule_id: str):
        """Kuralı deaktif et"""
        rule = self.rule_engine.get_rule(rule_id)
        if rule:
            rule.enabled = False
            logger.info(f"Kural deaktif edildi: {rule_id}")
    
    def get_enabled_rules(self) -> List[str]:
        """Aktif kuralların listesi"""
        return [
            rule.id for rule in self.rule_engine.rules.values()
            if rule.enabled
        ]










