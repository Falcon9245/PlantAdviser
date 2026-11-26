"""
Plant Leaf Health & Disease Advisor Engine
Uses pre-trained vision model on the PlantVillage dataset (surgeonwz/plant-village)
Includes deep pathological profiles (pathogen, transmission, early/advanced symptoms,
chemical & organic treatment, preventive cultural practices) and color-spectrum heuristics.
"""

import numpy as np
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification
import torch

MODEL_NAME = "surgeonwz/plant-village"

class PlantHealthAnalyzer:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.processor = None
        self._load_model()

    def _load_model(self):
        try:
            self.processor = AutoImageProcessor.from_pretrained(MODEL_NAME)
            self.model = AutoModelForImageClassification.from_pretrained(MODEL_NAME).to(self.device)
            self.model.eval()
        except Exception as e:
            print(f"Error loading model {MODEL_NAME}: {e}")

    def analyze_dryness_and_chlorosis(self, image: Image.Image):
        """
        Calculates leaf dryness, browning, yellowing, and green freshness ratio.
        """
        img_rgb = image.convert("RGB")
        img_np = np.array(img_rgb).astype(float)

        r = img_np[:, :, 0]
        g = img_np[:, :, 1]
        b = img_np[:, :, 2]

        total_pixels = img_np.shape[0] * img_np.shape[1]

        # Masks for physiological symptoms
        green_mask = (g > r * 1.05) & (g > b * 1.05) & (g > 40)
        brown_mask = (r > 60) & (g > 30) & (b < 100) & (r > g) & ((r - b) > 30)
        yellow_mask = (r > 130) & (g > 130) & (b < 100) & (abs(r - g) < 40)

        green_ratio = float(np.sum(green_mask) / total_pixels) * 100
        brown_ratio = float(np.sum(brown_mask) / total_pixels) * 100
        yellow_ratio = float(np.sum(yellow_mask) / total_pixels) * 100

        dryness_score = min(100.0, round(brown_ratio * 2.5 + yellow_ratio * 0.8, 1))

        if dryness_score < 15:
            dryness_status = "Turgid & Hydrated"
            severity_badge = "Optimal"
            badge_color = "#2d6a4f"
            hydration_advice = "Plant cellular turgor pressure is optimal. Soil moisture levels are well-balanced."
        elif dryness_score < 40:
            dryness_status = "Mild Hydration Stress / Sunburn"
            severity_badge = "Moderate"
            badge_color = "#e76f51"
            hydration_advice = "Signs of mild dehydration or high transpiration. Water the root zone deeply and avoid intense noon glare."
        else:
            dryness_status = "Severe Desiccation & Necrosis"
            severity_badge = "Critical"
            badge_color = "#d90429"
            hydration_advice = "Extensive cell death and dehydration detected. Check for root rot, severe drought, or intense heat shock."

        return {
            "dryness_score": dryness_score,
            "dryness_status": dryness_status,
            "severity_badge": severity_badge,
            "badge_color": badge_color,
            "greenness_percentage": round(green_ratio, 1),
            "browning_percentage": round(brown_ratio, 1),
            "yellowing_percentage": round(yellow_ratio, 1),
            "hydration_advice": hydration_advice
        }

    def predict_disease(self, image: Image.Image, top_k: int = 4):
        """
        Runs neural inference to detect plant disease and identifies plant species & condition.
        """
        if self.model is None or self.processor is None:
            return {
                "success": False,
                "error": "AI model not initialized. Check model cache."
            }

        inputs = self.processor(images=image, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]

        top_indices = torch.topk(probs, k=top_k).indices.tolist()
        top_probs = torch.topk(probs, k=top_k).values.tolist()

        results = []
        for idx, prob in zip(top_indices, top_probs):
            raw_label = self.model.config.id2label[idx]
            clean_label = raw_label.replace("___", " - ").replace("_", " ")
            is_healthy = "healthy" in clean_label.lower()
            results.append({
                "raw_label": raw_label,
                "label": clean_label,
                "confidence": round(prob * 100, 2),
                "is_healthy": is_healthy
            })

        top_prediction = results[0]
        deep_explanation = self._get_detailed_pathology(top_prediction["label"], top_prediction["is_healthy"])

        return {
            "success": True,
            "top_prediction": top_prediction,
            "all_predictions": results,
            "deep_explanation": deep_explanation
        }

    def _get_detailed_pathology(self, label: str, is_healthy: bool):
        """
        Returns rich in-depth plant pathology, causes, biological vector,
        symptom timeline, organic treatment, chemical intervention, and prevention steps.
        """
        if is_healthy:
            return {
                "disease_name": "Healthy Specimen (No Pathogen Detected)",
                "pathogen_type": "None (Pristine Plant Tissue)",
                "severity_level": "None (Grade A)",
                "biological_cause": "Intact cuticle, chloroplast density is high, and no infectious microbial colonizations were observed on the epidermal layer.",
                "symptoms_breakdown": {
                    "early_stage": "Uniform green leaf blade with crisp margin edges.",
                    "advanced_stage": "No chlorotic halos, necrotic lesions, or sporulation clusters.",
                    "vulnerable_organs": "Foliage, petiole, and veins are functioning properly."
                },
                "treatment_plan": {
                    "organic_remedy": "Apply preventative foliar seaweed extract or compost tea once a month to boost natural systemic resistance.",
                    "chemical_remedy": "None required. Chemical pesticides should not be applied to healthy foliage.",
                    "soil_water_management": "Maintain standard watering at the base of the plant; ensure container has adequate drainage."
                },
                "preventive_practices": [
                    "Ensure 6-8 hours of species-appropriate sunlight.",
                    "Maintain good air circulation between adjacent foliage.",
                    "Sanitize pruning shears before trimming other plants."
                ]
            }

        lbl = label.lower()

        if "blight" in lbl:
            is_early = "early" in lbl
            return {
                "disease_name": "Early Blight (Alternaria solani)" if is_early else "Late Blight (Phytophthora infestans)",
                "pathogen_type": "Fungal Ascomycete / Oomycete Pathogen",
                "severity_level": "High - Rapidly Destructive",
                "biological_cause": "Thrives under persistent leaf wetness (relative humidity > 90% and moderate temperatures 18-24°C). Spores disperse via wind splash and overhead irrigation droplets.",
                "symptoms_breakdown": {
                    "early_stage": "Concentric rings resembling 'bullseye' target patterns with chlorotic yellow margins on older lower leaves.",
                    "advanced_stage": "Rapid defoliation, dark water-soaked lesions spreading across petioles and stems, eventual collapse of foliage canopy.",
                    "vulnerable_organs": "Lower leaves first, advancing upward to fruit and main vascular stems."
                },
                "treatment_plan": {
                    "organic_remedy": "Prune all diseased foliage immediately into a disposable bag (do not compost). Spray bio-fungicide Bacillus subtilis or copper octanoate.",
                    "chemical_remedy": "Apply chlorothalonil, mancozeb, or azoxystrobin foliar spray at 7-10 day intervals during damp weather.",
                    "soil_water_management": "Switch strictly to drip or basin irrigation. Never wet foliage in evening hours."
                },
                "preventive_practices": [
                    "Mulch base of plant with straw to prevent fungal soil spores splashing onto lower leaves.",
                    "Practice 3-year crop rotation with non-solanaceous plants.",
                    "Stake and prune lower suckers to maximize airflow."
                ]
            }

        elif "rust" in lbl:
            return {
                "disease_name": "Rust Fungus (Puccinia / Gymnosporangium spp.)",
                "pathogen_type": "Obligate Biotrophic Basidiomycete Fungus",
                "severity_level": "Medium to High",
                "biological_cause": "Spore germination driven by prolonged dew or dampness on leaf surface. Rust fungi sap nutrients directly from leaf mesophyll cells.",
                "symptoms_breakdown": {
                    "early_stage": "Pale chlorotic flecks on the upper leaf surface.",
                    "advanced_stage": "Raised powdery pustules erupting on leaf undersides, releasing orange, yellow, or brick-red spores; leaves curl, desiccate, and drop prematurely.",
                    "vulnerable_organs": "Underside of leaves, young stems, and developing calyxes."
                },
                "treatment_plan": {
                    "organic_remedy": "Dust or spray micronized wettable sulfur or neem oil extract. Remove heavily infected leaves using alcohol-sterilized tools.",
                    "chemical_remedy": "Apply systemic fungicides such as myclobutanil, propiconazole, or tebuconazole at first sign of pustule emergence.",
                    "soil_water_management": "Ensure leaves dry quickly in the morning; avoid overhead sprinkler heads."
                },
                "preventive_practices": [
                    "Choose rust-resistant cultivars where available.",
                    "Space plantings generously to decrease localized humidity.",
                    "Rake and burn/discard all fallen leaves in autumn."
                ]
            }

        elif "scab" in lbl:
            return {
                "disease_name": "Apple / Plant Scab (Venturia inaequalis)",
                "pathogen_type": "Ascomycete Fungal Pathogen",
                "severity_level": "Moderate - Aesthetic & Yield Limiting",
                "biological_cause": "Overwinters in fallen infected leaf litter. Primary ascospore release occurs in spring rainfall cycles, infecting expanding young tissue.",
                "symptoms_breakdown": {
                    "early_stage": "Velvety, olive-green to dull dark brown spots with indistinct, feathery borders.",
                    "advanced_stage": "Lesions become raised, corky, and scab-like. Leaves twist, puckered, turn yellow, and drop prematurely in midsummer.",
                    "vulnerable_organs": "Leaf blades, blossoms, sepals, and young developing fruit."
                },
                "treatment_plan": {
                    "organic_remedy": "Apply sulfur or lime sulfur sprays just before rain events during bud break and leaf flush.",
                    "chemical_remedy": "Apply captan, kresoxim-methyl, or flusilazole in accordance with local agricultural guidelines.",
                    "soil_water_management": "Water only at the root perimeter; avoid moisture stagnation."
                },
                "preventive_practices": [
                    "Thoroughly clean and shred or dispose of leaf litter in fall to disrupt the primary fungal overwintering cycle.",
                    "Prune canopy annually to facilitate wind penetration.",
                    "Plant scab-resistant cultivars."
                ]
            }

        elif "mildew" in lbl:
            return {
                "disease_name": "Powdery / Downy Mildew (Erysiphales / Peronosporaceae)",
                "pathogen_type": "Specialized Fungal Pathogen",
                "severity_level": "Medium - Weakens Vigor",
                "biological_cause": "Spreads rapidly in warm, dry climates with high relative humidity and low direct UV exposure.",
                "symptoms_breakdown": {
                    "early_stage": "Circular white talcum-powder-like patches on upper surface of leaves.",
                    "advanced_stage": "Patches coalesce into a dense fungal felt covering the whole leaf; leaves turn yellow, curl upward, and dry out like parchment.",
                    "vulnerable_organs": "Upper leaf surface, shoots, flower buds, and tender growth tips."
                },
                "treatment_plan": {
                    "organic_remedy": "Spray with potassium bicarbonate or diluted milk solution (40% milk, 60% water) in direct sunlight; works as an effective natural antiseptic.",
                    "chemical_remedy": "Use triadimefon, triflumizole, or horticultural oil spray.",
                    "soil_water_management": "Maintain uniform soil hydration without waterlogging roots."
                },
                "preventive_practices": [
                    "Relocate plant to an area receiving ample direct morning sunlight.",
                    "Do not apply excessive nitrogen fertilizer, which forces vulnerable soft succulent growth.",
                    "Thin out dense inner branches."
                ]
            }

        elif "spot" in lbl:
            return {
                "disease_name": "Cercospora / Septoria Leaf Spot",
                "pathogen_type": "Fungal / Bacterial Complex",
                "severity_level": "Medium",
                "biological_cause": "Warm temperatures (20-28°C) accompanied by frequent rains or high splash dispersal from overhead sprinkler irrigation.",
                "symptoms_breakdown": {
                    "early_stage": "Small water-soaked circular pinhead spots with dark purple or brown borders.",
                    "advanced_stage": "Centers of spots turn papery grey or tan and drop out, creating a 'shot-hole' appearance. Leaves turn chlorotic and shed.",
                    "vulnerable_organs": "Older mature leaves in the lower canopy."
                },
                "treatment_plan": {
                    "organic_remedy": "Copper hydroxide or liquid copper octanoate sprayed onto top and bottom leaf surfaces.",
                    "chemical_remedy": "Broad-spectrum fungicides containing chlorothalonil or thiophanate-methyl.",
                    "soil_water_management": "Water at ground level. Apply 2 inches of clean mulch around plant base."
                },
                "preventive_practices": [
                    "Sanitize gardening tools with 70% isopropyl alcohol.",
                    "Avoid touching foliage when plants are wet with morning dew.",
                    "Remove and destroy severely spotted lower leaves."
                ]
            }

        elif "virus" in lbl or "mosaic" in lbl or "curl" in lbl:
            return {
                "disease_name": "Viral Infection (Mosaic / Yellow Leaf Curl Virus)",
                "pathogen_type": "Plant Virus (Begomovirus / Tobamovirus)",
                "severity_level": "Very High - Systemic & Incurable",
                "biological_cause": "Vector-transmitted by piercing-sucking insect pests (Bemisia tabaci whiteflies, aphids, thrips) or mechanical transmission through sap contact.",
                "symptoms_breakdown": {
                    "early_stage": "Light green and yellow mosaic mottling, shoe-stringing of leaves, leaf puckering.",
                    "advanced_stage": "Severe stunting, upward leaf cupping, rigid brittle texture, flower abortion, and failed fruit set.",
                    "vulnerable_organs": "Entire plant vascular system (phloem)."
                },
                "treatment_plan": {
                    "organic_remedy": "There is NO chemical cure for plant viruses. Heavily affected plants must be culled and destroyed to safeguard other crops.",
                    "chemical_remedy": "Target insect vectors: Apply dinotefuran, imidacloprid, or pyrethroids to suppress whitefly/aphid populations.",
                    "soil_water_management": "Keep soil moist to reduce stress on unaffected neighboring plants."
                },
                "preventive_practices": [
                    "Erect fine insect-exclusion netting (50-mesh).",
                    "Hang yellow sticky cards to trap vector insects early.",
                    "Disinfect pruners in trisodium phosphate or milk solution when handling solanaceous plants."
                ]
            }

        else:
            return {
                "disease_name": f"Pathological Symptom: {label}",
                "pathogen_type": "Pathogenic Microorganism / Abiotic Syndrome",
                "severity_level": "Moderate to High",
                "biological_cause": "Microbial infection or nutrient stress disrupting leaf photosynthesis and tissue integrity.",
                "symptoms_breakdown": {
                    "early_stage": "Discoloration, chlorotic margins, and localized tissue softening.",
                    "advanced_stage": "Expanding necrotic patches, tissue dry-out, and premature leaf shedding.",
                    "vulnerable_organs": "Photosynthetic leaf tissue and stem joints."
                },
                "treatment_plan": {
                    "organic_remedy": "Remove visibly infected tissue, apply broad-spectrum organic copper soap or neem oil spray.",
                    "chemical_remedy": "Apply balanced systemic fungicide and micronutrient foliar spray (zinc, magnesium, iron).",
                    "soil_water_management": "Verify soil pH (6.0-6.8) and ensure prompt drainage."
                },
                "preventive_practices": [
                    "Inspect underleaf areas weekly.",
                    "Quarantine newly purchased plants for 14 days before placing near current garden collection.",
                    "Sterilize potting soil and pots before reuse."
                ]
            }
