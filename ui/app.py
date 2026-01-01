"""
MESG Demo Arayüzü - Streamlit
Türkçe Metinlerde Zamansal Tutarlılık Kontrolü
"""

import streamlit as st
import sys
import os

# Proje kök dizinini ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend

from src.morphology import MorphologyAnalyzer
from src.graph import GraphBuilder, MESGraph
from src.constraints import ConstraintSolver

# Sayfa ayarları
st.set_page_config(
    page_title="MESG - Zamansal Tutarlılık",
    page_icon="🕐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Dark/Light mode uyumlu - TÜM RENKLER AÇIK
st.markdown("""
<style>
    /* Dark mode override - tüm metinleri görünür yap */
    .stMarkdown, .stMarkdown p, .stMarkdown span, 
    .stMarkdown div, .stMarkdown li, .stMarkdown strong {
        color: #1a202c !important;
    }
    
    /* Ana başlık */
    .main-header {
        font-size: 2.8rem;
        font-weight: 700;
        color: #667eea !important;
        text-align: center;
        padding: 1.5rem 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    .sub-header {
        text-align: center;
        color: #4a5568 !important;
        font-size: 1.2rem;
        margin-bottom: 2rem;
    }
    
    /* Kutu stilleri - daha net renkler */
    .step-box {
        background: #e6f3ff;
        padding: 1.5rem;
        border-radius: 12px;
        margin: 1rem 0;
        border: 2px solid #3182ce;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .violation-box {
        background: #ffe5e5 !important;
        padding: 1.2rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border: 3px solid #e53e3e;
        box-shadow: 0 4px 6px rgba(229,62,62,0.2);
        color: #742a2a !important;
        font-weight: 600;
    }
    
    .violation-box * {
        color: #742a2a !important;
    }
    
    .success-box {
        background: #e6ffe6 !important;
        padding: 1.2rem;
        border-radius: 12px;
        margin: 0.5rem 0;
        border: 3px solid #38a169;
        box-shadow: 0 4px 6px rgba(56,161,105,0.2);
        color: #22543d !important;
        font-weight: 600;
    }
    
    .success-box * {
        color: #22543d !important;
    }
    
    /* Token kutuları - renkli ve belirgin - KOYU YAZI */
    .token-box {
        text-align: center;
        padding: 18px;
        border-radius: 12px;
        border: 3px solid #2d3748;
        box-shadow: 0 4px 8px rgba(0,0,0,0.15);
        min-height: 140px;
        transition: transform 0.2s;
        color: #1a202c !important;
    }
    
    .token-box:hover {
        transform: translateY(-4px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.2);
    }
    
    .token-box * {
        color: #1a202c !important;
    }
    
    .token-word {
        font-size: 1.6rem !important;
        font-weight: 800 !important;
        color: #000000 !important;
        margin-bottom: 10px;
        text-shadow: none;
    }
    
    .token-root {
        font-size: 1rem !important;
        color: #2d3748 !important;
        margin: 6px 0;
        font-weight: 600 !important;
    }
    
    .token-pos {
        font-size: 1.3rem !important;
        margin: 10px 0;
        font-weight: 800 !important;
        color: #1a202c !important;
    }
    
    .token-time {
        background: #805ad5 !important;
        color: #ffffff !important;
        padding: 6px 14px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 1rem;
        display: inline-block;
        margin-top: 8px;
    }
    
    /* Metrik kartları */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.2rem;
        border-radius: 12px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        text-align: center;
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
    }
    
    .metric-label {
        font-size: 1rem;
        opacity: 0.9;
    }
    
    /* Liste öğeleri - KOYU YAZI */
    .entity-item {
        background: #e6f2ff !important;
        padding: 10px 14px;
        border-radius: 8px;
        margin: 6px 0;
        border-left: 5px solid #3182ce;
        color: #1a365d !important;
        font-weight: 500;
    }
    
    .entity-item * { color: #1a365d !important; }
    
    .event-item {
        background: #fff5e6 !important;
        padding: 10px 14px;
        border-radius: 8px;
        margin: 6px 0;
        border-left: 5px solid #dd6b20;
        color: #7c2d12 !important;
        font-weight: 500;
    }
    
    .event-item * { color: #7c2d12 !important; }
    
    .state-item {
        background: #e6ffe6 !important;
        padding: 10px 14px;
        border-radius: 8px;
        margin: 6px 0;
        border-left: 5px solid #38a169;
        color: #22543d !important;
        font-weight: 500;
    }
    
    .state-item * { color: #22543d !important; }
    
    .state-critical {
        background: #ffe5e5 !important;
        border-left-color: #e53e3e;
        color: #742a2a !important;
    }
    
    .state-critical * { color: #742a2a !important; }
    
    /* Streamlit bileşen stilleri */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border: none;
        border-radius: 8px;
        padding: 0.75rem;
        font-size: 1.1rem;
    }
    
    .stButton > button:hover {
        box-shadow: 0 4px 12px rgba(102,126,234,0.4);
        transform: translateY(-2px);
    }
    
    /* Expander başlıkları */
    .streamlit-expanderHeader {
        background: #f7fafc;
        font-weight: 600;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Session state başlat"""
    if 'analyzer' not in st.session_state:
        with st.spinner("🔧 Sistem yükleniyor..."):
            st.session_state.analyzer = MorphologyAnalyzer()
            st.session_state.builder = GraphBuilder()
            st.session_state.solver = ConstraintSolver()
    
    if 'graph' not in st.session_state:
        st.session_state.graph = None
    if 'violations' not in st.session_state:
        st.session_state.violations = []


def visualize_graph(graph: MESGraph):
    """Graf'ı görselleştir"""
    fig, ax = plt.subplots(figsize=(14, 10), facecolor='white')
    ax.set_facecolor('#f8f9fa')
    
    G = graph.graph
    
    if len(G.nodes()) == 0:
        ax.text(0.5, 0.5, "Graf boş", ha='center', va='center', 
                fontsize=22, color='#4a5568', fontweight='bold')
        ax.axis('off')
        return fig
    
    # Node renkleri
    node_colors = []
    node_sizes = []
    labels = {}
    
    for node_id in G.nodes():
        node_data = G.nodes[node_id].get('data')
        if node_data:
            node_type = type(node_data).__name__
            if node_type == 'EntityNode':
                node_colors.append('#3182ce')  # Mavi
                node_sizes.append(2000)
                labels[node_id] = f"👤 {node_data.name}"
            elif node_type == 'EventNode':
                node_colors.append('#dd6b20')  # Turuncu
                node_sizes.append(1500)
                labels[node_id] = f"⚡ {node_data.action}\n(t={node_data.timestamp})"
            elif node_type == 'StateNode':
                color = '#e53e3e' if node_data.is_critical else '#38a169'
                node_colors.append(color)
                node_sizes.append(1500)
                icon = "💀" if node_data.is_critical else "📊"
                labels[node_id] = f"{icon} {node_data.state_name}\n(t={node_data.timestamp})"
            else:
                node_colors.append('#gray')
                node_sizes.append(1000)
                labels[node_id] = str(node_id)[:8]
        else:
            node_colors.append('#gray')
            node_sizes.append(1000)
            labels[node_id] = str(node_id)[:8]
    
    # Layout
    try:
        pos = nx.spring_layout(G, k=3, iterations=50, seed=42)
    except:
        pos = nx.circular_layout(G)
    
    # Edge'leri çiz
    edge_colors = []
    edge_labels = {}
    for u, v, data in G.edges(data=True):
        edge_data = data.get('data')
        if edge_data:
            edge_type = edge_data.edge_type.value if hasattr(edge_data.edge_type, 'value') else str(edge_data.edge_type)
            edge_labels[(u, v)] = edge_type
            
            if 'causes' in edge_type:
                edge_colors.append('#e53e3e')
            elif 'performs' in edge_type:
                edge_colors.append('#3182ce')
            elif 'has_state' in edge_type:
                edge_colors.append('#38a169')
            elif 'precedes' in edge_type:
                edge_colors.append('#805ad5')
            else:
                edge_colors.append('#718096')
        else:
            edge_colors.append('#718096')
    
    # Çiz - daha belirgin
    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=node_sizes, 
                          ax=ax, alpha=0.95, linewidths=3, edgecolors='#2d3748')
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, arrows=True, 
                          arrowsize=30, arrowstyle='-|>', ax=ax, alpha=0.9,
                          width=3, connectionstyle="arc3,rad=0.15")
    
    # Node label'ları - koyu arka planlı kutu içinde
    nx.draw_networkx_labels(G, pos, labels, font_size=10, ax=ax, 
                           font_weight='bold', font_color='#1a202c',
                           bbox=dict(boxstyle='round,pad=0.4', 
                                    facecolor='white', 
                                    edgecolor='#2d3748',
                                    linewidth=2,
                                    alpha=0.95))
    
    # Edge label'ları - renkli arka plan
    for (u, v), label in edge_labels.items():
        # Edge rengine göre label arka plan rengi
        if 'causes' in label:
            bg_color = '#fed7d7'
        elif 'performs' in label:
            bg_color = '#bee3f8'
        elif 'has_state' in label:
            bg_color = '#c6f6d5'
        elif 'precedes' in label:
            bg_color = '#e9d8fd'
        else:
            bg_color = '#e2e8f0'
            
        x = (pos[u][0] + pos[v][0]) / 2
        y = (pos[u][1] + pos[v][1]) / 2
        ax.annotate(label, xy=(x, y), fontsize=9, fontweight='bold',
                   ha='center', va='center', color='#1a202c',
                   bbox=dict(boxstyle='round,pad=0.3', 
                            facecolor=bg_color, 
                            edgecolor='#4a5568',
                            linewidth=1.5))
    
    ax.set_title("📊 Olay-Durum Grafiği (MESG)", 
                fontsize=18, fontweight='bold', 
                color='#2d3748', pad=20)
    ax.axis('off')
    
    # Legend ekle - daha açıklayıcı
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    
    legend_elements = [
        Patch(facecolor='#3182ce', edgecolor='#2d3748', linewidth=2, label='👤 Varlık (Entity)'),
        Patch(facecolor='#dd6b20', edgecolor='#2d3748', linewidth=2, label='⚡ Olay (Event)'),
        Patch(facecolor='#38a169', edgecolor='#2d3748', linewidth=2, label='✅ Normal Durum'),
        Patch(facecolor='#e53e3e', edgecolor='#2d3748', linewidth=2, label='💀 Kritik Durum'),
        Line2D([0], [0], color='#805ad5', linewidth=3, label='🟣 precedes (sıralama)')
    ]
    ax.legend(handles=legend_elements, loc='upper left', 
             frameon=True, fancybox=True, shadow=True,
             fontsize=9, framealpha=0.95)
    
    plt.tight_layout()
    return fig


def display_morphology_analysis(text: str):
    """Morfolojik analiz sonuçlarını göster"""
    st.markdown("### 🔤 Adım 1: Morfolojik Analiz")
    
    st.info("""
    **📚 Morfolojik Analiz Nedir?**
    
    Türkçe kelimeleri **kök + ek** yapısına ayırır. Örnek:
    - "**koştu**" → Kök: **koş** (fiil) + **-tu** (geçmiş zaman eki)
    - "**bugün**" → Zarf (zaman bildiren kelime)
    
    Bu sayede sistemimiz:
    - ✅ Fiiilerin zamanını bulur (geçmiş/şimdi/gelecek)
    - ✅ Kim ne yaptı bilgisini çıkarır
    - ✅ Durumları tespit eder (ölü, yorgun, mutlu...)
    """)
    
    analyses = st.session_state.analyzer.analyze_text(text)
    
    for i, analysis in enumerate(analyses):
        with st.expander(f"📝 Cümle {i+1}: \"{analysis.raw_text}\"", expanded=True):
            cols = st.columns(len(analysis.tokens))
            
            for j, token in enumerate(analysis.tokens):
                with cols[j]:
                    # POS etiketlerini Türkçeleştir
                    pos_turkish = {
                        'VERB': ('Fiil', '🔴', '#ffe5e5'),
                        'NOUN': ('İsim', '🔵', '#e6f3ff'),
                        'ADJ': ('Sıfat', '🟢', '#e6ffe6'),
                        'ADV': ('Zarf', '🟡', '#fffbe6'),
                        'PRON': ('Zamir', '🟣', '#f3e6ff')
                    }
                    
                    pos_info = pos_turkish.get(token.pos, ('Diğer', '⚪', '#f5f5f5'))
                    pos_name, pos_emoji, pos_color = pos_info
                    
                    st.markdown(f"""
                    <div class="token-box" style="background:{pos_color};">
                        <div class="token-word">{token.word}</div>
                        <div class="token-root">📚 Kök: <strong>{token.root}</strong></div>
                        <div class="token-pos">
                            {pos_emoji} <strong>{pos_name}</strong>
                        </div>
                        {f'<div class="token-time">⏰ Zaman: <strong>t={token.temporal_value}</strong></div>' if token.temporal_value is not None else ''}
                    </div>
                    """, unsafe_allow_html=True)


def display_graph_info(graph: MESGraph):
    """Graf bilgilerini göster"""
    st.markdown("### 📊 Adım 2: Graf Oluşturma")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">👤 Varlıklar</div>
            <div class="metric-value">{len(graph.entities)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">⚡ Olaylar</div>
            <div class="metric-value">{len(graph.events)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📊 Durumlar</div>
            <div class="metric-value">{len(graph.states)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🔗 Bağlantılar</div>
            <div class="metric-value">{graph.graph.number_of_edges()}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Detaylar
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 👤 Varlıklar")
        for entity in graph.entities.values():
            st.markdown(f"""
            <div class="entity-item">
                <strong>👤 {entity.name}</strong> 
                <span style="opacity:0.8;">({entity.entity_type.value})</span>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("#### ⚡ Olaylar")
        for event in graph.events.values():
            st.markdown(f"""
            <div class="event-item">
                <strong>⚡ {event.action}</strong> 
                <span style="opacity:0.8;">@ t={event.timestamp}</span>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("#### 📊 Durumlar")
        for state in graph.states.values():
            icon = "💀" if state.is_critical else "✅"
            critical_class = "state-critical" if state.is_critical else ""
            critical_badge = " <span style='background:#e53e3e;color:white;padding:2px 8px;border-radius:4px;font-size:0.7rem;'>KRİTİK</span>" if state.is_critical else ""
            st.markdown(f"""
            <div class="state-item {critical_class}">
                <strong>{icon} {state.state_name}</strong> 
                <span style="opacity:0.8;">@ t={state.timestamp}</span>
                {critical_badge}
            </div>
            """, unsafe_allow_html=True)


def display_violations(violations):
    """Kısıt ihlallerini göster"""
    st.markdown("### ⚖️ Adım 3: Kısıt Kontrolü")
    
    if not violations:
        st.markdown("""
        <div class="success-box">
            ✅ <strong>Çelişki bulunamadı!</strong> Metin zamansal olarak tutarlı.
        </div>
        """, unsafe_allow_html=True)
    else:
        st.error(f"⚠️ {len(violations)} kısıt ihlali tespit edildi!")
        
        for v in violations:
            severity_icon = {
                'critical': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🟢'
            }.get(v.severity, '⚪')
            
            st.markdown(f"""
            <div class="violation-box">
                {severity_icon} <strong>[{v.rule_id}]</strong> {v.rule_name}<br>
                📝 {v.message}
            </div>
            """, unsafe_allow_html=True)


def main():
    # Header
    st.markdown('<h1 class="main-header">🕐 MESG: Zamansal Tutarlılık Sistemi</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Türkçe Metinlerde Çelişki Tespiti</p>', unsafe_allow_html=True)
    
    # Session state başlat
    init_session_state()
    
    # Sidebar
    with st.sidebar:
        st.markdown("## 💡 Nasıl Çalışır?")
        
        with st.expander("📖 Sistem Hakkında", expanded=False):
            st.markdown("""
            **MESG** sistemi 3 adımda çalışır:
            
            **1️⃣ Morfolojik Analiz**
            Her kelimenin **kökünü** ve **türünü** bulur:
            - 🔴 **Fiil**: Eylem bildiren (koş, öl, ye)
            - 🔵 **İsim**: Varlık/nesne (Ali, ev, kitap)
            - 🟡 **Zarf**: Zaman/yer bildiren (dün, bugün, sabah)
            - 🟢 **Sıfat**: Özellik bildiren (güzel, büyük)
            
            **2️⃣ Graf Oluşturma**
            Varlıklar, olaylar ve durumlar arasında
            ilişkiler kurar.
            
            **3️⃣ Kısıt Kontrolü**
            Mantıksal çelişkileri tespit eder:
            - ❌ "Ali öldü, sonra koştu" → ÇELİŞKİ!
            - ✅ "Ali koştu, yoruldu" → TUTARLI
            """)
        
        st.markdown("---")
        st.markdown("## 📝 Örnek Metinler")
        
        examples = {
            "🔴 Ölüm Paradoksu": "Ali dün öldü. Ali bugün koştu.",
            "✅ Normal Akış": "Ali sabah kalktı. Kahvaltı yaptı. İşe gitti.",
            "📖 Edebi İfade": "Dede gözlerini hayata yumdu. Sonra bahçeye çıktı.",
            "👥 Çoklu Varlık": "Ali koştu. Ayşe uyudu. Ali yorgun düştü.",
            "⚔️ Şehit": "Asker şehit düştü. Sonra madalya aldı."
        }
        
        selected_example = st.selectbox("Örnek seç:", list(examples.keys()))
        
        if st.button("📥 Örneği Yükle", use_container_width=True):
            st.session_state.input_text = examples[selected_example]
        
        st.markdown("---")
        st.markdown("### 📊 Sistem Bilgisi")
        
        st.markdown("""
        <div style="background:#e6f3ff; padding:12px; border-radius:8px; margin:8px 0; border-left:4px solid #3182ce;">
            <strong>🔤 Morfoloji:</strong> Zeyrek FST
        </div>
        <div style="background:#fff5e6; padding:12px; border-radius:8px; margin:8px 0; border-left:4px solid #dd6b20;">
            <strong>🧠 Durum Tespiti:</strong> Semantic Embeddings
        </div>
        <div style="background:#e6ffe6; padding:12px; border-radius:8px; margin:8px 0; border-left:4px solid #38a169;">
            <strong>📚 Bilgi Tabanı:</strong> 69 eylem, 57 ölüm ifadesi
        </div>
        <div style="background:#ffe5e5; padding:12px; border-radius:8px; margin:8px 0; border-left:4px solid #e53e3e;">
            <strong>⚖️ Kurallar:</strong> 8 mantıksal kural
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 🎨 Renk Kodları")
        
        st.markdown("""
        <div style="background:#e6f3ff; padding:8px; border-radius:6px; margin:4px 0; color:#1a365d;">
            🔵 <strong>Mavi:</strong> Varlık (Entity)
        </div>
        <div style="background:#fff5e6; padding:8px; border-radius:6px; margin:4px 0; color:#7c2d12;">
            🟠 <strong>Turuncu:</strong> Olay (Event)
        </div>
        <div style="background:#e6ffe6; padding:8px; border-radius:6px; margin:4px 0; color:#22543d;">
            🟢 <strong>Yeşil:</strong> Normal Durum
        </div>
        <div style="background:#ffe5e5; padding:8px; border-radius:6px; margin:4px 0; color:#742a2a;">
            🔴 <strong>Kırmızı:</strong> Kritik Durum
        </div>
        """, unsafe_allow_html=True)
    
    # Ana içerik
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("## 📝 Metin Girişi")
        
        st.markdown("""
        <div style="background:#fef5e7; padding:12px; border-radius:8px; margin-bottom:15px; border-left:4px solid #f39c12;">
            💡 <strong>İpucu:</strong> Türkçe bir metin yazın veya soldaki örneklerden seçin.
            Sistem metinde çelişki varsa size haber verecek!
        </div>
        """, unsafe_allow_html=True)
        
        # Text input
        default_text = st.session_state.get('input_text', "Ali dün öldü. Ali bugün koştu.")
        input_text = st.text_area(
            "✍️ Analiz edilecek metni girin:",
            value=default_text,
            height=150,
            key="text_input",
            placeholder="Örnek: Ali sabah kalktı. Kahvaltı yaptı. İşe gitti."
        )
        
        if st.button("🔍 Analiz Et", type="primary", use_container_width=True):
            if input_text.strip():
                with st.spinner("🔄 Metin analiz ediliyor... (5-10 saniye sürebilir)"):
                    # Graf oluştur
                    graph = st.session_state.builder.build_from_text(input_text)
                    st.session_state.graph = graph
                    
                    # Kısıt kontrolü
                    violations = st.session_state.solver.check_graph(graph)
                    st.session_state.violations = violations
                    
                st.success("✅ Analiz tamamlandı! Aşağıdaki sekmeleri inceleyin.")
                st.balloons()
            else:
                st.warning("⚠️ Lütfen bir metin girin.")
    
    with col2:
        st.markdown("## 📊 Graf Görselleştirme")
        
        # Graf çizgi açıklaması
        st.markdown("""
        <div style="background:#f0f4f8; padding:12px; border-radius:10px; margin-bottom:15px; border:2px solid #cbd5e0;">
            <div style="font-weight:bold; margin-bottom:8px; color:#2d3748;">🔗 Çizgi Renkleri:</div>
            <div style="display:flex; flex-wrap:wrap; gap:10px;">
                <span style="background:#3182ce; color:white; padding:4px 10px; border-radius:15px; font-size:0.85rem;">🔵 performs = Eylem yapar</span>
                <span style="background:#e53e3e; color:white; padding:4px 10px; border-radius:15px; font-size:0.85rem;">🔴 causes = Duruma yol açar</span>
                <span style="background:#38a169; color:white; padding:4px 10px; border-radius:15px; font-size:0.85rem;">🟢 has_state = Durumda</span>
                <span style="background:#805ad5; color:white; padding:4px 10px; border-radius:15px; font-size:0.85rem;">🟣 precedes = Öncesinde olur</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.graph:
            fig = visualize_graph(st.session_state.graph)
            st.pyplot(fig)
            plt.close(fig)
            
            # Graf özet açıklaması
            st.markdown("""
            <div style="background:#e6fffa; padding:10px; border-radius:8px; border-left:4px solid #38b2ac; color:#234e52;">
                <strong>📖 Nasıl Okunur?</strong><br>
                • <strong>Mavi daireler</strong> = Varlıklar (Ali, Ayşe...)<br>
                • <strong>Turuncu daireler</strong> = Olaylar (koştu, öldü...)<br>
                • <strong>Yeşil/Kırmızı daireler</strong> = Durumlar (yorgun, ölü...)<br>
                • <strong>Mor çizgiler (precedes)</strong> = Zamansal sıra (önce → sonra)
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("👆 Analiz başlatmak için metin girin ve 'Analiz Et' butonuna tıklayın.")
    
    # Sonuçlar
    if st.session_state.graph:
        st.markdown("---")
        
        # Tabs ile organize et
        tab1, tab2, tab3 = st.tabs(["🔤 Morfoloji", "📊 Graf Detayları", "⚖️ Kısıtlar"])
        
        with tab1:
            display_morphology_analysis(input_text)
        
        with tab2:
            display_graph_info(st.session_state.graph)
        
        with tab3:
            display_violations(st.session_state.violations)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align:center; background:#f7fafc; padding:1.5rem; border-radius:10px; margin-top:2rem;">
        <div style="font-size:1.2rem; font-weight:bold; color:#2d3748; margin-bottom:8px;">
            🎓 MESG - Morfoloji Destekli Olay-Durum Grafiği
        </div>
        <div style="color:#718096;">
            Türkçe Metinlerde Zamansal Tutarlılık Kontrolü
        </div>
        <div style="margin-top:10px;">
            <a href="https://github.com/fillopisyu/mesg-temporal-consistency" 
               target="_blank" 
               style="color:#667eea; text-decoration:none; font-weight:bold;">
               ⭐ GitHub Repository
            </a>
        </div>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

