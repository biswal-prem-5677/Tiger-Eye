"""Caption text analysis, and the keyword guesses derived from captions.

Two jobs:

1. Describe the caption corpus — word frequencies, medical terms, lengths,
   missing and duplicate captions.
2. Suggest MRI sequence and plane by keyword matching.

Everything produced here is a SUGGESTION. It is written to *_guess columns and
never to the human-owned `sequence` / `plane` columns.
"""

import re
from collections import Counter

UNKNOWN = "UNKNOWN"

# Ordinary English words that carry no information about a figure.
STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "in", "on", "at", "to", "for", "with",
    "is", "are", "was", "were", "be", "been", "by", "as", "from", "that", "this",
    "these", "those", "it", "its", "which", "show", "shows", "showing", "shown",
    "seen", "note", "noted", "case", "figure", "fig", "panel", "panels", "image",
    "images", "left", "right", "upper", "lower", "top", "bottom", "b", "c", "d",
    "e", "f", "g", "h", "arrow", "arrows", "arrowhead", "arrowheads", "white",
    "black", "red", "yellow", "blue", "green", "also", "after", "before", "both",
    "there", "has", "have", "had", "not", "no", "his", "her", "he", "she",
    "patient", "patients", "years", "year", "old", "age", "aged", "months",
}

# Order matters: the first match wins, so put the specific patterns first.
SEQUENCE_PATTERNS = [
    ("FLAIR", r"\bflair\b|fluid[- ]attenuated"),
    ("SWI", r"\bswi\b|susceptibility[- ]weighted"),
    ("QSM", r"\bqsm\b|quantitative susceptibility"),
    ("T2STAR", r"t2\s*\*|t2-star|gradient[- ]echo|\bgre\b"),
    ("T2", r"\bt2\b|t2[- ]weighted|t2wi|t2w\b"),
    ("T1", r"\bt1\b|t1[- ]weighted|t1wi|t1w\b"),
    ("DWI", r"\bdwi\b|diffusion[- ]weighted|\badc\b"),
    ("CT", r"\bct\b|computed tomograph"),
]

PLANE_PATTERNS = [
    ("AXIAL", r"\baxial\b|\btransverse\b|\btransaxial\b"),
    ("CORONAL", r"\bcoronal\b"),
    ("SAGITTAL", r"\bsagittal\b"),
]

# Terms worth counting because they tell us what the figure is actually about.
MEDICAL_TERMS = [
    "globus pallidus", "pallidal", "basal ganglia", "eye of the tiger",
    "substantia nigra", "putamen", "caudate", "thalamus", "cerebellum",
    "iron", "hypointens", "hyperintens", "atrophy", "gliosis", "calcification",
    "dystonia", "parkinsonism", "spasticity", "pkan", "pank2", "nbia",
    "neurodegeneration", "wilson", "mpan", "pla2g6", "neuroferritinopathy",
    "acanthocytosis", "brain mri", "magnetic resonance",
]

# Words that suggest the figure is NOT a brain MRI at all.
NON_MRI_TERMS = [
    "pedigree", "sequencing", "chromatogram", "electrophoresis", "western blot",
    "immunoblot", "histolog", "staining", "microscop", "flow cytometry",
    "blood smear", "fibroblast", "plasmid", "alignment", "phylogen",
    "graph", "chart", "curve", "scatter", "boxplot", "bar plot", "algorithm",
    "flowchart", "schematic", "diagram", "pathway", "timeline", "photograph",
    "radiograph", "x-ray", "ultrasound", "eeg", "ecg",
]

WORD_RE = re.compile(r"[a-z][a-z\-']{2,}")


def tokenize(text: str) -> list[str]:
    return [w for w in WORD_RE.findall(text.lower()) if w not in STOPWORDS]


def guess_sequence(caption: str) -> str:
    text = caption.lower()
    for name, pattern in SEQUENCE_PATTERNS:
        if re.search(pattern, text):
            return name
    return UNKNOWN


def guess_plane(caption: str) -> str:
    text = caption.lower()
    for name, pattern in PLANE_PATTERNS:
        if re.search(pattern, text):
            return name
    return UNKNOWN


def mentions_eot(caption: str) -> bool:
    return bool(re.search(r"eye[-\s]of[-\s]the[-\s]tiger", caption, re.I))


def mentions_pallidum(caption: str) -> bool:
    return bool(re.search(r"globus pallid|pallidal|basal ganglia", caption, re.I))


def mentions_mri(caption: str) -> bool:
    return bool(re.search(r"\bmri\b|magnetic resonance|\bt1\b|\bt2\b|flair|\bswi\b", caption, re.I))


def non_mri_hits(caption: str) -> list[str]:
    text = caption.lower()
    return [t for t in NON_MRI_TERMS if t in text]


def analyse_corpus(captions: list[str]) -> dict:
    """Frequency statistics over all captions."""
    real = [c for c in captions if c and c != UNKNOWN]
    words = Counter()
    for caption in real:
        words.update(tokenize(caption))

    joined = [c.lower() for c in real]
    medical = Counter()
    for term in MEDICAL_TERMS:
        hits = sum(1 for c in joined if term in c)
        if hits:
            medical[term] = hits

    sequences = Counter(guess_sequence(c) for c in real)
    planes = Counter(guess_plane(c) for c in real)

    lengths = [len(c) for c in real]
    duplicate_captions = Counter(joined)

    return {
        "total": len(captions),
        "with_caption": len(real),
        "missing_caption": len(captions) - len(real),
        "unique_captions": len(set(joined)),
        "duplicate_caption_groups": sum(1 for v in duplicate_captions.values() if v > 1),
        "top_words": words.most_common(40),
        "medical_terms": medical.most_common(),
        "sequences": sequences.most_common(),
        "planes": planes.most_common(),
        "length_min": min(lengths) if lengths else 0,
        "length_median": sorted(lengths)[len(lengths) // 2] if lengths else 0,
        "length_max": max(lengths) if lengths else 0,
        "lengths": lengths,
        "mentions_eot": sum(1 for c in real if mentions_eot(c)),
        "mentions_pallidum": sum(1 for c in real if mentions_pallidum(c)),
        "mentions_mri": sum(1 for c in real if mentions_mri(c)),
    }
