"""
Mock Analysis Service for Testing Without OpenAI Credits

This service provides realistic mock responses for pharmaceutical analysis
when OpenAI API is not available or has insufficient quota.
"""
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)


class MockAnalysisService:
    """Mock service that simulates OpenAI responses for testing."""
    
    def analyze_pharmaceutical_text(self, text: str) -> Dict[str, Any]:
        """Mock pharmaceutical text analysis."""
        logger.info(f"[DEMO MODE] Analyzing text: {text[:50]}...")
        
        # Extract basic information from text
        text_lower = text.lower()
        
        entities = {}
        keywords = []
        
        # Simple entity extraction
        if "paracetamol" in text_lower or "acetaminophen" in text_lower:
            entities["drug_names"] = ["Paracetamol"]
            keywords.append("analgesic")
        if "ibuprofen" in text_lower:
            entities["drug_names"] = ["Ibuprofen"]
            keywords.append("anti-inflammatory")
        if "aspirin" in text_lower:
            entities["drug_names"] = ["Aspirin"]
            keywords.append("antiplatelet")
        
        # Extract dosages
        import re
        dosages = re.findall(r'\d+\s*mg', text_lower)
        if dosages:
            entities["dosages"] = dosages
        
        # Extract manufacturers
        if "pharmaco" in text_lower:
            entities["manufacturers"] = ["PharmaCorp"]
        if "medipharm" in text_lower:
            entities["manufacturers"] = ["MediPharm"]
        
        summary = f"Analysis of pharmaceutical product: {text[:100]}..."
        
        return {
            "entities": entities,
            "keywords": keywords,
            "summary": summary,
            "raw_analysis": f"[DEMO MODE] This is a mock analysis. The product appears to be a pharmaceutical preparation. {summary}"
        }
    
    def extract_pharmaceutical_entities(self, text: str) -> List[Dict[str, Any]]:
        """Mock entity extraction."""
        logger.info(f"[DEMO MODE] Extracting entities from: {text[:50]}...")
        
        entities = []
        text_lower = text.lower()
        
        # Drug names
        if "paracetamol" in text_lower:
            entities.append({"type": "drug_name", "text": "Paracetamol", "confidence": 0.95})
        if "ibuprofen" in text_lower:
            entities.append({"type": "drug_name", "text": "Ibuprofen", "confidence": 0.95})
        if "aspirin" in text_lower:
            entities.append({"type": "drug_name", "text": "Aspirin", "confidence": 0.95})
        
        # Dosages
        import re
        dosages = re.findall(r'(\d+)\s*mg', text_lower)
        for dosage in dosages:
            entities.append({"type": "dosage", "text": f"{dosage}mg", "confidence": 0.90})
        
        # Manufacturers
        if "pharmaco" in text_lower:
            entities.append({"type": "manufacturer", "text": "PharmaCorp", "confidence": 0.85})
        if "medipharm" in text_lower:
            entities.append({"type": "manufacturer", "text": "MediPharm", "confidence": 0.85})
        
        # Indications
        if "pain" in text_lower:
            entities.append({"type": "indication", "text": "pain relief", "confidence": 0.80})
        if "inflammation" in text_lower:
            entities.append({"type": "indication", "text": "inflammation", "confidence": 0.80})
        if "fever" in text_lower:
            entities.append({"type": "indication", "text": "fever reduction", "confidence": 0.80})
        
        return entities
    
    def compare_products(self, product1_text: str, product2_text: str) -> Dict[str, Any]:
        """Mock product comparison."""
        logger.info(f"[DEMO MODE] Comparing products")
        
        # Simple similarity calculation
        words1 = set(product1_text.lower().split())
        words2 = set(product2_text.lower().split())
        
        common_words = words1.intersection(words2)
        total_words = words1.union(words2)
        
        similarity_score = int((len(common_words) / len(total_words)) * 100) if total_words else 0
        
        # Check for same ingredients
        same_ingredient = any(drug in product1_text.lower() and drug in product2_text.lower() 
                            for drug in ["paracetamol", "ibuprofen", "aspirin"])
        
        # Check for same dosage
        import re
        dosages1 = re.findall(r'\d+\s*mg', product1_text.lower())
        dosages2 = re.findall(r'\d+\s*mg', product2_text.lower())
        same_dosage = bool(set(dosages1).intersection(set(dosages2)))
        
        # Determine confusion risk
        if similarity_score > 70:
            confusion_risk = "high"
        elif similarity_score > 40:
            confusion_risk = "medium"
        else:
            confusion_risk = "low"
        
        return {
            "similarity_score": similarity_score,
            "same_ingredient": same_ingredient,
            "same_dosage": same_dosage,
            "same_manufacturer": False,
            "same_indication": "pain" in product1_text.lower() and "pain" in product2_text.lower(),
            "differences": ["Different brand names", "Different packaging"],
            "confusion_risk": confusion_risk,
            "raw_comparison": f"[DEMO MODE] Products show {similarity_score}% similarity with {confusion_risk} confusion risk.",
            "analysis": f"Comparison shows {similarity_score}% similarity between products."
        }
    
    def classify_product(self, text: str) -> Dict[str, Any]:
        """Mock product classification."""
        logger.info(f"[DEMO MODE] Classifying product")
        
        text_lower = text.lower()
        
        # Determine category
        if "vitamin" in text_lower or "supplement" in text_lower:
            category = "Dietary supplement"
            confidence = 0.90
        elif any(drug in text_lower for drug in ["paracetamol", "ibuprofen", "aspirin"]):
            if "prescription" in text_lower:
                category = "Prescription medication"
                confidence = 0.85
            else:
                category = "Over-the-counter (OTC)"
                confidence = 0.85
        else:
            category = "Pharmaceutical product"
            confidence = 0.70
        
        return {
            "category": category,
            "confidence": confidence,
            "reasoning": f"[DEMO MODE] Classified based on product description keywords and typical pharmaceutical categories."
        }
    
    def detect_similarity_risk(self, product1_text: str, product2_text: str) -> Dict[str, Any]:
        """Mock similarity risk detection."""
        logger.info(f"[DEMO MODE] Detecting similarity risk")
        
        # Extract product names (first word typically)
        name1 = product1_text.split(':')[0].strip() if ':' in product1_text else product1_text.split()[0]
        name2 = product2_text.split(':')[0].strip() if ':' in product2_text else product2_text.split()[0]
        
        # Calculate name similarity (simple Levenshtein-like)
        def similarity_ratio(s1, s2):
            s1, s2 = s1.lower(), s2.lower()
            if s1 == s2:
                return 100
            matches = sum(c1 == c2 for c1, c2 in zip(s1, s2))
            return int((matches / max(len(s1), len(s2))) * 100)
        
        name_similarity = similarity_ratio(name1, name2)
        
        # Determine risk level
        if name_similarity > 70:
            risk_level = "high"
            risk_score = 85
        elif name_similarity > 50:
            risk_level = "medium"
            risk_score = 60
        else:
            risk_level = "low"
            risk_score = 30
        
        concerns = []
        if name_similarity > 50:
            concerns.append("Product names are similar")
        if "same" in product1_text.lower() and "same" in product2_text.lower():
            concerns.append("Similar packaging described")
        
        recommendations = []
        if risk_level == "high":
            recommendations.append("Consider alternative product name")
            recommendations.append("Ensure distinct packaging design")
        elif risk_level == "medium":
            recommendations.append("Review packaging carefully")
            recommendations.append("Add clear differentiating features")
        else:
            recommendations.append("Acceptable similarity level")
        
        return {
            "risk_level": risk_level,
            "risk_score": risk_score,
            "name_risk": name_similarity,
            "packaging_risk": 40,
            "dosage_risk": 30,
            "concerns": concerns,
            "recommendations": recommendations,
            "analysis": f"[DEMO MODE] Risk assessment shows {risk_level} risk with score of {risk_score}/100."
        }


# Create global mock service instance
mock_service = MockAnalysisService()


# Convenience functions
def analyze_product_text_mock(text: str) -> Dict[str, Any]:
    """Analyze pharmaceutical product text using mock service."""
    return mock_service.analyze_pharmaceutical_text(text)


def extract_product_entities_mock(text: str) -> List[Dict[str, Any]]:
    """Extract pharmaceutical entities from text using mock service."""
    return mock_service.extract_pharmaceutical_entities(text)


def compare_products_mock(text1: str, text2: str) -> Dict[str, Any]:
    """Compare two pharmaceutical products using mock service."""
    return mock_service.compare_products(text1, text2)


def classify_product_mock(text: str) -> Dict[str, Any]:
    """Classify pharmaceutical product using mock service."""
    return mock_service.classify_product(text)


def detect_similarity_risk_mock(text1: str, text2: str) -> Dict[str, Any]:
    """Detect similarity risk between products using mock service."""
    return mock_service.detect_similarity_risk(text1, text2)

# Made with Bob
