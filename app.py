import os
import streamlit as st
import pandas as pd
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from src.data_loader import load_colleges, find_best_match, get_college_card
from src.responder import compose_local_response, compose_ai_response
from src.web_sources import guess_sources

load_dotenv()

st.set_page_config(page_title="College Info Chatbot", page_icon="🎓", layout="centered")

# Load data once (optional reference)
if "colleges_df" not in st.session_state:
	st.session_state.colleges_df = load_colleges()

df = st.session_state.colleges_df

st.title("🎓 College Info Chatbot")
st.caption("Type a college name. Gemini will generate the information. Optionally view local matches.")

with st.sidebar:
	st.header("Settings")
	show_local = st.toggle("Also show local dataset matches", value=False)
	st.divider()
	st.markdown("Data: {} colleges loaded".format(len(df)))

query = st.text_input("Enter a college name", placeholder="e.g., Birla Institute of Technology, Mesra")


def render_ai_answer(user_query: str):
	sources = guess_sources(user_query)
	card = {
		"name": user_query,
		"city": "",
		"state": "",
		"country": "",
		"ranking": "",
		"tuition": "",
		"website": sources.get("official", ""),
		"description": "",
	}
	with st.container(border=True):
		st.subheader(user_query)
		if sources.get("official") or sources.get("wikipedia"):
			links_html = []
			if sources.get("official"):
				links_html.append(f"<a href='{sources['official']}' target='_blank' rel='noopener'>Official site ↗</a>")
			if sources.get("wikipedia"):
				links_html.append(f"<a href='{sources['wikipedia']}' target='_blank' rel='noopener'>Wikipedia ↗</a>")
			st.markdown("Verified links: " + " | ".join(links_html), unsafe_allow_html=True)
		st.markdown("---")
		text = compose_ai_response(card, user_query, sources=sources)
		if text and not text.startswith("__ERROR__"):
			st.markdown("**AI Answer**")
			st.write(text)
		else:
			err = (text or "__ERROR__ Unknown error").replace("__ERROR__", "").strip()
			st.error("AI error: " + err)

		with st.expander("Leave feedback", expanded=False):
			rating = st.slider("Rating", 1, 5, 4, key=f"rating_ai")
			comment = st.text_area("Comments", placeholder="Was this helpful? Any missing info?", key=f"comment_ai")
			if st.button("Submit Feedback", key=f"fb_ai"):
				feedback_path = Path("feedback.csv")
				record = {
					"timestamp": datetime.utcnow().isoformat(),
					"college_id": "",
					"college_name": user_query,
					"query": user_query,
					"rating": rating,
					"comment": comment,
				}
				if feedback_path.exists():
					pd.DataFrame([record]).to_csv(feedback_path, mode="a", header=False, index=False)
				else:
					pd.DataFrame([record]).to_csv(feedback_path, index=False)
				st.success("Thanks for your feedback!")


def render_local_matches(user_query: str):
	matches = find_best_match(user_query, df, limit=3)
	if not matches:
		st.info("No local matches found in the sample dataset.")
		return
	st.markdown("### Optional: Local dataset matches")
	for idx, score in matches:
		row = df.iloc[idx]
		card = get_college_card(row)
		with st.container(border=True):
			st.subheader(card["name"])
			location = ", ".join([x for x in [card["city"], card["state"], card["country"]] if x])
			if location:
				st.write(location)
			if card.get("website"):
				st.write(f"Website: {card['website']}")
			if card.get("description"):
				st.write(card["description"])
			st.caption("This section uses the small local dataset bundled with the app.")


if query:
	render_ai_answer(query)
	if show_local:
		render_local_matches(query)
else:
	st.info("Start by typing a college name above.")
