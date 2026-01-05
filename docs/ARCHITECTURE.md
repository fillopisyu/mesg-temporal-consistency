# MESG Sistem Mimarisi

## 🏗️ Genel Akış Diyagramı

```mermaid
flowchart TB
    subgraph INPUT["📥 GİRİŞ"]
        A[/"Türkçe Metin"/]
        A1["Ali dün öldü. Ali bugün koştu."]
    end

    subgraph MORPH["🔤 MODÜL 1: MORFOLOJİK ANALİZ"]
        direction TB
        B1["Tokenization<br/>(Kelimelere Ayır)"]
        B2["Zeyrek FST<br/>(Morfolojik Ayrıştırma)"]
        B3["POS Tagging<br/>(Kelime Türü)"]
        B4["Temporal Mapper<br/>(Zaman Değeri)"]
        B5["Contextual Mapper<br/>(dün, bugün, yarın)"]
        
        B1 --> B2 --> B3 --> B4 --> B5
    end

    subgraph GRAPH["📊 MODÜL 2: GRAF OLUŞTURMA"]
        direction TB
        C1["Subject Extractor<br/>(Özne Tespiti)"]
        C2["Semantic State Detector<br/>(Durum Tespiti)"]
        C3["Relation Detector<br/>(İlişki Tespiti)"]
        C4["Graph Builder<br/>(NetworkX Graf)"]
        
        C1 --> C4
        C2 --> C4
        C3 --> C4
    end

    subgraph CONSTRAINT["⚖️ MODÜL 3: KISIT KONTROLÜ"]
        direction TB
        D1["Rule Engine<br/>(8 Mantıksal Kural)"]
        D2["Constraint Solver<br/>(İhlal Tespiti)"]
        D3["Violation Report<br/>(Çelişki Raporu)"]
        
        D1 --> D2 --> D3
    end

    subgraph OUTPUT["📤 ÇIKTI"]
        E1["✅ TUTARLI<br/>veya"]
        E2["⚠️ ÇELİŞKİ TESPİT EDİLDİ"]
    end

    A --> A1 --> MORPH
    MORPH --> GRAPH
    GRAPH --> CONSTRAINT
    CONSTRAINT --> OUTPUT

    style INPUT fill:#e6f3ff,stroke:#3182ce,stroke-width:2px
    style MORPH fill:#fff5e6,stroke:#dd6b20,stroke-width:2px
    style GRAPH fill:#e6ffe6,stroke:#38a169,stroke-width:2px
    style CONSTRAINT fill:#ffe5e5,stroke:#e53e3e,stroke-width:2px
    style OUTPUT fill:#f3e6ff,stroke:#805ad5,stroke-width:2px
```

---

## 🔤 MODÜL 1: MORFOLOJİK ANALİZ (Detaylı)

```mermaid
flowchart LR
    subgraph INPUT["Girdi"]
        W["öldü"]
    end

    subgraph ZEYREK["Zeyrek FST"]
        Z1["Finite State<br/>Transducer"]
        Z2["Türkçe<br/>Morfoloji Kuralları"]
        Z3["1000+ Kural"]
    end

    subgraph PARSE["Ayrıştırma"]
        P1["öl<br/>(Kök/Fiil)"]
        P2["-dü<br/>(Geçmiş Zaman)"]
        P3["-∅<br/>(3. Tekil Şahıs)"]
    end

    subgraph TEMPORAL["Temporal Mapper"]
        T1["PAST_DEFINITE<br/>→ t = -1"]
    end

    subgraph CONTEXT["Contextual Mapper"]
        CT1["dün → t = -1"]
        CT2["bugün → t = 0"]
        CT3["yarın → t = +1"]
    end

    subgraph OUTPUT["Çıktı"]
        O["MorphToken<br/>word: öldü<br/>root: öl<br/>pos: VERB<br/>tense: PAST<br/>temporal: -1"]
    end

    INPUT --> ZEYREK --> PARSE --> TEMPORAL --> OUTPUT
    CONTEXT -.-> OUTPUT

    style ZEYREK fill:#fff5e6,stroke:#dd6b20,stroke-width:2px
    style TEMPORAL fill:#e6f3ff,stroke:#3182ce,stroke-width:2px
    style CONTEXT fill:#f3e6ff,stroke:#805ad5,stroke-width:2px
```

### Teknolojiler:
| Bileşen | Teknoloji | Açıklama |
|---------|-----------|----------|
| **Zeyrek** | Python + FST | Türkçe morfolojik analizci (Zemberek port) |
| **Temporal Mapper** | Python Dict | Zaman eki → sayısal değer eşlemesi |
| **Contextual Mapper** | Regex + Pattern | Zaman ifadelerini tespit (dün, bugün...) |
| **Cache** | LRU Cache | Performans için önbellekleme |

---

## 📊 MODÜL 2: GRAF OLUŞTURMA (Detaylı)

```mermaid
flowchart TB
    subgraph INPUT["Morfolojik Analiz Çıktısı"]
        I1["Cümle 1: Ali öldü<br/>Fiil: öldü, t=-1"]
        I2["Cümle 2: Ali koştu<br/>Fiil: koştu, t=0"]
    end

    subgraph SUBJECT["Özne Tespiti"]
        S1["SOV Kuralı<br/>(Türkçe)"]
        S2["Fiilden önce<br/>isim ara"]
        S3["Özne: Ali"]
    end

    subgraph STATE["Durum Tespiti (4 Katman)"]
        direction TB
        ST1["1️⃣ Morphological<br/>öl → ölü"]
        ST2["2️⃣ Exact Match<br/>can verdi → ölü"]
        ST3["3️⃣ Semantic Similarity<br/>Embedding Benzerliği"]
        ST4["4️⃣ Commonsense KB<br/>koş → yorgun"]
        
        ST1 --> ST2 --> ST3 --> ST4
    end

    subgraph SEMANTIC["Semantic State Detector"]
        SEM1["Sentence Transformers<br/>paraphrase-multilingual-MiniLM"]
        SEM2["384-dim Embedding"]
        SEM3["Cosine Similarity"]
        SEM4["57 Ölüm İfadesi<br/>20+ Durum"]
    end

    subgraph KB["Commonsense KB"]
        KB1["koş → yorgun"]
        KB2["ye → tok"]
        KB3["uyu → dinlenmiş"]
        KB4["69 Eylem-Etki"]
    end

    subgraph GRAPH["NetworkX Graf"]
        G1["EntityNode<br/>Ali"]
        G2["EventNode<br/>öldü @t=-1"]
        G3["EventNode<br/>koştu @t=0"]
        G4["StateNode<br/>ölü @t=-1<br/>critical=True"]
        G5["StateNode<br/>yorgun @t=0"]
        
        G1 -->|performs| G2
        G1 -->|performs| G3
        G2 -->|causes| G4
        G3 -->|causes| G5
        G1 -->|has_state| G4
        G1 -->|has_state| G5
        G2 -->|precedes| G3
    end

    INPUT --> SUBJECT --> GRAPH
    INPUT --> STATE --> GRAPH
    STATE --> SEMANTIC
    SEMANTIC --> SEM1 --> SEM2 --> SEM3
    STATE --> KB

    style SUBJECT fill:#e6f3ff,stroke:#3182ce,stroke-width:2px
    style STATE fill:#fff5e6,stroke:#dd6b20,stroke-width:2px
    style SEMANTIC fill:#f3e6ff,stroke:#805ad5,stroke-width:2px
    style KB fill:#e6ffe6,stroke:#38a169,stroke-width:2px
    style GRAPH fill:#fef5e7,stroke:#f39c12,stroke-width:2px
```

### Teknolojiler:
| Bileşen | Teknoloji | Açıklama |
|---------|-----------|----------|
| **NetworkX** | Python Graph Library | Yönlü graf yapısı (DiGraph) |
| **Sentence Transformers** | HuggingFace | Semantic similarity için embedding |
| **Model** | paraphrase-multilingual-MiniLM-L12-v2 | 50+ dil, 384-dim, ~120MB |
| **Commonsense KB** | Python Dict | Eylem → Sonuç bilgi tabanı |

---

## 🧠 DURUM TESPİTİ PİPELINE (Detaylı)

```mermaid
flowchart TB
    subgraph INPUT["Girdi Cümle"]
        I["Ali öldü"]
        V["Fiil: öldü"]
    end

    subgraph LAYER1["Katman 1: Morfolojik"]
        L1A["Fiil Kökü Çıkar"]
        L1B["öldü → öl"]
        L1C["STATE_DEFINITIONS<br/>verb_roots kontrol"]
        L1D["öl ∈ ölü.verb_roots?"]
        L1E["✅ EVET → ölü<br/>confidence: 0.98"]
    end

    subgraph LAYER2["Katman 2: Exact Match"]
        L2A["Cümleyi tara"]
        L2B["57 ölüm ifadesi"]
        L2C["öldü ∈ phrases?"]
        L2D["✅ EVET → ölü<br/>confidence: 0.95"]
    end

    subgraph LAYER3["Katman 3: Semantic"]
        L3A["Sentence Embedding"]
        L3B["[0.12, -0.34, ...]<br/>384-dim vector"]
        L3C["Cosine Similarity<br/>tüm state'lerle"]
        L3D["En yüksek: ölü<br/>sim=0.75"]
        L3E["sim > 0.6?<br/>✅ EVET → ölü"]
    end

    subgraph LAYER4["Katman 4: Commonsense KB"]
        L4A["Fiil kökü: koş"]
        L4B["KB lookup"]
        L4C["koş → effects: [yorgun]"]
        L4D["✅ yorgun<br/>confidence: 0.75"]
    end

    subgraph OUTPUT["Çıktı"]
        O["StateCandidate<br/>state: ölü<br/>confidence: 0.98<br/>source: morphological"]
    end

    INPUT --> LAYER1
    LAYER1 -->|Bulundu| OUTPUT
    LAYER1 -->|Bulunamadı| LAYER2
    LAYER2 -->|Bulundu| OUTPUT
    LAYER2 -->|Bulunamadı| LAYER3
    LAYER3 -->|Bulundu| OUTPUT
    LAYER3 -->|Bulunamadı| LAYER4
    LAYER4 --> OUTPUT

    L1A --> L1B --> L1C --> L1D --> L1E
    L2A --> L2B --> L2C --> L2D
    L3A --> L3B --> L3C --> L3D --> L3E
    L4A --> L4B --> L4C --> L4D

    style LAYER1 fill:#ffe5e5,stroke:#e53e3e,stroke-width:2px
    style LAYER2 fill:#fff5e6,stroke:#dd6b20,stroke-width:2px
    style LAYER3 fill:#f3e6ff,stroke:#805ad5,stroke-width:2px
    style LAYER4 fill:#e6ffe6,stroke:#38a169,stroke-width:2px
```

---

## ⚖️ MODÜL 3: KISIT KONTROLÜ (Detaylı)

```mermaid
flowchart TB
    subgraph INPUT["Graf Girişi"]
        G["MESGraph<br/>entities, events, states, edges"]
    end

    subgraph RULES["8 Mantıksal Kural"]
        R1["🔴 no_action_after_death<br/>Ölü eylem yapamaz<br/>CRITICAL"]
        R2["🔴 birth_before_action<br/>Doğum önce olmalı<br/>CRITICAL"]
        R3["🟠 no_simultaneous_locations<br/>Aynı anda iki yer yok<br/>HIGH"]
        R4["🟠 no_simultaneous_actions<br/>Aynı anda iki eylem yok<br/>HIGH"]
        R5["🟠 physical_impossibility<br/>Fiziksel imkansızlık<br/>HIGH"]
        R6["🟡 temporal_ordering<br/>Zamansal sıralama<br/>MEDIUM"]
        R7["🟡 state_continuity<br/>Durum sürekliliği<br/>MEDIUM"]
        R8["🟡 causal_consistency<br/>Nedensel tutarlılık<br/>MEDIUM"]
    end

    subgraph CHECK["Kontrol Mantığı"]
        C1["Her entity için"]
        C2["Kritik state var mı?<br/>(ölü, baygın...)"]
        C3["State zamanı al<br/>death_time = t"]
        C4["Sonraki eventler?<br/>event.time >= death_time"]
        C5["⚠️ İHLAL!"]
    end

    subgraph OUTPUT["Çıktı"]
        O1["ConstraintViolation<br/>rule: no_action_after_death<br/>severity: critical<br/>message: Ali ölü iken koştu yapamaz"]
    end

    INPUT --> RULES
    RULES --> CHECK
    R1 --> C1 --> C2 --> C3 --> C4 --> C5 --> OUTPUT

    style RULES fill:#ffe5e5,stroke:#e53e3e,stroke-width:2px
    style CHECK fill:#fff5e6,stroke:#dd6b20,stroke-width:2px
```

### Kural Detayları:

```mermaid
flowchart LR
    subgraph RULE1["Kural 1: no_action_after_death"]
        R1A["∀x ∀t ∀t':<br/>ölü(x,t) ∧ t' ≥ t<br/>→ ¬eylem(x,t')"]
        R1B["Eğer x, t anında ölüyse<br/>t veya sonrasında<br/>hiçbir eylem yapamaz"]
    end

    subgraph EXAMPLE["Örnek"]
        E1["Ali öldü (t=-1)"]
        E2["Ali koştu (t=0)"]
        E3["t=0 ≥ t=-1 ✓"]
        E4["⚠️ İHLAL!"]
        
        E1 --> E3
        E2 --> E3
        E3 --> E4
    end

    RULE1 --> EXAMPLE

    style RULE1 fill:#f3e6ff,stroke:#805ad5,stroke-width:2px
    style EXAMPLE fill:#ffe5e5,stroke:#e53e3e,stroke-width:2px
```

---

## 🔄 TAM SİSTEM AKIŞI

```mermaid
sequenceDiagram
    participant U as 👤 Kullanıcı
    participant UI as 🖥️ Streamlit UI
    participant MA as 🔤 MorphologyAnalyzer
    participant Z as 📚 Zeyrek FST
    participant GB as 📊 GraphBuilder
    participant SD as 🧠 SemanticStateDetector
    participant ST as 🤖 SentenceTransformer
    participant CS as ⚖️ ConstraintSolver

    U->>UI: "Ali dün öldü. Ali bugün koştu."
    UI->>MA: analyze_text(text)
    
    loop Her kelime için
        MA->>Z: analyze_word("öldü")
        Z-->>MA: root=öl, pos=VERB, tense=PAST
        MA->>MA: temporal_map(PAST) → t=-1
        MA->>MA: context_map("dün") → t=-1
    end
    
    MA-->>UI: [MorphToken, MorphToken, ...]
    
    UI->>GB: build_from_text(text)
    
    GB->>GB: extract_subject() → "Ali"
    GB->>GB: create_entity("Ali")
    
    loop Her fiil için
        GB->>SD: detect_state("Ali öldü", "öl")
        SD->>SD: morphological_check("öl")
        SD-->>GB: ölü (conf=0.98)
        
        alt Semantic gerekirse
            SD->>ST: encode("Ali öldü")
            ST-->>SD: [0.12, -0.34, ...] 384-dim
            SD->>SD: cosine_similarity()
        end
        
        GB->>GB: create_event("öldü", t=-1)
        GB->>GB: create_state("ölü", critical=True)
        GB->>GB: add_edges()
    end
    
    GB-->>UI: MESGraph
    
    UI->>CS: check_graph(graph)
    
    loop Her kural için
        CS->>CS: rule.check_function(graph)
        CS->>CS: no_action_after_death()
        Note over CS: Ali ölü@t=-1<br/>Ali koştu@t=0<br/>0 ≥ -1 → İHLAL!
    end
    
    CS-->>UI: [ConstraintViolation]
    
    UI-->>U: ⚠️ "Ali ölü iken koştu yapamaz"
```

---

## 📦 TEKNOLOJİ STACK

```mermaid
mindmap
    root((MESG))
        Morfoloji
            Zeyrek FST
            Python Regex
            LRU Cache
        Graf
            NetworkX DiGraph
            Sentence Transformers
            Commonsense KB
        Kısıt
            First-Order Logic
            Rule Engine
            Python Functions
        UI
            Streamlit
            Matplotlib
            Custom CSS
        Altyapı
            Python 3.9+
            Loguru Logging
            python-dotenv
```

---

## 📂 DOSYA YAPISI

```mermaid
graph TD
    subgraph SRC["src/"]
        subgraph MORPH["morphology/"]
            M1["analyzer.py<br/>Ana koordinatör"]
            M2["zeyrek_backend.py<br/>Zeyrek FST wrapper"]
            M3["temporal_mapper.py<br/>Zaman eki → değer"]
            M4["contextual_mapper.py<br/>dün/bugün tespiti"]
            M5["cache.py<br/>LRU önbellek"]
        end
        
        subgraph GRAPH["graph/"]
            G1["graph_builder.py<br/>Graf oluşturucu"]
            G2["models.py<br/>Node/Edge sınıfları"]
            G3["semantic_state_detector.py<br/>4 katmanlı durum tespiti"]
            G4["extractors.py<br/>Özne/ilişki çıkarımı"]
            G5["relation_detector.py<br/>Commonsense KB"]
        end
        
        subgraph CONST["constraints/"]
            C1["rules.py<br/>8 mantıksal kural"]
            C2["constraint_solver.py<br/>Kural motoru"]
        end
    end
    
    subgraph UI_DIR["ui/"]
        U1["app.py<br/>Streamlit arayüzü"]
    end

    style MORPH fill:#fff5e6,stroke:#dd6b20
    style GRAPH fill:#e6ffe6,stroke:#38a169
    style CONST fill:#ffe5e5,stroke:#e53e3e
    style UI_DIR fill:#e6f3ff,stroke:#3182ce
```

---

## 📊 VERİ AKIŞI

```mermaid
flowchart LR
    subgraph T1["Metin"]
        A["Ali dün öldü.<br/>Ali bugün koştu."]
    end
    
    subgraph T2["Tokenlar"]
        B["[Ali, dün, öldü]<br/>[Ali, bugün, koştu]"]
    end
    
    subgraph T3["MorphToken"]
        C["öldü:<br/>root=öl<br/>pos=VERB<br/>t=-1"]
    end
    
    subgraph T4["Graf Nodları"]
        D["EntityNode: Ali<br/>EventNode: öldü@-1<br/>StateNode: ölü@-1"]
    end
    
    subgraph T5["Çelişki"]
        E["⚠️ no_action_after_death<br/>Ali ölü iken koştu yapamaz"]
    end
    
    T1 --> T2 --> T3 --> T4 --> T5
    
    style T1 fill:#e6f3ff
    style T2 fill:#fff5e6
    style T3 fill:#f3e6ff
    style T4 fill:#e6ffe6
    style T5 fill:#ffe5e5
```

---

## 🎯 ÖZET

| Modül | Teknoloji | Girdi | Çıktı |
|-------|-----------|-------|-------|
| **Morfoloji** | Zeyrek FST + Regex | "öldü" | root=öl, pos=VERB, t=-1 |
| **Durum Tespiti** | Sentence Transformers | "Ali öldü" | state=ölü, conf=0.98 |
| **Graf** | NetworkX | MorphTokens | DiGraph (nodes, edges) |
| **Kısıt** | Python Rules | MESGraph | Violations list |
| **UI** | Streamlit | Text input | Visual output |





