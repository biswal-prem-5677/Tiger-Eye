"""Tiger-Eye-AI: automatic detection of the Eye-of-the-Tiger sign in brain MRI (PKAN/NBIA).

Layering (import direction is strictly downward):

    schema  ->  acquisition / curation  ->  preprocessing  ->  roi
            ->  data  ->  models  ->  train  ->  eval / uncertainty / explain
            ->  reporting / serve / dashboard

`config` and `paths` are leaves that everything may import.
"""

__version__ = "0.1.0"

RESEARCH_USE_ONLY = True
DISCLAIMER = (
    "Tiger-Eye-AI is a research tool. It is not a medical device, has no regulatory "
    "clearance, and must not be used to make clinical decisions."
)

__all__ = ["__version__", "RESEARCH_USE_ONLY", "DISCLAIMER"]
