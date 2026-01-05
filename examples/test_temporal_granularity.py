"""Test: Temporal Granülarite İyileştirmesi - Belge Bölüm 7.1 Doğrulaması"""

import sys
sys.path.append('.')

from src.morphology.contextual_mapper import ContextualTemporalMapper
from src.utils import setup_logging

setup_logging(level="INFO")

def test_granularity():
    """Zamansal granülarite testleri"""
    
    mapper = ContextualTemporalMapper()
    
    print("=" * 80)
    print(" TEMPORAL GRANÜLARİTE TESTİ (Belge Bölüm 7.1)")
    print("=" * 80)
    print()
    
    test_cases = [
        # Sorun: "10 yıl önce" ve "dün" aynı değere map'leniyordu
        ("Ali 10 yıl önce İstanbul'a geldi", -3650),  # 10 * 365
        ("Ali dün parkta koştu", -1),
        ("Ali bugün evde", 0),
        ("Ali yarın okula gidecek", 1),
        
        # Yeni: Dakika/saat seviyesi
        ("Ali 30 dakika önce geldi", -30/1440),  # ~0.02 gün
        ("Ali 2 saat önce yemek yedi", -2/24),  # ~0.08 gün
        
        # Yeni: Doğal konuşma
        ("Ali demin kapıyı çaldı", -0.01),  # ~15 dakika
        ("Ali birazdan gelecek", 0.02),  # ~30 dakika
        
        # Uzun dönem
        ("Ali çocukken burada yaşadı", -7300),  # ~20 yıl
        ("Ali eskiden burada çalışırdı", -1825),  # ~5 yıl
    ]
    
    print("TEST SONUÇLARI:\n")
    
    success = 0
    total = len(test_cases)
    
    for text, expected_value in test_cases:
        expressions = mapper.extract_time_expressions(text)
        
        if expressions:
            found_value = expressions[0].temporal_offset
            match = abs(found_value - expected_value) < 0.01  # Tolerans
            
            status = "✅ BAŞARILI" if match else "❌ HATALI"
            print(f"{status}: \"{text}\"")
            print(f"   Beklenen: {expected_value:.4f} gün")
            print(f"   Bulunan:  {found_value:.4f} gün")
            
            if expressions[0].expression_type:
                print(f"   Tip: {expressions[0].expression_type}")
            print()
            
            if match:
                success += 1
        else:
            print(f"❌ HATALI: \"{text}\"")
            print(f"   Zaman ifadesi tespit EDİLEMEDİ!")
            print()
    
    print("=" * 80)
    print(f"SONUÇ: {success}/{total} test başarılı (%{success/total*100:.1f})")
    print("=" * 80)
    
    # Detaylı örnek
    print("\nDETAYLI ÖRNEK:")
    print("-" * 80)
    
    example = "Ali 10 yıl önce İstanbul'a geldi. Dün Ankara'ya gitti."
    expressions = mapper.extract_time_expressions(example)
    
    print(f"Cümle: {example}")
    print(f"\nBulunan {len(expressions)} zaman ifadesi:")
    for i, expr in enumerate(expressions, 1):
        print(f"  {i}. '{expr.text}' → {expr.temporal_offset:.2f} gün ({expr.expression_type})")

if __name__ == "__main__":
    test_granularity()
