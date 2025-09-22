import re
from typing import Dict
import requests


def _normalize_site(url: str) -> str:
	if not url:
		return ""
	if not re.match(r"^https?://", url):
		url = "https://" + url
	return url.rstrip("/")


def _wiki_search(title: str) -> str:
	"""Return a likely Wikipedia URL using the REST search endpoint."""
	try:
		resp = requests.get(
			"https://en.wikipedia.org/api/rest_v1/page/summary/" + requests.utils.quote(title),
			timeout=6,
		)
		if resp.ok:
			data = resp.json()
			url = data.get("content_urls", {}).get("desktop", {}).get("page")
			if url:
				return url
	except Exception:
		pass
	# Fallback to opensearch
	try:
		resp = requests.get(
			"https://en.wikipedia.org/w/api.php",
			params={
				"action": "opensearch",
				"search": title,
				"limit": 1,
				"namespace": 0,
				"format": "json",
			},
			timeout=6,
		)
		if resp.ok:
			data = resp.json()
			if len(data) >= 4 and data[3]:
				return data[3][0]
	except Exception:
		pass
	return ""


def guess_sources(college_name: str) -> Dict[str, str]:
	"""Return a couple of likely sources: official website and Wikipedia page."""
	sources = {"official": "", "wikipedia": ""}
	name = (college_name or "").strip()
	if not name:
		return sources

	# Wikipedia URL
	wiki_url = _wiki_search(name)
	if not wiki_url:
		wiki_url = _wiki_search(name + " University")
	sources["wikipedia"] = wiki_url

	# Attempt to guess an official site by common domain patterns
	candidates = [
		name.replace(" ", "").lower() + ".ac.in",
		name.replace(" ", "").lower() + ".edu",
		name.replace("University", "").replace("Institute of Technology", "iit").replace(" ", "").lower() + ".ac.in",
	]
	for url in candidates:
		try:
			probe = requests.head(_normalize_site(url), timeout=4, allow_redirects=True)
			if probe.ok:
				sources["official"] = probe.url
				break
		except Exception:
			continue

	return sources
