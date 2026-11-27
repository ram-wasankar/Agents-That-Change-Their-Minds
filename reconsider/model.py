from functools import lru_cache
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent.parent


@lru_cache(maxsize=1)
def topic_model():
    examples = json.loads((ROOT / "data/routing_examples.json").read_text())
    pairs = [(text, label) for label, texts in examples.items() for text in texts]
    model = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)),
                          LogisticRegression(C=16, random_state=0))
    return model.fit([p[0] for p in pairs], [p[1] for p in pairs])


@lru_cache(maxsize=512)
def classify(text):
    model = topic_model()
    scores = model.predict_proba([text])[0]
    return str(model.classes_[scores.argmax()]) if scores.max() >= .50 else None


@lru_cache(maxsize=512)
def nearest(query, documents):
    """Ordinary TF-IDF search over the documents available at query time."""
    if not documents:
        return None
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform([text for _, text in documents])
    scores = (matrix @ vec.transform([query]).T).toarray().ravel()
    return documents[int(scores.argmax())][0]
