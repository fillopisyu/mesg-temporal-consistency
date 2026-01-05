"""
MESG SİSTEM HARİTASI VE İYİLEŞTİRME PLANI
==========================================

Bu doküman sistemin tüm modüllerini, kullandıkları teknolojileri,
mevcut durumlarını ve iyileştirme önerilerini detaylandırır.
"""

# ============================================================================
# SİSTEM HARİTASI
# ============================================================================

SYSTEM_MAP = """
╔══════════════════════════════════════════════════════════════════════════════╗
║                            MESG SİSTEM HARİTASI                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │                         GİRİŞ (TEXT)                                │    ║
║  │              "Ali doğdu. Sonra konuştu."                            │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║  ║          MODÜL 1: MORFOLOJİK ANALİZ (src/morphology/)             ║       ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  analyzer.py - Ana Morfoloji Sınıfı                                 │    ║
║  │  ├── zeyrek_backend.py  [Zeyrek]     → Kök/Ek analizi              │    ║
║  │  ├── patterns.py        [Regex]      → Fallback pattern matching   │    ║
║  │  ├── cache.py           [Dict]       → Sonuç önbellekleme          │    ║
║  │  ├── temporal_mapper.py [Regex]      → Zaman ifadesi → interval    │    ║
║  │  └── ml_temporal_extractor.py [BERT-NER, Kapalı]                   │    ║
║  │                                                                     │    ║
║  │  TEKNOLOJİLER: Zeyrek (Türkçe), Regex, (BERT-NER opsiyonel)        │    ║
║  │  DURUM: ✅ Çalışıyor, ⚠️ BERT kapalı                                │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║  ║         MODÜL 2: DEPENDENCY PARSING (src/graph/)                  ║       ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  stanza_parser.py - Stanford NLP Dependency Parser                  │    ║
║  │  ├── ParsedSentence     → nsubj, obj, root tespiti                 │    ║
║  │  ├── DependencyToken    → UPOS, deprel, feats                      │    ║
║  │  └── PRO-DROP tracking  → Önceki özne takibi                       │    ║
║  │                                                                     │    ║
║  │  TEKNOLOJİLER: Stanza (Stanford NLP), Turkish UD treebank          │    ║
║  │  DURUM: ✅ Çalışıyor                                                │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║  ║       MODÜL 3: COREFERENCE RESOLUTION (src/graph/)                ║       ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  coreference_resolver.py - Temel Zamir Çözümleme                    │    ║
║  │  ├── Pronoun Resolution  → "O" → son açık özne                     │    ║
║  │  ├── Null Subject        → Özne yoksa miras al                     │    ║
║  │  └── Verb Agreement      → Fiil şahıs ekinden çıkarım              │    ║
║  │                                                                     │    ║
║  │  enhanced_coreference.py - Gelişmiş Scoring                         │    ║
║  │  ├── CandidateScorer    → Gramer rol + uzaklık + semantik          │    ║
║  │  └── Ambiguity Detection → Birden fazla aday varsa                 │    ║
║  │                                                                     │    ║
║  │  TEKNOLOJİLER: Kural tabanlı, Stanza dependency                    │    ║
║  │  DURUM: ⚠️ Kısmen çalışıyor, birçok hata                           │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║  ║            MODÜL 4: GRAF OLUŞTURMA (src/graph/)                   ║       ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  graph_builder.py - Ana Graf Oluşturucu                             │    ║
║  │  ├── MESGraph           → NetworkX DiGraph                         │    ║
║  │  ├── EntityNode         → Varlıklar (Ali, Ayşe)                    │    ║
║  │  ├── EventNode          → Eylemler (koştu, konuştu)                │    ║
║  │  ├── StateNode          → Durumlar (ölü, yorgun)                   │    ║
║  │  └── Edges              → PERFORMS, HAS_STATE, PRECEDES            │    ║
║  │                                                                     │    ║
║  │  extractors.py - Bilgi Çıkarıcılar                                  │    ║
║  │  ├── SubjectExtractor   → Özne çıkarma                             │    ║
║  │  └── RelationExtractor  → İlişki çıkarma                           │    ║
║  │                                                                     │    ║
║  │  ml_state_detector.py - Durum Tespiti                               │    ║
║  │  ├── Zero-shot BERT     → Durum kategorisi                         │    ║
║  │  └── Pattern fallback   → Regex eşleşme                            │    ║
║  │                                                                     │    ║
║  │  TEKNOLOJİLER: NetworkX, Stanza, BERT (opsiyonel)                  │    ║
║  │  DURUM: ✅ Çalışıyor                                                │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║  ║         MODÜL 5: KISIT KONTROLÜ (src/constraints/)                ║       ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  constraint_solver.py - Ana Kısıt Çözücü                            │    ║
║  │  └── RuleEngine         → 9 kural yönetimi                         │    ║
║  │                                                                     │    ║
║  │  rules.py - Mantıksal Kurallar                                      │    ║
║  │  ├── no_action_after_death     [Graf tabanlı]                      │    ║
║  │  ├── birth_before_action       [Graf tabanlı]                      │    ║
║  │  ├── no_simultaneous_locations [Graf tabanlı]                      │    ║
║  │  ├── no_simultaneous_actions   [Graf tabanlı]                      │    ║
║  │  ├── physical_impossibility    [Graf + KB]                         │    ║
║  │  ├── temporal_ordering         [Graf tabanlı]                      │    ║
║  │  ├── state_persistence         [Graf tabanlı]                      │    ║
║  │  ├── causal_consistency        [Graf tabanlı]                      │    ║
║  │  └── state_action_incompatibility [SEMANTIC] ◄── YENİ              │    ║
║  │                                                                     │    ║
║  │  semantic_checker.py - Semantik Uyumluluk ◄── YENİ MODÜL           │    ║
║  │  ├── sentence-transformers (MiniLM-L12-v2)                         │    ║
║  │  ├── State-action prototype embeddings                             │    ║
║  │  └── Cosine similarity matching                                    │    ║
║  │                                                                     │    ║
║  │  TEKNOLOJİLER: NetworkX queries, sentence-transformers             │    ║
║  │  DURUM: ✅ Çalışıyor (%90 accuracy)                                 │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║  ║              MODÜL 6: LLM ENTEGRASYONu (src/llm/)                  ║       ║
║  ════════════════════════════╪═══════════════════════════════════════════   ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  llm_extractors.py - LLM Çıkarıcılar                                │    ║
║  │  ├── LLMStateExtractor  → GPT-4/Gemini ile durum çıkarma           │    ║
║  │  ├── LLMRelationExtractor → İlişki çıkarma                         │    ║
║  │  └── LLMConsistencyChecker → Tutarlılık kontrolü                   │    ║
║  │                                                                     │    ║
║  │  TEKNOLOJİLER: OpenAI GPT-4, Google Gemini                         │    ║
║  │  DURUM: ✅ Çalışıyor (API key gerekli)                              │    ║
║  └───────────────────────────┬─────────────────────────────────────────┘    ║
║                              │                                               ║
║                              ▼                                               ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │                      ÇIKTI (PREDICTION)                             │    ║
║  │        CONSISTENT / INCONSISTENT / AMBIGUOUS                        │    ║
║  └─────────────────────────────────────────────────────────────────────┘    ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# ============================================================================
# TEKNOLOJİ ENVANTERİ
# ============================================================================

TECHNOLOGY_INVENTORY = """
TEKNOLOJİ ENVANTERİ
===================

┌──────────────────────────────────────────────────────────────────────────────┐
│ KATEGORİ          │ TEKNOLOJİ              │ DURUM    │ KULLANIM             │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ MORFOLOJİ         │ Zeyrek                 │ ✅ Aktif  │ Kök/ek analizi       │
│                   │ Regex Patterns         │ ✅ Aktif  │ Fallback             │
│                   │ BERT-NER (Turkish)     │ ⏸️ Kapalı │ Zaman ifadesi NER    │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ DEP. PARSING      │ Stanza (Stanford NLP)  │ ✅ Aktif  │ nsubj/obj tespiti    │
│                   │ SpaCy (Turkish)        │ ⏸️ Kapalı │ Alternatif parser    │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ COREFERENCE       │ Kural tabanlı          │ ✅ Aktif  │ Zamir çözümleme      │
│                   │ Candidate Scoring      │ ✅ Aktif  │ Aday puanlama        │
│                   │ Neural Coref           │ ❌ Yok    │ End-to-end coref     │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ GRAF              │ NetworkX               │ ✅ Aktif  │ Graf yapısı          │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ SEMANTIC          │ sentence-transformers  │ ✅ Aktif  │ Cümle embeddings     │
│                   │ MiniLM-L12-v2          │ ✅ Aktif  │ Multilingual model   │
│                   │ Cosine similarity      │ ✅ Aktif  │ Benzerlik hesabı     │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ KISITLAR          │ Graf queries           │ ✅ Aktif  │ Yapısal kontrol      │
│                   │ Commonsense KB         │ ✅ Aktif  │ Dünya bilgisi        │
├───────────────────┼────────────────────────┼──────────┼──────────────────────┤
│ LLM               │ OpenAI GPT-4           │ ✅ Hazır  │ Yüksek doğruluk      │
│                   │ Google Gemini          │ ✅ Hazır  │ Düşük maliyet        │
└──────────────────────────────────────────────────────────────────────────────┘
"""

# ============================================================================
# MEVCUT SORUNLAR VE İYİLEŞTİRME ÖNERİLERİ
# ============================================================================

IMPROVEMENT_PLAN = """
İYİLEŞTİRME PLANI
=================

╔══════════════════════════════════════════════════════════════════════════════╗
║                     SORUN 1: COREFERENCE ÇALIŞMIYOR                          ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  MEVCUT DURUM:                                                               ║
║  "Ali doğdu. Sonra konuştu." → "Sonra" ayrı entity oluyor!                   ║
║                                                                              ║
║  NEDEN:                                                                      ║
║  - Stanza özne bulamayınca cümle başını entity yapıyor                       ║
║  - Coreference resolver zayıf                                                ║
║                                                                              ║
║  ÇÖZÜMLer:                                                                   ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇenek A: NEURAL COREFERENCE (En iyi ama zor)                     │     ║
║  │ • AllenNLP Coreference model                                       │     ║
║  │ • Türkçe fine-tuning gerekir                                       │     ║
║  │ • Dataset: Turkish PropBank/CoNLL                                   │     ║
║  │ • Zorluk: ⭐⭐⭐⭐⭐                                                      │     ║
║  │ • Etki: +15-20% accuracy                                            │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK B: STANZA COREF (Orta zorluk)                              │     ║
║  │ • stanza.models.coref kullan                                       │     ║
║  │ • Multilingual coref model                                         │     ║
║  │ • Zorluk: ⭐⭐⭐                                                         │     ║
║  │ • Etki: +10-15% accuracy                                            │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK C: LLM COREF (Kolay ama pahalı)                            │     ║
║  │ • GPT-4/Gemini'ye zamir çözümleme yaptır                           │     ║
║  │ • Prompt: "Bu metinde 'sonra' kime referans veriyor?"              │     ║
║  │ • Zorluk: ⭐                                                          │     ║
║  │ • Etki: +15-25% accuracy                                            │     ║
║  │ • Maliyet: ~$0.01/query                                             │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                    SORUN 2: SEMANTIC CHECKER FALSE POSITIVES                 ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  MEVCUT DURUM:                                                               ║
║  "yoruldu" ↔ "emekli oldu" benzerlik: 0.84 (yanlış pozitif)                 ║
║                                                                              ║
║  ÇÖZÜMLer:                                                                   ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK A: CONTRASTIVE LEARNING                                    │     ║
║  │ • Benzer ama farklı anlamlı çiftler oluştur                        │     ║
║  │ • Model'i fine-tune et (negative examples)                         │     ║
║  │ • Türkçe semantic similarity dataset gerekir                       │     ║
║  │ • Zorluk: ⭐⭐⭐⭐                                                        │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK B: TWO-STAGE VERIFICATION                                  │     ║
║  │ • Stage 1: Embedding similarity (recall odaklı)                    │     ║
║  │ • Stage 2: LLM verification (precision odaklı)                     │     ║
║  │ • "Bu cümle gerçekten bebek state mi? Evet/Hayır"                  │     ║
║  │ • Zorluk: ⭐⭐                                                          │     ║
║  │ • Etki: Precision +20%                                              │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK C: NEGATIVE EMBEDDINGS (Uyguladık - Blacklist)             │     ║
║  │ • "yoruldu" → emekli state'i tetiklemesin                          │     ║
║  │ • Manuel blacklist yönetimi                                        │     ║
║  │ • Zorluk: ⭐                                                          │     ║
║  │ • Etki: Sınırlı, ölçeklenebilir değil                              │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                  SORUN 3: PRODROP/EVIDENTIAL DESTEKLENMİYOR                  ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  MEVCUT DURUM:                                                               ║
║  Sistem sadece STATE phenomenon'unu test ediyor                              ║
║  PRODROP ve EVIDENTIAL için mekanizma yok                                    ║
║                                                                              ║
║  ÇÖZÜMLer:                                                                   ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ PRODROP İÇİN:                                                      │     ║
║  │ • Fiil şahıs eklerini analiz et (-DI 3.tekil vs -DİK 1.çoğul)     │     ║
║  │ • Çoğul özne + tekil fiil → INCONSISTENT                           │     ║
║  │ • Zeyrek morfoloji ile çözülebilir                                 │     ║
║  │ • Zorluk: ⭐⭐⭐                                                         │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ EVIDENTIAL İÇİN:                                                   │     ║
║  │ • -mIş vs -DI tense analizi                                        │     ║
║  │ • Evidential → uncertain temporal ordering                         │     ║
║  │ • İki evidential → AMBIGUOUS (sıralama belirsiz)                   │     ║
║  │ • Zorluk: ⭐⭐⭐                                                         │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                    SORUN 4: THRESHOLD AMPİRİK                                ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  MEVCUT DURUM:                                                               ║
║  state_threshold=0.82, action_threshold=0.70 → deneme yanılma ile bulundu   ║
║                                                                              ║
║  ÇÖZÜMLer:                                                                   ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK A: LEARNED THRESHOLDS                                      │     ║
║  │ • Validation set üzerinde grid search                              │     ║
║  │ • F1 score maximize et                                             │     ║
║  │ • Cross-validation ile robust threshold                            │     ║
║  │ • Zorluk: ⭐⭐                                                          │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ SEÇENEK B: ADAPTIVE THRESHOLDS                                     │     ║
║  │ • Her state kategorisi için farklı threshold                       │     ║
║  │ • Confidence-based: yüksek sim varsa düşük threshold              │     ║
║  │ • Zorluk: ⭐⭐⭐                                                         │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

# ============================================================================
# ÖNCELİKLİ İYİLEŞTİRME PLANI
# ============================================================================

PRIORITY_IMPROVEMENTS = """
ÖNCELİKLİ İYİLEŞTİRMELER (Effort vs Impact)
============================================

        ▲ IMPACT
        │
   HIGH │  ┌─────────────┐    ┌─────────────┐
        │  │   LLM       │    │   Neural    │
        │  │   Coref     │    │   Coref     │
        │  │  (C sorun1) │    │  (A sorun1) │
        │  └─────────────┘    └─────────────┘
        │
        │  ┌─────────────┐    ┌─────────────┐
   MED  │  │  Two-Stage  │    │ PRODROP     │
        │  │ Verification│    │ Support     │
        │  │  (B sorun2) │    │ (sorun 3)   │
        │  └─────────────┘    └─────────────┘
        │
        │  ┌─────────────┐    ┌─────────────┐
   LOW  │  │  Learned    │    │ Contrastive │
        │  │ Thresholds  │    │ Learning    │
        │  │  (A sorun4) │    │  (A sorun2) │
        │  └─────────────┘    └─────────────┘
        │
        └──────────────────────────────────────► EFFORT
            LOW          MEDIUM          HIGH


ÖNERİLEN SIRA (Quick Wins First):
═════════════════════════════════

1️⃣ LLM COREF ENTEGRASYONU (1-2 saat)
   ════════════════════════════════
   • src/graph/llm_coreference.py oluştur
   • Gemini'ye "Bu metinde özne kim?" sorusu sor
   • Maliyet: ~$0.001/query (çok düşük)
   • Beklenen etki: +15-20% accuracy

2️⃣ TWO-STAGE VERIFICATION (2-3 saat)
   ════════════════════════════════
   • semantic_checker.py'ye LLM verification ekle
   • Embedding bulduktan sonra LLM'e doğrulat
   • False positive'leri %90 azaltır

3️⃣ PRODROP SUPPORT (3-4 saat)
   ════════════════════════════
   • Zeyrek'ten fiil şahıs eki çıkar
   • Özne sayısı vs fiil şahıs eki kontrolü
   • 50 PRODROP örneği test edilebilir hale gelir

4️⃣ EVIDENTIAL SUPPORT (3-4 saat)
   ═══════════════════════════════
   • -mIş suffix detection
   • Temporal ordering uncertainty
   • 50 EVID örneği test edilebilir hale gelir

5️⃣ LEARNED THRESHOLDS (1-2 saat)
   ══════════════════════════════
   • Grid search ile optimal threshold
   • Category-specific thresholds
   • Daha robust sistem
"""

# ============================================================================
# KOD ÖRNEKLERİ - ÖNERİLEN İYİLEŞTİRMELER
# ============================================================================

LLM_COREF_EXAMPLE = '''
# ===== İYİLEŞTİRME 1: LLM COREFERENCE =====
# Dosya: src/graph/llm_coreference.py

import google.generativeai as genai

class LLMCoreferenceResolver:
    """LLM ile zamir/özne çözümleme"""
    
    def __init__(self, model="gemini-1.5-flash"):
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
        self.model = genai.GenerativeModel(model)
    
    def resolve(self, text: str) -> Dict[str, str]:
        """Her cümle için özneyi belirle"""
        
        prompt = f"""
        Aşağıdaki Türkçe metinde her cümlenin öznesini belirle.
        Özne düşürülmüşse, önceki cümlelerden çıkarım yap.
        
        Metin: {text}
        
        JSON formatında cevapla:
        {{"cümle_1": "özne", "cümle_2": "özne", ...}}
        """
        
        response = self.model.generate_content(prompt)
        return json.loads(response.text)

# Kullanım:
resolver = LLMCoreferenceResolver()
subjects = resolver.resolve("Ali doğdu. Sonra konuştu.")
# {"cümle_1": "Ali", "cümle_2": "Ali"}
'''

TWO_STAGE_EXAMPLE = '''
# ===== İYİLEŞTİRME 2: TWO-STAGE VERIFICATION =====
# Dosya: src/constraints/semantic_checker.py'ye eklenecek

def verify_with_llm(self, state_sentence: str, state_type: str) -> bool:
    """LLM ile state tespitini doğrula"""
    
    prompt = f"""
    Aşağıdaki cümle "{state_type}" durumunu mu anlatıyor?
    
    Cümle: {state_sentence}
    Durum: {state_type}
    
    Sadece "EVET" veya "HAYIR" yaz.
    """
    
    response = self.llm.generate_content(prompt)
    return "EVET" in response.text.upper()

def check_text_with_verification(self, text: str) -> List[Dict]:
    """İki aşamalı kontrol: Embedding + LLM verification"""
    
    # Stage 1: Embedding similarity (recall odaklı)
    candidates = self._find_candidates_with_embeddings(text, threshold=0.60)
    
    # Stage 2: LLM verification (precision odaklı)
    verified = []
    for candidate in candidates:
        if self.verify_with_llm(candidate['state_sentence'], candidate['state']):
            verified.append(candidate)
    
    return verified
'''

PRODROP_EXAMPLE = '''
# ===== İYİLEŞTİRME 3: PRODROP SUPPORT =====
# Dosya: src/constraints/prodrop_checker.py

class ProdropChecker:
    """Pro-drop tutarlılık kontrolü"""
    
    def __init__(self, morphology_analyzer):
        self.morph = morphology_analyzer
    
    def check_verb_agreement(self, text: str) -> List[Dict]:
        """Özne-fiil şahıs uyumu kontrolü"""
        
        violations = []
        sentences = text.split('.')
        
        last_subject = None
        last_subject_count = None  # 'singular' veya 'plural'
        
        for sent in sentences:
            # Fiil şahıs ekini bul
            verb_person = self._extract_verb_person(sent)  # "3sg", "3pl" vs
            
            # Açık özne var mı?
            explicit_subject = self._find_explicit_subject(sent)
            
            if explicit_subject:
                last_subject = explicit_subject
                last_subject_count = self._get_number(explicit_subject)
            
            # Uyumsuzluk kontrolü
            if last_subject_count and verb_person:
                if last_subject_count == 'plural' and verb_person.endswith('sg'):
                    violations.append({
                        'type': 'prodrop_agreement',
                        'message': f"Çoğul özne '{last_subject}' ile tekil fiil uyumsuz"
                    })
        
        return violations
    
    def _extract_verb_person(self, sentence: str) -> str:
        """Fiilden şahıs ekini çıkar"""
        # Zeyrek ile morfolojik analiz
        for word in sentence.split():
            analysis = self.morph.analyze_word(word)
            for token in analysis:
                if 'Verb' in token.pos:
                    # Person/Number bilgisini al
                    if 'A3sg' in str(token): return '3sg'
                    if 'A3pl' in str(token): return '3pl'
                    if 'A1sg' in str(token): return '1sg'
                    # ...
        return None
'''

if __name__ == "__main__":
    print(SYSTEM_MAP)
    print("\n" + "="*80 + "\n")
    print(TECHNOLOGY_INVENTORY)
    print("\n" + "="*80 + "\n")
    print(IMPROVEMENT_PLAN)
    print("\n" + "="*80 + "\n")
    print(PRIORITY_IMPROVEMENTS)
    print("\n" + "="*80 + "\n")
    print("LLM COREF ÖRNEK KOD:")
    print(LLM_COREF_EXAMPLE)
    print("\n" + "="*80 + "\n")
    print("TWO-STAGE VERIFICATION ÖRNEK KOD:")
    print(TWO_STAGE_EXAMPLE)
    print("\n" + "="*80 + "\n")
    print("PRODROP SUPPORT ÖRNEK KOD:")
    print(PRODROP_EXAMPLE)
