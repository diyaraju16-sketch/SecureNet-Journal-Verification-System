from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

from django.conf import settings


DATASET_BY_MODULE = {
    "tech": "technology_websites.csv",
    "engineering": "engineering_websites.csv",
    "medical": "medical_websites.csv",
    "management": "management_websites.csv",
    "arts": "art_humanities_websites.csv",
    "other": "other_websites.csv",
}


def _dataset_dir() -> Path:
    return Path(settings.BASE_DIR) / "data" / "website_datasets"


def _normalize_url(raw_input: str) -> str:
    candidate = (raw_input or "").strip()
    if not candidate:
        return ""
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://", candidate):
        candidate = f"https://{candidate}"

    try:
        parsed = urlparse(candidate)
    except Exception:
        return ""

    domain = (parsed.netloc or parsed.path).lower()
    if domain.startswith("www."):
        domain = domain[4:]
    path = parsed.path or ""
    return f"{parsed.scheme}://{domain}{path}".rstrip("/")


def _extract_features(raw_input: str) -> List[float]:
    normalized = _normalize_url(raw_input)
    if not normalized:
        normalized = (raw_input or "").strip().lower()

    parsed = urlparse(normalized if "://" in normalized else f"https://{normalized}")
    domain = (parsed.netloc or "").lower()
    path = parsed.path or ""
    full = f"{domain}{path}" if domain else normalized

    length = len(full)
    dots = full.count(".")
    hyphens = full.count("-")
    digits = sum(ch.isdigit() for ch in full)
    has_https = 1 if (parsed.scheme or "").lower() == "https" else 0
    has_at = 1 if "@" in full else 0
    has_query = 1 if (parsed.query or "") else 0
    path_depth = len([p for p in path.split("/") if p])
    suspicious_tokens = [
        "secure",
        "verify",
        "fast",
        "login",
        "certificate",
        "approval",
        "indexing",
        "payment",
        "unlock",
        "review",
    ]
    token_hits = sum(tok in full for tok in suspicious_tokens)
    tld = domain.split(".")[-1] if "." in domain else ""
    suspicious_tld = 1 if tld in {"xyz", "top", "click", "win", "biz", "ru"} else 0

    return [
        float(length),
        float(dots),
        float(hyphens),
        float(digits),
        float(has_https),
        float(has_at),
        float(has_query),
        float(path_depth),
        float(token_hits),
        float(suspicious_tld),
    ]


def _label_from_row(row: Dict[str, str]) -> int:
    site_source = (row.get("site_source") or "").strip().lower()
    detection_tag = (row.get("detection_tag") or "").strip().lower()

    if site_source == "original" or detection_tag == "legitimate":
        return 0
    return 1


def _collect_training_data(csv_path: Path) -> Tuple[List[List[float]], List[int]]:
    features: List[List[float]] = []
    labels: List[int] = []

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            url = (row.get("url") or "").strip()
            if not url:
                continue
            features.append(_extract_features(url))
            labels.append(_label_from_row(row))

    if len(features) < 2:
        raise ValueError(f"Not enough training data in {csv_path.name}")

    if len(set(labels)) < 2:
        raise ValueError(f"Dataset {csv_path.name} must contain both legitimate and fake labels")

    return features, labels


@dataclass
class ModelBundle:
    dt: Any
    rf: Any
    km: Any
    cluster_risk_map: Dict[int, float]
    dataset_name: str


@lru_cache(maxsize=8)
def load_models(module: str) -> ModelBundle:
    try:
        from sklearn.cluster import KMeans
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.tree import DecisionTreeClassifier
    except Exception as exc:
        raise RuntimeError(
            "scikit-learn is required for ML predictions. Install with: pip install scikit-learn"
        ) from exc

    module_key = (module or "").strip().lower()
    if module_key not in DATASET_BY_MODULE:
        raise ValueError(f"Unsupported module: {module}")

    csv_path = _dataset_dir() / DATASET_BY_MODULE[module_key]
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found: {csv_path}")

    X, y = _collect_training_data(csv_path)

    dt = DecisionTreeClassifier(max_depth=5, random_state=42)
    rf = RandomForestClassifier(n_estimators=120, max_depth=7, random_state=42)
    km = KMeans(n_clusters=2, n_init=12, random_state=42)

    dt.fit(X, y)
    rf.fit(X, y)
    km.fit(X)

    cluster_to_risks: Dict[int, List[int]] = {}
    for idx, cluster_id in enumerate(km.labels_):
        cluster_to_risks.setdefault(int(cluster_id), []).append(y[idx])
    cluster_risk_map = {
        cluster_id: (sum(vals) / max(len(vals), 1))
        for cluster_id, vals in cluster_to_risks.items()
    }

    return ModelBundle(
        dt=dt,
        rf=rf,
        km=km,
        cluster_risk_map=cluster_risk_map,
        dataset_name=csv_path.name,
    )


def predict(module: str, user_input: str) -> Dict[str, object]:
    model = load_models(module)
    x = _extract_features(user_input)

    dt_prob = float(model.dt.predict_proba([x])[0][1])
    rf_prob = float(model.rf.predict_proba([x])[0][1])
    cluster_id = int(model.km.predict([x])[0])
    km_prob = float(model.cluster_risk_map.get(cluster_id, 0.5))

    fake_probability = max(0.0, min(1.0, (dt_prob + rf_prob + km_prob) / 3.0))
    risk_score = int(round(fake_probability * 100))

    if risk_score <= 35:
        verdict = "original"
    elif risk_score <= 65:
        verdict = "suspicious"
    else:
        verdict = "fake"

    return {
        "risk_score": risk_score,
        "verdict": verdict,
        "algorithms": {
            "decision_tree": round(dt_prob * 100, 2),
            "random_forest": round(rf_prob * 100, 2),
            "kmeans_cluster_risk": round(km_prob * 100, 2),
        },
        "dataset": model.dataset_name,
    }
