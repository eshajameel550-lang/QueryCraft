import re
from typing import List

try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    from nltk.tokenize import word_tokenize

    try:
        _STOPWORDS = set(stopwords.words("english"))
    except LookupError:
        nltk.download("stopwords", quiet=True)
        _STOPWORDS = set(stopwords.words("english"))

    try:
        _LEMMATIZER = WordNetLemmatizer()
        _LEMMATIZER.lemmatize("running")
    except LookupError:
        nltk.download("wordnet", quiet=True)
        nltk.download("omw-wordnet", quiet=True)
        _LEMMATIZER = WordNetLemmatizer()

    try:
        word_tokenize("test sentence")
        _USE_NLTK = True
    except LookupError:
        nltk.download("punkt", quiet=True)
        nltk.download("punkt_tab", quiet=True)
        _USE_NLTK = True
except Exception:
    _USE_NLTK = False
    _STOPWORDS = {
        "a", "an", "the", "is", "are", "was", "were", "to", "of", "in",
        "on", "for", "with", "at", "by", "from", "and", "or", "your", "my"
    }
    _LEMMATIZER = None


def tokenize_text(text: str) -> List[str]:
    """Tokenize text into clean word tokens."""
    if not text:
        return []

    if _USE_NLTK:
        tokens = word_tokenize(text)
    else:
        tokens = text.split()

    return [t for t in tokens if t.isalnum()]


def preprocess_text(text: str, remove_stopwords: bool = False) -> str:
    """
    Clean and normalize text for FAQ matching:
    1. Lowercase text
    2. Remove unwanted punctuation/special characters (keep letters, numbers, spaces)
    3. Tokenize and optionally remove stopwords / lemmatize
    4. Join back into a clean normalized string
    """
    if not text or not isinstance(text, str):
        return ""

    cleaned = text.lower().strip()
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()

    tokens = tokenize_text(cleaned)

    processed_tokens: List[str] = []
    for token in tokens:
        if remove_stopwords and token in _STOPWORDS:
            continue
        if _LEMMATIZER is not None:
            token = _LEMMATIZER.lemmatize(token)
        processed_tokens.append(token)

    return " ".join(processed_tokens)