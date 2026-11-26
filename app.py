import streamlit as st
from PIL import Image
from analyzer import PlantHealthAnalyzer

# Set Streamlit Page Config
st.set_page_config(
    page_title="FloraGuard AI — Botanical Pathologist",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Dark Botanical Cyberpunk / Glassmorphic CSS Theme matching the user's design
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    /* Global Reset & Base Styling */
    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background-color: #0b1512 !important;
        background-image: 
            radial-gradient(at 0% 0%, rgba(20, 50, 38, 0.6) 0px, transparent 50%),
            radial-gradient(at 100% 0%, rgba(13, 38, 30, 0.7) 0px, transparent 50%),
            radial-gradient(at 50% 100%, rgba(9, 28, 22, 0.7) 0px, transparent 60%) !important;
        color: #e2ece9 !important;
    }

    /* Streamlit Header / Toolbar cleanup */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    
    /* Custom Sidebar Dark Glassmorphism */
    section[data-testid="stSidebar"] {
        background-color: rgba(11, 23, 19, 0.95) !important;
        border-right: 1px solid rgba(46, 117, 89, 0.25) !important;
        backdrop-filter: blur(12px) !important;
    }

    /* Sidebar Logo Header */
    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 24px;
        padding-bottom: 16px;
        border-bottom: 1px solid rgba(46, 117, 89, 0.25);
    }
    .brand-icon {
        font-size: 2.2rem;
        filter: drop-shadow(0 0 12px rgba(82, 183, 136, 0.4));
    }
    .brand-title {
        font-size: 1.35rem;
        font-weight: 800;
        color: #f0fdf4;
        margin: 0;
        letter-spacing: -0.3px;
    }
    .brand-subtitle {
        font-size: 0.8rem;
        color: #74c69d;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 600;
    }

    /* Sidebar Glass Card */
    .sidebar-card {
        background: rgba(18, 36, 29, 0.65);
        border: 1px solid rgba(74, 150, 119, 0.22);
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
    }
    .sidebar-card-title {
        font-size: 0.9rem;
        font-weight: 700;
        color: #95d5b2;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .step-item {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        margin-bottom: 12px;
        font-size: 0.82rem;
        color: #c7d8d2;
        line-height: 1.45;
    }
    .step-num {
        background: rgba(45, 106, 79, 0.5);
        border: 1px solid rgba(82, 183, 136, 0.4);
        color: #d8f3dc;
        font-weight: 700;
        font-size: 0.72rem;
        width: 20px;
        height: 20px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        margin-top: 2px;
    }

    /* Hero Banner matching the uploaded screenshot */
    .hero-container {
        position: relative;
        background: linear-gradient(135deg, rgba(14, 40, 31, 0.85) 0%, rgba(18, 54, 41, 0.65) 60%, rgba(9, 29, 22, 0.9) 100%);
        border: 1px solid rgba(82, 183, 136, 0.35);
        border-radius: 18px;
        padding: 32px 36px;
        margin-bottom: 24px;
        box-shadow: 0 15px 35px rgba(4, 18, 13, 0.5), inset 0 1px 1px rgba(255, 255, 255, 0.1);
        overflow: hidden;
    }
    .hero-container::before {
        content: "";
        position: absolute;
        top: -40%;
        right: -10%;
        width: 350px;
        height: 350px;
        background: radial-gradient(circle, rgba(64, 145, 108, 0.25) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }

    .hero-header-row {
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 12px;
    }
    .hero-icon-glow {
        font-size: 2.8rem;
        filter: drop-shadow(0 0 16px rgba(82, 183, 136, 0.6));
    }
    .hero-main-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #ffffff;
        letter-spacing: -0.5px;
        margin: 0;
        line-height: 1.2;
    }
    .hero-main-title span {
        color: #52b788;
    }
    .hero-tagline {
        font-size: 1.05rem;
        color: #b7e4c7;
        margin: 0 0 20px 0;
        max-width: 850px;
        line-height: 1.5;
        font-weight: 400;
    }

    /* Badges in Hero */
    .hero-badges-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
    }
    .dark-pill-badge {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: rgba(16, 42, 33, 0.85);
        border: 1px solid rgba(82, 183, 136, 0.35);
        color: #d8f3dc;
        font-size: 0.82rem;
        font-weight: 600;
        padding: 6px 14px;
        border-radius: 20px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
    }
    .dark-pill-badge-blue {
        border-color: rgba(94, 170, 255, 0.35);
        background: rgba(18, 38, 56, 0.8);
        color: #bde0fe;
    }
    .dark-pill-badge-purple {
        border-color: rgba(181, 131, 240, 0.35);
        background: rgba(36, 25, 52, 0.8);
        color: #e0aaff;
    }

    /* Main Section Cards matching (1) Feed Leaf Specimen and (2) AI Botanical Health */
    .card-shell {
        background: rgba(14, 33, 26, 0.75);
        border: 1px solid rgba(82, 183, 136, 0.28);
        border-radius: 18px;
        padding: 24px 26px;
        height: 100%;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35);
    }
    
    .card-header-flex {
        display: flex;
        align-items: flex-start;
        gap: 14px;
        margin-bottom: 20px;
    }
    .circle-index {
        background: #2d6a4f;
        background: linear-gradient(135deg, #40916c 0%, #2d6a4f 100%);
        color: #ffffff;
        font-size: 1rem;
        font-weight: 800;
        width: 32px;
        height: 32px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        box-shadow: 0 0 12px rgba(64, 145, 108, 0.5);
    }
    .card-title-text {
        font-size: 1.22rem;
        font-weight: 700;
        color: #f1f7f4;
        margin: 0;
    }
    .card-sub-text {
        font-size: 0.85rem;
        color: #8da49b;
        margin: 4px 0 0 0;
    }

    /* Results Scanner graphic and items matching the reference photo */
    .scanner-container {
        display: flex;
        align-items: center;
        gap: 20px;
        margin-top: 15px;
        margin-bottom: 20px;
        background: rgba(9, 23, 18, 0.65);
        border: 1px solid rgba(82, 183, 136, 0.2);
        border-radius: 14px;
        padding: 18px;
    }
    .scan-reticle {
        position: relative;
        width: 110px;
        height: 110px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        background: radial-gradient(circle, rgba(45, 106, 79, 0.3) 0%, transparent 75%);
        border: 1.5px dashed rgba(82, 183, 136, 0.6);
        flex-shrink: 0;
    }
    .reticle-icon {
        font-size: 3.2rem;
        filter: drop-shadow(0 0 14px rgba(116, 198, 157, 0.8));
    }

    .scan-stats-col {
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        gap: 9px;
    }
    .stat-pill {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: rgba(18, 42, 33, 0.8);
        border: 1px solid rgba(82, 183, 136, 0.25);
        border-radius: 10px;
        padding: 8px 14px;
        font-size: 0.85rem;
    }
    .stat-label-flex {
        display: flex;
        align-items: center;
        gap: 8px;
        color: #e0ece6;
        font-weight: 500;
    }
    .stat-val-text {
        font-weight: 700;
        color: #52b788;
    }

    /* Diagnosis Alert Box */
    .diagnosis-alert {
        padding: 16px 20px;
        border-radius: 12px;
        margin-bottom: 18px;
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .diagnosis-alert-healthy {
        background: rgba(29, 66, 49, 0.65);
        border: 1px solid rgba(82, 183, 136, 0.5);
        color: #d8f3dc;
    }
    .diagnosis-alert-danger {
        background: rgba(66, 20, 24, 0.7);
        border: 1px solid rgba(239, 71, 111, 0.5);
        color: #ffccd5;
    }

    /* Streamlit tabs re-styling to match dark botanical */
    button[data-baseweb="tab"] {
        background-color: transparent !important;
        color: #8da49b !important;
        border-radius: 8px 8px 0 0 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        padding: 8px 18px !important;
        border: none !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #52b788 !important;
        border-bottom: 2px solid #52b788 !important;
        background: rgba(45, 106, 79, 0.15) !important;
    }

    /* File Uploader dark retheme */
    div[data-testid="stFileUploader"] {
        background: rgba(10, 26, 20, 0.6) !important;
        border: 1.5px dashed rgba(82, 183, 136, 0.35) !important;
        border-radius: 14px !important;
        padding: 16px !important;
    }

    /* Metrics Styling */
    div[data-testid="stMetric"] {
        background: rgba(14, 38, 29, 0.7) !important;
        border: 1px solid rgba(82, 183, 136, 0.3) !important;
        border-radius: 12px !important;
        padding: 14px 18px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important;
    }
    div[data-testid="stMetric"] label {
        color: #95d5b2 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Detail blocks in tabs */
    .detail-card-dark {
        background: rgba(12, 30, 23, 0.8);
        border: 1px solid rgba(82, 183, 136, 0.25);
        border-radius: 12px;
        padding: 18px 20px;
        margin-top: 12px;
        color: #d8f3dc;
        line-height: 1.6;
    }
    .detail-highlight {
        color: #52b788;
        font-weight: 700;
    }
    .treatment-row {
        background: rgba(19, 48, 37, 0.6);
        border-left: 4px solid #52b788;
        border-radius: 6px;
        padding: 12px 14px;
        margin-bottom: 10px;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def load_analyzer():
    return PlantHealthAnalyzer()

def main():
    # Sidebar
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-brand">
            <div class="brand-icon">🌱</div>
            <div>
                <div class="brand-title">FloraGuard <span style="color:#52b788;">AI</span></div>
                <div class="brand-subtitle">Botanical Pathologist</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="sidebar-card">
            <div class="sidebar-card-title">💡 How to test for Hackathon Judges:</div>
            <div class="step-item">
                <div class="step-num">1</div>
                <div>Choose <b>📁 Upload Image File</b> or <b>📷 Live Web Camera</b>.</div>
            </div>
            <div class="step-item">
                <div class="step-num">2</div>
                <div>Provide any leaf (healthy, dried, or diseased leaf).</div>
            </div>
            <div class="step-item">
                <div class="step-num">3</div>
                <div>Observe instant disease identification, confidence scores, and multi-layered pathology recommendations.</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="sidebar-card">
            <div class="sidebar-card-title">🔬 Model Architecture</div>
            <div style="font-size: 0.82rem; color: #b7e4c7; line-height: 1.6;">
                • <b>Deep Neural Backbone:</b><br>
                <code style="background: rgba(0,0,0,0.4); color: #74c69d; padding: 2px 6px; border-radius: 4px;">surgeonwz/plant-village</code> Vision Classifier.<br><br>
                • <b>Cellular & Color Analytics:</b><br>
                Real-time RGB leaf mask segmentation separating chlorophyll vitality, necrosis, and chlorosis.<br><br>
                • <b>Engine Runtime:</b> Local PyTorch (Offline).
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='text-align: center; color: #52b788; font-size: 0.78rem; font-weight:600;'>Powered by AI 🌿</div>", unsafe_allow_html=True)

    # Main Hero Banner matching the uploaded reference UI
    st.markdown("""
    <div class="hero-container">
        <div class="hero-header-row">
            <div class="hero-icon-glow">🌿</div>
            <div>
                <h1 class="hero-main-title">FloraGuard <span>AI</span> — Botanical Pathologist</h1>
            </div>
        </div>
        <p class="hero-tagline">Real-time plant leaf disease diagnosis, deep pathological root-cause analysis, and actionable biological treatment plans powered by on-device AI.</p>
        <div class="hero-badges-row">
            <span class="dark-pill-badge">🌱 38 Plant & Crop Classes</span>
            <span class="dark-pill-badge dark-pill-badge-blue">⚡ 100% On-Device Offline Neural Inference</span>
            <span class="dark-pill-badge dark-pill-badge-purple">💧 Spectral Dryness Index</span>
            <span class="dark-pill-badge">🧪 Pathology & Chemical Remediation</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Initialize analyzer
    with st.spinner("🌱 Initializing neural vision engine..."):
        analyzer = load_analyzer()

    col_input, col_results = st.columns([1, 1], gap="large")

    image_to_process = None

    # Card (1) Feed Leaf Specimen
    with col_input:
        st.markdown("""
        <div class="card-shell">
            <div class="card-header-flex">
                <div class="circle-index">1</div>
                <div>
                    <div class="card-title-text">Feed Leaf Specimen</div>
                    <div class="card-sub-text">Upload an image or use your camera to analyze a leaf.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        tab_upload, tab_camera = st.tabs(["📁 Upload Image File", "📷 Live Web Camera"])

        with tab_upload:
            uploaded_file = st.file_uploader(
                "Upload a clear close-up picture of the plant leaf",
                type=["jpg", "jpeg", "png", "webp"],
                help="Supports JPG, PNG, WEBP formats"
            )
            if uploaded_file is not None:
                image_to_process = Image.open(uploaded_file)
                st.image(image_to_process, caption="Uploaded Leaf Specimen", use_container_width=True)

        with tab_camera:
            camera_img = st.camera_input("Capture leaf via webcam:")
            if camera_img is not None:
                image_to_process = Image.open(camera_img)

    # Card (2) AI Botanical Health Breakdown
    with col_results:
        st.markdown("""
        <div class="card-shell">
            <div class="card-header-flex">
                <div class="circle-index">2</div>
                <div>
                    <div class="card-title-text">AI Botanical Health Breakdown</div>
                    <div class="card-sub-text">Get instant disease identification, confidence score, and treatment insights.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if image_to_process is None:
            # Idle Scanner graphics matching screenshot
            st.markdown("""
            <div class="scanner-container">
                <div class="scan-reticle">
                    <div class="reticle-icon">🌱</div>
                </div>
                <div class="scan-stats-col">
                    <div class="stat-pill">
                        <div class="stat-label-flex">
                            <span style="color:#52b788;">✔</span> Health Status
                        </div>
                        <span class="stat-val-text">Awaiting input</span>
                    </div>
                    <div class="stat-pill">
                        <div class="stat-label-flex">
                            <span style="color:#b5838d;">🛡</span> Disease Risk
                        </div>
                        <span class="stat-val-text">Ready to scan</span>
                    </div>
                    <div class="stat-pill">
                        <div class="stat-label-flex">
                            <span style="color:#64dfdf;">ℹ</span> Recommendation
                        </div>
                        <span class="stat-val-text" style="color:#64dfdf;">›</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.info("👈 Please capture a live photo or upload an image file from Section 1 to begin diagnosis.")
        else:
            with st.spinner("Neural network analyzing leaf lesions, cellular pigments, and pathogens..."):
                disease_result = analyzer.predict_disease(image_to_process)
                dryness_result = analyzer.analyze_dryness_and_chlorosis(image_to_process)

            if not disease_result.get("success", False):
                st.error(disease_result.get("error", "Error processing leaf image."))
                return

            top_pred = disease_result.get("top_prediction", {})
            deep_info = disease_result.get("deep_explanation")
            if not deep_info and hasattr(analyzer, "_get_detailed_pathology"):
                deep_info = analyzer._get_detailed_pathology(top_pred.get("label", ""), top_pred.get("is_healthy", False))
            elif not deep_info and "recommendation" in disease_result:
                rec = disease_result["recommendation"]
                deep_info = {
                    "disease_name": rec.get("status", top_pred.get("label", "Unknown Issue")),
                    "pathogen_type": "Plant Microbial Pathogen / Stress",
                    "severity_level": "Moderate",
                    "biological_cause": rec.get("summary", "Biological infection detected on leaf tissue."),
                    "symptoms_breakdown": {
                        "early_stage": "Chlorotic spots, yellowing, or edge browning.",
                        "advanced_stage": "Expanding necrotic lesions and leaf defoliation.",
                        "vulnerable_organs": "Leaf foliage and veins."
                    },
                    "treatment_plan": {
                        "organic_remedy": rec.get("action", "Apply organic neem oil or copper fungicide."),
                        "chemical_remedy": "Broad-spectrum agricultural fungicide spray.",
                        "soil_water_management": "Water only at base; avoid wetting foliage."
                    },
                    "preventive_practices": [
                        "Ensure adequate sunlight and ventilation.",
                        "Prune infected foliage with sterilized tools.",
                        "Avoid water stagnation around root zones."
                    ]
                }

            is_healthy = top_pred.get("is_healthy", False)
            conf = top_pred.get("confidence", 0)
            risk = round(100.0 - conf, 1) if is_healthy else conf

            # Reactive Top Status Banner
            if is_healthy:
                st.markdown(f"""
                <div class="diagnosis-alert diagnosis-alert-healthy">
                    <div style="font-size:2rem;">🍀</div>
                    <div>
                        <div style="font-weight:700; font-size:1.15rem;">Healthy Plant Specimen ({conf}% confidence)</div>
                        <div style="font-size:0.85rem; opacity:0.9;">Condition: <b>{top_pred.get('label')}</b> • No pathogenic colonization found</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="diagnosis-alert diagnosis-alert-danger">
                    <div style="font-size:2rem;">⚠️</div>
                    <div>
                        <div style="font-weight:700; font-size:1.15rem;">{deep_info['disease_name']} ({conf}% match)</div>
                        <div style="font-size:0.85rem; opacity:0.9;">Pathogen: <b>{deep_info['pathogen_type']}</b> • Severity: <b>{deep_info['severity_level']}</b></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Scanner Graphic populated with real AI predictions
            st.markdown(f"""
            <div class="scanner-container">
                <div class="scan-reticle">
                    <div class="reticle-icon">{'🌱' if is_healthy else '🍂'}</div>
                </div>
                <div class="scan-stats-col">
                    <div class="stat-pill">
                        <div class="stat-label-flex">
                            <span style="color:#52b788;">✔</span> Health Status
                        </div>
                        <span class="stat-val-text" style="color:{'#52b788' if is_healthy else '#ef476f'};">
                            {'Healthy Specimen' if is_healthy else 'Infection Detected'} ({conf}%)
                        </span>
                    </div>
                    <div class="stat-pill">
                        <div class="stat-label-flex">
                            <span style="color:#b5838d;">🛡</span> Disease Risk Score
                        </div>
                        <span class="stat-val-text" style="color:{'#52b788' if is_healthy else '#ef476f'};">
                            {risk}%
                        </span>
                    </div>
                    <div class="stat-pill">
                        <div class="stat-label-flex">
                            <span style="color:#64dfdf;">ℹ</span> Recommendation
                        </div>
                        <span class="stat-val-text" style="color:#64dfdf;">{deep_info['severity_level']}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Metrics
            m1, m2, m3 = st.columns(3)
            m1.metric("Dryness Severity", f"{dryness_result['dryness_score']}%", dryness_result['dryness_status'])
            m2.metric("Green Chlorophyll", f"{dryness_result['greenness_percentage']}%")
            m3.metric("Necrotic / Brown", f"{dryness_result['browning_percentage']}%")

            # Detailed Pathology Tabs
            tab_root, tab_symp, tab_cure, tab_prob = st.tabs([
                "🧪 Root Cause",
                "🔍 Symptoms",
                "🛡️ Treatment Plan",
                "📈 Probabilities"
            ])

            with tab_root:
                st.markdown(f"""
                <div class="detail-card-dark">
                    <p><span class="detail-highlight">Pathogen Classification:</span> {deep_info['pathogen_type']}</p>
                    <p><span class="detail-highlight">Biological Vector & Spread:</span> {deep_info['biological_cause']}</p>
                    <p><span class="detail-highlight">💧 Hydration Assessment:</span> {dryness_result['hydration_advice']}</p>
                </div>
                """, unsafe_allow_html=True)

            with tab_symp:
                sym = deep_info["symptoms_breakdown"]
                st.markdown(f"""
                <div class="detail-card-dark">
                    <p><span class="detail-highlight">🟡 Early Stage Symptoms:</span><br>{sym['early_stage']}</p>
                    <p><span class="detail-highlight">🔴 Advanced Stage Symptoms:</span><br>{sym['advanced_stage']}</p>
                    <p><span class="detail-highlight">🌿 Vulnerable Organs:</span> {sym['vulnerable_organs']}</p>
                </div>
                """, unsafe_allow_html=True)

            with tab_cure:
                treat = deep_info["treatment_plan"]
                st.markdown(f"""
                <div class="detail-card-dark">
                    <div class="treatment-row"><b>🌱 Organic Remedy:</b><br>{treat['organic_remedy']}</div>
                    <div class="treatment-row"><b>🧪 Chemical Spray:</b><br>{treat['chemical_remedy']}</div>
                    <div class="treatment-row"><b>💧 Soil & Irrigation:</b><br>{treat['soil_water_management']}</div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("**🛡️ Long-term Cultural Prevention Practices:**")
                for prac in deep_info["preventive_practices"]:
                    st.markdown(f"- {prac}")

            with tab_prob:
                st.markdown("**Neural Network Top Classes:**")
                for pred in disease_result["all_predictions"]:
                    c_lbl, c_bar = st.columns([2, 3])
                    with c_lbl:
                        st.write(f"**{pred['label']}**")
                    with c_bar:
                        st.progress(float(pred['confidence']) / 100.0, text=f"{pred['confidence']}%")

if __name__ == "__main__":
    main()
