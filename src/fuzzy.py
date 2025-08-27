from typing import List, Dict, Any, Optional
from rapidfuzz import fuzz
from icb_loader import normalize_text

class FuzzyClassifier:

    def __init__(self, nodes: List[Dict[str, Any]], min_score: int = 0):
        self.nodes = nodes
        self.min_score = min_score


    def _best_match(self, q_norm: str) -> Optional[Dict[str, Any]]:
        best = None
        best_score = -1
        best_level = -1
        for n in self.nodes:
            cand = n.get("name_vi", "")
            s = fuzz.WRatio(q_norm, cand)
            if (s > best_score) or (s == best_score and n["level"] > best_level):
                best = n
                best_score = s
                best_level = n["level"]
        if best is None or best_score < self.min_score:
            return None
        best["_match_score"] = best_score
        return best

    def classify(self, text: str) -> Dict[str, Any]:
        q = normalize_text(text)
        if not q:
            return {
                "input": text, "normalized": q, "method": "fuzzy",
                "matched": None, "icb_level": None, "confidence": 0.0
            }

        m = self._best_match(q)
        if not m:
            return {
                "input": text, "normalized": q, "method": "fuzzy",
                "matched": None, "icb_level": None, "confidence": 0.0
            }

        # Trả về dict map theo yêu cầu
        return {
            "input": text,
            "normalized": q,
            "method": "fuzzy",
            "icb_level": m["level"],
            "confidence": round(m["_match_score"] / 100, 3),
            "icb_id": m.get("id"),
            "icb_name_vi": m.get("name_vi"),
            "icb_name_en": m.get("name_en"),

        }

    def classify_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        return [self.classify(t) for t in texts]



