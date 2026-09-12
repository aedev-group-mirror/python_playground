

NAME_TO_CHECK = 'ae-system'


# noinspection PyFromFutureImport
# from __future__ import annotations

import gzip
import re
import sys
import urllib.request

from dataclasses import dataclass
from difflib import SequenceMatcher
from html.parser import HTMLParser

import requests

from packaging.utils import canonicalize_name

from nameisok.core import get_status_package_cli


# ################################ chatGPT  ##################################################################


PYPI_SIMPLE_URL = "https://pypi.org/simple/"
TIMEOUT = 20


@dataclass
class Candidate:
    original: str
    normalized: str
    score: float


def fetch_all_project_names() -> list[str]:
    """
    Downloads and parses the PyPI simple index.
    """
    req = urllib.request.Request(
        PYPI_SIMPLE_URL,
        headers={"Accept-Encoding": "gzip"},
    )

    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)

    html = raw.decode("utf-8", errors="ignore")

    # Extract anchor text: <a href="...">project-name</a>
    names = re.findall(r">([^<]+)</a>", html)
    return names


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()


def token_overlap(a: str, b: str) -> float:
    ta = set(a.split("-"))
    tb = set(b.split("-"))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def score_name(target: str, other: str) -> float:
    """
    Combine multiple heuristics into a single score [0..1]
    """
    if target == other:
        return 1.0

    sim = similarity(target, other)
    overlap = token_overlap(target, other)

    # prefix/suffix boost (common PyPI rejection pattern)
    prefix = 1.0 if other.startswith(target) or target.startswith(other) else 0.0

    # length penalty (short names are more collision-prone)
    length_penalty = 1.0 - min(len(target), len(other)) / max(len(target), len(other))

    score = (
        0.5 * sim +
        0.3 * overlap +
        0.2 * prefix
    )

    # slightly increase risk for very short names
    if len(target) <= 8:
        score += 0.05

    # reduce score if names differ strongly in length
    score -= 0.1 * length_penalty

    return max(0.0, min(1.0, score))


def classify(score: float) -> str:
    if score >= 0.85:
        return "HIGH"
    elif score >= 0.65:
        return "MEDIUM"
    else:
        return "LOW"


def find_similar(target_name: str, limit: int = 20) -> list[Candidate]:
    normalized_target = canonicalize_name(target_name)

    print(f"Target:        {target_name}")
    print(f"Normalized:    {normalized_target}")
    print("Fetching PyPI index... (this may take a few seconds)")

    names = fetch_all_project_names()

    candidates: list[Candidate] = []

    for name in names:
        norm = canonicalize_name(name)

        # quick prefilter to reduce cost
        if normalized_target[0] != norm[0]:
            continue

        score = score_name(normalized_target, norm)

        if score >= 0.5:
            candidates.append(Candidate(name, norm, score))

    candidates.sort(key=lambda c: c.score, reverse=True)
    return candidates[:limit]


def main(target: str) -> int:
    results = find_similar(target)

    print("\nTop similar package names:\n")

    for c in results:
        risk = classify(c.score)
        print(f"{risk:6}  {c.score:.3f}  {c.original}  ({c.normalized})")

    print("\nInterpretation:")
    print("HIGH   → Very likely rejection")
    print("MEDIUM → Possible rejection")
    print("LOW    → Probably safe")

    return 0


# claude ################################################################################################


def normalize_pip_name(name: str) -> str:
    """Normalize a package name per PEP 503: lowercase and collapse separators to hyphens."""
    return re.sub(r"[-_.]+", "-", name).lower()


class SimpleIndexParser(HTMLParser):
    """Minimal parser to extract package names from PyPI Simple Index HTML."""
    def __init__(self):
        super().__init__()
        self.names: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for attr, val in attrs:
                if attr == "href" and val:
                    # href is like /simple/package-name/
                    parts = val.strip("/").split("/")
                    if parts:
                        self.names.append(parts[-1])


def _fetch_all_names(index_url: str) -> list[str]:
    """Download and parse the Simple Index, returning all normalized package names."""
    resp = requests.get(index_url, timeout=30)
    resp.raise_for_status()
    parser = SimpleIndexParser()
    parser.feed(resp.text)
    return [normalize_pip_name(n) for n in parser.names]


def _similarity(a: str, b: str) -> float:
    """
    Composite similarity score combining:
      - SequenceMatcher ratio (character-level similarity)
      - A boost when one name is a prefix/suffix of the other
      - A boost for shared tokens (split on '-')
    Returns a value in [0, 1].
    """
    ratio = SequenceMatcher(None, a, b).ratio()

    # Prefix/suffix containment boost
    containment = 0.0
    if a in b or b in a:
        containment = 0.15

    # Shared token boost
    tokens_a = set(a.split("-"))
    tokens_b = set(b.split("-"))
    if tokens_a and tokens_b:
        _token_overlap = len(tokens_a & tokens_b) / max(len(tokens_a), len(tokens_b))
        token_boost = _token_overlap * 0.1
    else:
        token_boost = 0.0

    return min(ratio + containment + token_boost, 1.0)


def claude_pypi_name_taken_check(pip_name: str) -> None:
    """
    Check whether a normalized PyPI package name is already taken or would
    be rejected as too similar to an existing package.

    Prints to console a list of similar package names found on PyPI and
    TestPyPI, each with a reject-probability score between 0 (no risk) and
    1 (certain conflict).

    Args:
        pip_name: The candidate package name (will be normalized internally).
    """
    registries = {
        "PyPI":     "https://pypi.org/simple/",
        "TestPyPI": "https://test.pypi.org/simple/",
    }
    # Score thresholds
    exact_threshold = 1.00   # normalized names are identical
    reject_threshold = 0.85   # PyPI will very likely reject
    warn_threshold = 0.70   # worth a manual look
    min_display_score = 0.60   # don't bother printing below this

    candidate = normalize_pip_name(pip_name)
    print(f"\n{'='*60}")
    print(f"  Candidate name : '{pip_name}'  →  normalized: '{candidate}'")
    print(f"{'='*60}\n")

    for registry_name, index_url in registries.items():
        print(f"[{registry_name}]  Fetching package index from {index_url} …")
        try:
            all_names = _fetch_all_names(index_url)
        except Exception as exc:
            print(f"  ⚠️  Could not fetch index: {exc}\n")
            continue

        print(f"  {len(all_names):,} packages found. Scoring similarity …\n")

        # Score every package name, keep those above display threshold
        scored: list[tuple[float, str]] = []
        for existing in all_names:
            score = _similarity(candidate, existing)
            if score >= min_display_score:
                scored.append((score, existing))

        # Sort descending by score
        scored.sort(key=lambda x: x[0], reverse=True)

        if not scored:
            print(f"  ✅  No similar names found — '{candidate}' looks safe.\n")
            continue

        # Print results table
        # col_w = max(len(name) for _, name in scored) + 2
        header = f"  {'Score':>6}  {'Risk':12}  {'Package name'}"
        print(header)
        print("  " + "-" * (len(header) - 2))

        for score, name in scored:
            if score >= exact_threshold:
                risk_label = "🔴 EXACT"
            elif score >= reject_threshold:
                risk_label = "🔴 REJECT"
            elif score >= warn_threshold:
                risk_label = "🟡 WARN"
            else:
                risk_label = "🟢 LOW"

            print(f"  {score:>6.3f}  {risk_label:12}  {name}")

        print()

        # Summary verdict
        top_score, top_name = scored[0]
        if top_score >= exact_threshold:
            print(f"  ❌  EXACT MATCH — '{top_name}' already exists. Upload will be rejected.\n")
        elif top_score >= reject_threshold:
            print(f"  ❌  HIGH RISK — '{top_name}' is very similar. Upload will likely be rejected.\n")
        elif top_score >= warn_threshold:
            print(f"  ⚠️   MODERATE RISK — '{top_name}' is somewhat similar. Consider renaming.\n")
        else:
            print(f"  ✅  LOW RISK — no closely matching names found.\n")


# gemini ################################################################################################


def gemini_pypi_name_taken_check(pip_name: str):
    """
    Checks if a package name is taken or too similar on PyPI and TestPyPI.
    """
    # 1. Normalize the input name (PEP 503)
    normalized_input = re.sub(r"[-_.]+", "-", pip_name).lower()

    def ultra_normalize(raw_name: str) -> str:
        """PyPI's similarity logic: removes separators and swaps 'look-alike' characters."""
        raw_name = raw_name.lower()
        raw_name = re.sub(r'[.-_]', '', raw_name)  # Remove all separators
        raw_name = re.sub(r'[liI]', '1', raw_name)  # Treat l, i, I as 1
        raw_name = re.sub(r'[oO]', '0', raw_name)  # Treat o, O as 0
        return raw_name

    ultra_input = ultra_normalize(normalized_input)

    # Repositories to check
    repos = {
        "PyPI": "https://pypi.org",
        "TestPyPI": "https://test.pypi.org"
    }

    print(f"--- Checking name: '{pip_name}' (Normalized: '{normalized_input}') ---")

    for repo_name, base_url in repos.items():
        print(f"Fetching index from {repo_name}...")
        try:
            # Use PEP 691 JSON API for speed and efficiency
            headers = {"Accept": "application/vnd.pypi.simple.v1+json"}
            response = requests.get(f"{base_url}/simple/", headers=headers, timeout=15)
            response.raise_for_status()

            projects = [p['name'] for p in response.json().get('projects', [])]
            similar_found = []

            for proj in projects:
                norm_proj = re.sub(r"[-_.]+", "-", proj).lower()

                # Check 1: Exact Normalized Match
                if norm_proj == normalized_input:
                    similar_found.append((proj, 1.0, "Exact Match/Collision"))
                    continue

                # Check 2: Ultra-normalized Match (PyPI's proximity rejection)
                if ultra_normalize(proj) == ultra_input:
                    similar_found.append((proj, 0.95, "Ultra-normalized Collision"))
                    continue

                # Check 3: Fuzzy Similarity (Levenshtein-based)
                # We only report high-probability matches to avoid noise
                score = SequenceMatcher(None, normalized_input, norm_proj).ratio()
                if score > 0.8:
                    similar_found.append((proj, round(score, 2), "High Similarity"))

            # Sort by score descending
            similar_found.sort(key=lambda x: x[1], reverse=True)

            if not similar_found:
                print(f"✅ No conflicts found on {repo_name}.")
            else:
                print(f"⚠️ Conflicts/Similarities found on {repo_name}:")
                for name, score, reason in similar_found[:10]:  # Top 10
                    print(f"   - {name.ljust(20)} | Score: {score} | Reason: {reason}")

        except Exception as e:
            print(f"❌ Error checking {repo_name}: {e}")

    print("\nCheck complete.")


#######################################################################################################


print("===== chatGPT-script =============================================================================")
if exit_code := main(NAME_TO_CHECK):
    sys.exit(exit_code)
print()
print()

print("===== Claude-script =============================================================================")
claude_pypi_name_taken_check(NAME_TO_CHECK)
print()
print()

print("===== Gemini-script =============================================================================")
gemini_pypi_name_taken_check(NAME_TO_CHECK)
print()
print()

print("===== nameisok =============================================================================")
get_status_package_cli(NAME_TO_CHECK)
print()
