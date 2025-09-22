from typing import Dict, Optional
import os

import google.generativeai as genai

SYSTEM_PROMPT = (
	"You are a reliable college information assistant. "
	"Return comprehensive, structured, and factual profiles of colleges in clear Markdown. "
	"Prioritize concrete details (names of fests/events, approximate dates/months, curriculum patterns, typical ranking positions, placement stats with year/source). "
	"Use provided links for grounding when possible. Never fabricate specifics; if unknown after reasonable effort, write 'Unknown' and suggest how to verify. "
	"Prefer recent and commonly accepted facts. Use concise bullets under section headings."
)

# Fallback to the provided key if env var isn't set (note: avoid committing real keys in production)
_DEFAULT_GEMINI_KEY = os.getenv("GEMINI_API_KEY") or "AIzaSyBiVd1LXk0OJYe5LfTwF3b72idcbAXa3WY"


def compose_local_response(card: Dict[str, str], user_query: str) -> str:
	lines = []
	lines.append(f"College: {card.get('name', 'Unknown')}")
	city = card.get("city", "")
	state = card.get("state", "")
	loc = ", ".join([p for p in [city, state, card.get("country", "")] if p])
	if loc:
		lines.append(f"Location: {loc}")
	ranking = card.get("ranking")
	if ranking and ranking != "nan":
		lines.append(f"Ranking: {ranking}")
	tuition = card.get("tuition")
	if tuition and tuition != "nan":
		lines.append(f"Approx. Tuition: {tuition}")
	website = card.get("website")
	if website and website != "nan":
		lines.append(f"Website: {website}")
	desc = card.get("description")
	if desc and desc != "nan":
		lines.append("")
		lines.append(desc)
	return "\n".join(lines)


def _generate_with_model(model_name: str, prompt: str) -> str:
	model = genai.GenerativeModel(model_name)
	resp = model.generate_content(prompt)
	return resp.text.strip() if hasattr(resp, "text") else ""


def compose_ai_response(card: Dict[str, str], user_query: str, sources: Optional[Dict[str, str]] = None) -> Optional[str]:
	api_key = _DEFAULT_GEMINI_KEY
	if not api_key:
		return "__ERROR__ Missing GEMINI_API_KEY"
	sources = sources or {}
	try:
		genai.configure(api_key=api_key)
		college_name = card.get("name", user_query) or user_query
		source_text = "\n\nKnown links (use for grounding; do not invent URLs):\n"
		if sources.get("official"):
			source_text += "- Official website: " + sources["official"] + "\n"
		if sources.get("wikipedia"):
			source_text += "- Wikipedia: " + sources["wikipedia"] + "\n"
		prompt = (
			SYSTEM_PROMPT + "\n\n" +
			"Create a comprehensive profile for: '" + college_name + "'. "
			"If multiple institutions share this name, pick the most likely in India first, otherwise the globally most known, and state your assumption. "
			"Use the links below for grounding where possible." +
			source_text +
			"\nStructure the answer using these sections (use Markdown headings and bullets):\n\n"
			"## Overview\n- Also known as (aliases)\n- Established\n- Type (public/private/deemed)\n\n"
			"## Location\n- City, State, Country\n- Campus(s)\n\n"
			"## Accreditation & Affiliations\n\n"
			"## Programs & Departments\n- UG/PG/Doctoral highlights\n- Popular branches\n\n"
			"## Curriculum Highlights\n- Semesters/credit system\n- Signature courses/specializations\n\n"
			"## Admissions\n- Entrance exams / criteria\n- Typical timelines\n\n"
			"## Fees & Scholarships\n- Approx. tuition range (latest known, with year/source if possible)\n- Scholarships/financial aid\n\n"
			"## Rankings & Ratings\n- Recent notable rankings (source, year)\n- Student review sentiment (cite platform if known)\n\n"
			"## Placements\n- Key recruiters\n- Median/average package (latest known, with year/source)\n\n"
			"## Fests & Events\n- Annual cultural fest(s) with names and usual month\n- Technical fest(s) with names and usual month\n- Major conferences, hackathons, clubs & societies\n\n"
			"## Facilities\n- Hostels, labs, libraries, sports, innovation centers\n\n"
			"## Notable Alumni\n\n"
			"## Contact & Official Links\n- Website\n- Important portals (admissions, placements)\n\n"
			"## Sources\n- Provide links where confidently known; otherwise say 'Verify via official website'.\n\n"
			"If any item cannot be verified from the provided links or common knowledge, explicitly write 'Unknown'."
		)
		# Try pro first, then flash as fallback
		try:
			text = _generate_with_model("gemini-1.5-pro", prompt)
			if text:
				return text
		except Exception as e:
			pass
		text = _generate_with_model("gemini-1.5-flash", prompt)
		return text or "__ERROR__ Empty response from Gemini"
	except Exception as e:
		return f"__ERROR__ {e}"
