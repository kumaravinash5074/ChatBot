import pandas as pd
from pathlib import Path
from rapidfuzz import process, fuzz
from typing import List, Dict, Optional, Tuple

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "colleges.csv"


def load_colleges(csv_path: Optional[Path] = None) -> pd.DataFrame:
	path = csv_path or DATA_PATH
	df = pd.read_csv(path)
	# Normalize for search convenience
	df["name_norm"] = df["name"].str.lower().str.strip()
	df["city_norm"] = df["city"].str.lower().str.strip()
	df["state_norm"] = df["state"].str.lower().str.strip()
	return df


def find_best_match(query: str, df: pd.DataFrame, limit: int = 5) -> List[Tuple[int, float]]:
	"""
	Return indices and scores for best fuzzy matches against name and city/state.
	"""
	if not query:
		return []
	choices = df["name_norm"].tolist()
	results = process.extract(query.lower(), choices, scorer=fuzz.WRatio, limit=limit)
	# results: List[(choice, score, index)] — we only need index and score
	return [(idx, float(score)) for _, score, idx in results]


def get_college_card(row: pd.Series) -> Dict[str, str]:
	return {
		"name": str(row.get("name", "")),
		"city": str(row.get("city", "")),
		"state": str(row.get("state", "")),
		"country": str(row.get("country", "")),
		"ranking": str(row.get("ranking", "")),
		"tuition": str(row.get("tuition", "")),
		"website": str(row.get("website", "")),
		"description": str(row.get("description", "")),
	}
