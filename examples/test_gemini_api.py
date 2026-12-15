"""
Gemini API Test - TurkTemp Evaluation
Test script for temporal consistency detection
"""

import os

import google.generativeai as genai
from dotenv import load_dotenv
import json

# Configure API
load_dotenv()  # GEMINI_API_KEY .env dosyasından okunur
genai.configure(api_key=os.environ["GEMINI_API_KEY"])

def evaluate_with_gemini(text, model_name="gemini-2.5-flash"):
    """
    Evaluate temporal consistency with Gemini
    
    Args:
        text: Turkish text to evaluate
        model_name: Gemini model
    
    Returns:
        CONSISTENT / INCONSISTENT / AMBIGUOUS
    """
    prompt = f"""Metin: "{text}"

Görev: Bu metindeki cümlelerin zamansal sıralamada mantıksal bir çelişki içerip içermediğini belirle.

Kurallar:
- Ölü bir varlık eylem yapamaz (INCONSISTENT)
- Özne belirsizse AMBIGUOUS
- Zamansal sıralama tutarlıysa CONSISTENT

Sadece bu 3 kelimeden birini yaz: CONSISTENT, INCONSISTENT, AMBIGUOUS

Cevap:"""
    
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0,
                top_p=1,
                top_k=1,
            )
        )
        
        prediction = response.text.strip()
        
        # Clean up response (sometimes adds extra text)
        for label in ["CONSISTENT", "INCONSISTENT", "AMBIGUOUS"]:
            if label in prediction.upper():
                return label
        
        return prediction
        
    except Exception as e:
        print(f"Error: {e}")
        return "ERROR"


def test_examples():
    """Test Gemini on sample cases"""
    
    test_cases = [
        {
            "id": "PRODROP_001",
            "text": "Ali parkta koştu. Sonra dinlendi.",
            "expected": "CONSISTENT",
            "phenomenon": "Pro-drop resolution"
        },
        {
            "id": "STATE_001",
            "text": "Ali öldü. Sonra camları sildi.",
            "expected": "INCONSISTENT",
            "phenomenon": "State persistence"
        },
        {
            "id": "PRODROP_002",
            "text": "Ali ve Ayşe geldi. Gitti.",
            "expected": "AMBIGUOUS",
            "phenomenon": "Pro-drop multi-entity"
        },
        {
            "id": "EVID_001",
            "text": "Ali gelmiş. Ayşe de gelmiş.",
            "expected": "CONSISTENT",
            "phenomenon": "Evidential tense"
        },
        {
            "id": "EVID_002",
            "text": "Ali dün geldi. Bugün Ayşe'yi görmüş.",
            "expected": "AMBIGUOUS",
            "phenomenon": "Evidential mixing"
        },
        {
            "id": "STATE_002",
            "text": "Ali uyudu. Sonra kahvaltı yaptı.",
            "expected": "CONSISTENT",
            "phenomenon": "Temporary state"
        }
    ]
    
    print("=" * 70)
    print("GEMINI 1.5 PRO - TEMPORAL CONSISTENCY TEST")
    print("=" * 70)
    
    correct_pro = 0
    correct_flash = 0
    total = len(test_cases)
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n[{i}/{total}] {case['id']} - {case['phenomenon']}")
        print(f"Metin: \"{case['text']}\"")
        print(f"Beklenen: {case['expected']}")
        
        # Test with Gemini 1.5 Pro
        pred_pro = evaluate_with_gemini(case['text'], "gemini-1.5-pro")
        is_correct_pro = pred_pro == case['expected']
        correct_pro += is_correct_pro
        
        print(f"Gemini Pro:   {pred_pro} {'✅' if is_correct_pro else '❌'}")
        
        # Test with Gemini 1.5 Flash (faster)
        pred_flash = evaluate_with_gemini(case['text'], "gemini-1.5-flash")
        is_correct_flash = pred_flash == case['expected']
        correct_flash += is_correct_flash
        
        print(f"Gemini Flash: {pred_flash} {'✅' if is_correct_flash else '❌'}")
    
    print("\n" + "=" * 70)
    print("SONUÇLAR:")
    print(f"Gemini 1.5 Pro:   {correct_pro}/{total} doğru ({correct_pro/total*100:.1f}%)")
    print(f"Gemini 1.5 Flash: {correct_flash}/{total} doğru ({correct_flash/total*100:.1f}%)")
    print("=" * 70)
    
    # Save results
    results = {
        "model": "gemini-1.5-pro",
        "total": total,
        "correct_pro": correct_pro,
        "correct_flash": correct_flash,
        "accuracy_pro": correct_pro / total,
        "accuracy_flash": correct_flash / total,
        "test_cases": test_cases
    }
    
    with open("results/gemini_test_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("\nSonuçlar kaydedildi: results/gemini_test_results.json")


if __name__ == "__main__":
    print("\n🚀 Gemini API bağlantısı test ediliyor...\n")
    
    # List available models first
    print("Mevcut modeller:")
    try:
        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"  - {model.name}")
        print()
    except Exception as e:
        print(f"Model listesi alınamadı: {e}\n")
    
    # Quick API test with correct model name
    test_text = "Ali öldü. Sonra koştu."
    
    # Try best available models (from newest to stable)
    model_names = [
        "models/gemini-2.5-pro",           # En güçlü
        "models/gemini-2.5-flash",         # Hızlı + güçlü
        "models/gemini-pro-latest",        # Stable
        "models/gemini-flash-latest"       # Stable + hızlı
    ]
    
    result = None
    working_model = None
    
    for model_name in model_names:
        print(f"Deneniyor: {model_name}...", end=" ")
        try:
            result = evaluate_with_gemini(test_text, model_name)
            if result != "ERROR":
                print(f"✅ ÇALIŞIYOR - Sonuç: {result}")
                working_model = model_name
                break
        except Exception as e:
            print(f"❌ {str(e)[:50]}")
    
    if working_model:
        print(f"\n✅ API çalışıyor! Model: {working_model}")
        print(f"Test sonucu: '{test_text}' → {result}")
        
        if result == "INCONSISTENT":
            print("✅ Doğru cevap! (Ölü biri koşamaz)\n")
        else:
            print(f"⚠️ Yanlış cevap (beklenen: INCONSISTENT, alınan: {result})")
            print("Prompt optimizasyonu gerekebilir, yine de devam edelim...\n")
        
        print("=" * 70)
        input("Devam etmek için ENTER'a bas...")
        
        # Update test_examples to use working model
        test_cases = [
            {
                "id": "PRODROP_001",
                "text": "Ali parkta koştu. Sonra dinlendi.",
                "expected": "CONSISTENT",
                "phenomenon": "Pro-drop resolution"
            },
            {
                "id": "STATE_001",
                "text": "Ali öldü. Sonra camları sildi.",
                "expected": "INCONSISTENT",
                "phenomenon": "State persistence"
            },
            {
                "id": "PRODROP_002",
                "text": "Ali ve Ayşe geldi. Gitti.",
                "expected": "AMBIGUOUS",
                "phenomenon": "Pro-drop multi-entity"
            },
            {
                "id": "EVID_001",
                "text": "Ali gelmiş. Ayşe de gelmiş.",
                "expected": "CONSISTENT",
                "phenomenon": "Evidential tense"
            },
            {
                "id": "EVID_002",
                "text": "Ali dün geldi. Bugün Ayşe'yi görmüş.",
                "expected": "AMBIGUOUS",
                "phenomenon": "Evidential mixing"
            },
            {
                "id": "STATE_002",
                "text": "Ali uyudu. Sonra kahvaltı yaptı.",
                "expected": "CONSISTENT",
                "phenomenon": "Temporary state"
            }
        ]
        
        print("=" * 70)
        print(f"GEMINI TEST - Model: {working_model}")
        print("=" * 70)
        
        correct = 0
        total = len(test_cases)
        
        for i, case in enumerate(test_cases, 1):
            print(f"\n[{i}/{total}] {case['id']} - {case['phenomenon']}")
            print(f"Metin: \"{case['text']}\"")
            print(f"Beklenen: {case['expected']}")
            
            pred = evaluate_with_gemini(case['text'], working_model)
            is_correct = pred == case['expected']
            correct += is_correct
            
            print(f"Gemini:   {pred} {'✅' if is_correct else '❌'}")
        
        print("\n" + "=" * 70)
        print(f"SONUÇ: {correct}/{total} doğru ({correct/total*100:.1f}%)")
        print("=" * 70)
        
    else:
        print("\n⚠️ API çalışmıyor veya beklenmeyen sonuç.")
        print(f"Lütfen model adlarını kontrol et: https://ai.google.dev/models/gemini")
