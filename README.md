# 🌿 Plant Leaf Health & Disease Advisor (AI/ML Hackathon Project)

An end-to-end, locally running AI application that accepts **live photos from your webcam** or uploaded leaf images, classifies **plant diseases**, calculates **dryness/vitality metrics**, and provides **treatment advice**.

---

## 🚀 Step-by-Step Setup Guide in VS Code

### Step 1: Open the Project in VS Code
1. Open **Visual Studio Code**.
2. Click **File -> Open Folder...** and select `PlantAdviser` (`c:\Users\Avinash\hackathon\PlantAdviser`).

### Step 2: Open the Integrated Terminal
- Press ``Ctrl + ` `` (Ctrl + Backtick) or go to **Terminal -> New Terminal** at the top menu.

### Step 3: Create & Activate a Python Virtual Environment
Run the following commands in the terminal:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```
*(If PowerShell says script execution is disabled, you can run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and then run the activate command again).*

### Step 4: Install Required Libraries
```powershell
pip install -r requirements.txt
```

### Step 5: Run the Application Locally
```powershell
streamlit run app.py
```

Streamlit will launch a local server and automatically open your default browser at:
`http://localhost:8501`

---

## 🎯 How It Works

1. **Pre-trained Vision AI Model**:
   - Uses `linkan/plant-disease-classification` (Vision Transformer ViT fine-tuned on the PlantVillage dataset with 38 plant and disease classes).
   - Downloads automatically into your local Hugging Face cache on the first launch, running inference completely offline/locally thereafter.

2. **Leaf Dryness & Vitality Heuristics**:
   - `analyzer.py` calculates the distribution of healthy green chlorophyll vs. necrotic brown tissue vs. chlorosis (yellowing) to compute a **Dryness Severity Score (0-100%)**.

3. **Live Camera & Upload**:
   - Streamlit provides `st.camera_input`, enabling you to take live photos with your laptop webcam directly in the browser during hackathon judging.
