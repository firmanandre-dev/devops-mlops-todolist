"""
classifier.py - Pipeline TF-IDF + Multinomial Naive Bayes ringan untuk MLOps.
Mendukung training, evaluasi train/test split, inferensi, dan serialisasi model.
"""

from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import math
import os
import re
from typing import Iterable

TOKEN_PATTERN = re.compile(r"[a-z0-9]+")
STOPWORDS = frozenset({
    "di", "ke", "dari", "dan", "yang", "untuk", "dengan", "atau", "pada",
    "ini", "itu", "saat", "karena", "agar", "the", "and", "to", "for",
    "in", "on", "of", "a", "an",
})


def tokenize(text: str) -> list[str]:
    """Normalisasi teks menjadi token alfanumerik non-stopword."""
    raw = TOKEN_PATTERN.findall(text.lower())
    filtered = [tok for tok in raw if tok not in STOPWORDS and len(tok) > 1]
    return filtered if filtered else raw


class NaiveBayesHead:
    """Head klasifikasi teks berbasis TF-IDF + Multinomial Naive Bayes."""

    def __init__(self, alpha: float = 0.3):
        self.alpha = alpha
        self.classes: list[str] = []
        self.class_log_priors: dict[str, float] = {}
        self.idf: dict[str, float] = {}
        self.feature_log_probs: dict[str, dict[str, float]] = {}
        self.default_log_probs: dict[str, float] = {}

    def fit(self, texts: list[str], labels: list[str]) -> None:
        """Latih model Naive Bayes dengan pembobotan TF-IDF."""
        doc_count = len(texts)
        tokenized_docs = [tokenize(t) for t in texts]
        self._build_idf(tokenized_docs, doc_count)

        class_counts = Counter(labels)
        self.classes = sorted(class_counts.keys())
        vocab = set(self.idf.keys())
        vocab_size = max(len(vocab), 1)

        tfidf_sums: dict[str, defaultdict[str, float]] = {
            c: defaultdict(float) for c in self.classes
        }
        class_totals: dict[str, float] = {c: 0.0 for c in self.classes}

        for tokens, label in zip(tokenized_docs, labels):
            tf = Counter(tokens)
            for token, count in tf.items():
                weight = count * self.idf.get(token, 1.0)
                tfidf_sums[label][token] += weight
                class_totals[label] += weight

        for c in self.classes:
            self.class_log_priors[c] = math.log(class_counts[c] / doc_count)
            denom = class_totals[c] + self.alpha * vocab_size
            self.default_log_probs[c] = math.log(self.alpha / denom)
            self.feature_log_probs[c] = {
                token: math.log((tfidf_sums[c].get(token, 0.0) + self.alpha) / denom)
                for token in vocab
            }

    def _build_idf(self, tokenized_docs: list[list[str]], doc_count: int) -> None:
        df: Counter[str] = Counter()
        for tokens in tokenized_docs:
            df.update(set(tokens))
        self.idf = {
            token: math.log((1.0 + doc_count) / (1.0 + freq)) + 1.0
            for token, freq in df.items()
        }

    def predict_proba(self, text: str) -> dict[str, float]:
        """Hitung probabilitas posterior tiap kelas untuk input teks."""
        if not self.classes:
            return {}
        tokens = tokenize(text)
        tf = Counter(tokens)
        scores: dict[str, float] = {}
        for c in self.classes:
            score = self.class_log_priors[c]
            log_probs = self.feature_log_probs[c]
            default_lp = self.default_log_probs[c]
            for token, count in tf.items():
                if token in self.idf:
                    weight = count * self.idf[token]
                    score += weight * log_probs.get(token, default_lp)
            scores[c] = score

        max_score = max(scores.values())
        exp_scores = {c: math.exp(s - max_score) for c, s in scores.items()}
        total = sum(exp_scores.values())
        return {c: exp_scores[c] / total for c in self.classes}

    def predict(self, text: str) -> tuple[str, float]:
        """Prediksi kelas terbaik beserta confidence score."""
        probs = self.predict_proba(text)
        if not probs:
            return "Umum", 0.0
        best_label = max(probs, key=probs.get)
        return best_label, probs[best_label]

    def to_dict(self) -> dict:
        """Serialisasi parameter model ke dictionary."""
        return {
            "alpha": self.alpha,
            "classes": self.classes,
            "class_log_priors": self.class_log_priors,
            "idf": self.idf,
            "feature_log_probs": self.feature_log_probs,
            "default_log_probs": self.default_log_probs,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "NaiveBayesHead":
        """Muat parameter model dari dictionary."""
        head = cls(alpha=float(data.get("alpha", 0.3)))
        head.classes = list(data["classes"])
        head.class_log_priors = dict(data["class_log_priors"])
        head.idf = dict(data["idf"])
        head.feature_log_probs = dict(data["feature_log_probs"])
        head.default_log_probs = dict(data["default_log_probs"])
        return head


class TaskClassifierModel:
    """Model gabungan untuk memprediksi kategori dan prioritas tugas."""

    def __init__(self):
        self.category_head = NaiveBayesHead(alpha=0.3)
        self.priority_head = NaiveBayesHead(alpha=0.3)
        self.version = "v1.0.0"
        self.metrics: dict = {}

    def train(
        self,
        samples: Iterable[tuple[str, str, str]],
        version: str = "v1.0.0",
    ) -> dict:
        """Latih kedua head model dan evaluasi akurasi menggunakan holdout split."""
        sample_list = list(samples)
        cat_train, cat_eval = _stratified_split(sample_list, key_idx=1)
        pri_train, pri_eval = _stratified_split(sample_list, key_idx=2)

        eval_cat_head = NaiveBayesHead(alpha=0.3)
        eval_pri_head = NaiveBayesHead(alpha=0.3)
        eval_cat_head.fit([s[0] for s in cat_train], [s[1] for s in cat_train])
        eval_pri_head.fit([s[0] for s in pri_train], [s[2] for s in pri_train])

        cat_acc = _evaluate_accuracy(eval_cat_head, [(s[0], s[1]) for s in cat_eval])
        pri_acc = _evaluate_accuracy(eval_pri_head, [(s[0], s[2]) for s in pri_eval])

        all_texts = [s[0] for s in sample_list]
        self.category_head.fit(all_texts, [s[1] for s in sample_list])
        self.priority_head.fit(all_texts, [s[2] for s in sample_list])
        self.version = version
        self.metrics = {
            "version": version,
            "total_samples": len(sample_list),
            "train_samples": len(cat_train),
            "eval_samples": len(cat_eval),
            "category_accuracy": round(cat_acc, 4),
            "priority_accuracy": round(pri_acc, 4),
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        return self.metrics

    def predict(self, title: str) -> dict:
        """Prediksi kategori, prioritas, dan confidence gabungan."""
        category, cat_conf = self.category_head.predict(title)
        priority, pri_conf = self.priority_head.predict(title)
        confidence = round((cat_conf + pri_conf) / 2.0, 4)
        return {
            "category": category,
            "priority": priority,
            "category_confidence": round(cat_conf, 4),
            "priority_confidence": round(pri_conf, 4),
            "confidence": confidence,
            "model_version": self.version,
        }

    def save(self, artifact_path: str) -> None:
        """Simpan model artifact dan metrik evaluasi ke file JSON."""
        os.makedirs(os.path.dirname(artifact_path), exist_ok=True)
        payload = {
            "version": self.version,
            "metrics": self.metrics,
            "category_head": self.category_head.to_dict(),
            "priority_head": self.priority_head.to_dict(),
        }
        with open(artifact_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, artifact_path: str) -> "TaskClassifierModel":
        """Muat model artifact dari file JSON."""
        with open(artifact_path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        model = cls()
        model.version = payload.get("version", "v1.0.0")
        model.metrics = payload.get("metrics", {})
        model.category_head = NaiveBayesHead.from_dict(payload["category_head"])
        model.priority_head = NaiveBayesHead.from_dict(payload["priority_head"])
        return model


def _stratified_split(
    samples: list[tuple[str, str, str]],
    key_idx: int = 1,
) -> tuple[list[tuple[str, str, str]], list[tuple[str, str, str]]]:
    """Bagi dataset secara stratified per label (item ke-3 tiap kelas ke eval)."""
    by_label: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for sample in samples:
        by_label[sample[key_idx]].append(sample)

    train_set: list[tuple[str, str, str]] = []
    eval_set: list[tuple[str, str, str]] = []
    for label in sorted(by_label.keys()):
        for idx, item in enumerate(by_label[label]):
            if idx % 5 == 2:
                eval_set.append(item)
            else:
                train_set.append(item)
    if not eval_set:
        eval_set = samples[:1]
    return train_set, eval_set


def _evaluate_accuracy(head: NaiveBayesHead, pairs: list[tuple[str, str]]) -> float:
    """Hitung akurasi klasifikasi pada eval set."""
    if not pairs:
        return 0.0
    correct = sum(1 for text, target in pairs if head.predict(text)[0] == target)
    return correct / len(pairs)
