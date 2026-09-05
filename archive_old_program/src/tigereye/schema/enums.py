"""Controlled vocabularies. Adding a value requires a code change and a test update —
deliberately, so vocabularies cannot drift silently across a multi-year project.

See docs/03_metadata_schema.md.
"""

from __future__ import annotations

from enum import Enum


class StrEnum(str, Enum):
    """3.10-compatible string enum (``enum.StrEnum`` is 3.11+)."""

    def __str__(self) -> str:  # noqa: D105
        return str(self.value)

    @classmethod
    def values(cls) -> list[str]:
        return [m.value for m in cls]

    @classmethod
    def has(cls, value: object) -> bool:
        return isinstance(value, str) and value in cls.values()


class Regime(StrEnum):
    """The three data regimes. Never mix them silently — see docs/00 §0."""

    FIGURE = "figure"                    # R1: publication figures
    VOLUMETRIC_PUBLIC = "volumetric_public"  # R2: IXI/OASIS/OpenNeuro/ADNI...
    CLINICAL = "clinical"                # R3: hospital DICOM (primary endpoint)


class Source(StrEnum):
    PMC = "pmc"
    RADIOPAEDIA = "radiopaedia"
    JOURNAL = "journal"
    IXI = "ixi"
    OASIS = "oasis"
    OPENNEURO = "openneuro"
    ADNI = "adni"
    PPMI = "ppmi"
    FOURRTNI = "4rtni"
    CLINICAL = "clinical"
    SYNTHETIC = "synthetic"
    OTHER = "other"


class Sequence(StrEnum):
    T1 = "T1"
    T1CE = "T1CE"
    T2 = "T2"
    FLAIR = "FLAIR"
    T2STAR = "T2STAR"
    SWI = "SWI"
    QSM = "QSM"
    PD = "PD"
    DWI = "DWI"
    ADC = "ADC"
    UNKNOWN = "unknown"


#: Sequences on which an Eye-of-the-Tiger call is meaningful (docs/03 validation rule 2).
EOT_ELIGIBLE_SEQUENCES = frozenset(
    {Sequence.T2.value, Sequence.FLAIR.value, Sequence.T2STAR.value, Sequence.PD.value}
)
#: Iron-sensitive sequences annotated on the separate SWI/QSM scale (docs/04 §1.3).
IRON_SEQUENCES = frozenset({Sequence.SWI.value, Sequence.QSM.value, Sequence.T2STAR.value})


class Plane(StrEnum):
    AXIAL = "axial"
    CORONAL = "coronal"
    SAGITTAL = "sagittal"
    THREED = "3d"
    UNKNOWN = "unknown"


class SliceLevel(StrEnum):
    PALLIDAL = "pallidal"
    ABOVE = "above"
    BELOW = "below"
    UNKNOWN = "unknown"


class Diagnosis(StrEnum):
    PKAN_CLASSIC = "pkan_classic"
    PKAN_ATYPICAL = "pkan_atypical"
    NBIA_OTHER = "nbia_other"
    HEALTHY = "healthy"
    PARKINSON = "parkinson"
    MSA = "msa"
    PSP = "psp"
    HUNTINGTON = "huntington"
    WILSON = "wilson"
    CBD = "cbd"
    NEUROFERRITINOPATHY = "neuroferritinopathy"
    CO_POISONING = "co_poisoning"
    OTHER_BG = "other_bg"
    UNKNOWN = "unknown"


PKAN_DIAGNOSES = frozenset({Diagnosis.PKAN_CLASSIC.value, Diagnosis.PKAN_ATYPICAL.value})
#: Conditions in which an EoT-like appearance has been reported (docs/04 §1.1).
MIMIC_DIAGNOSES = frozenset(
    {
        Diagnosis.MSA.value,
        Diagnosis.PSP.value,
        Diagnosis.CBD.value,
        Diagnosis.NEUROFERRITINOPATHY.value,
        Diagnosis.WILSON.value,
        Diagnosis.CO_POISONING.value,
        Diagnosis.NBIA_OTHER.value,
    }
)


class DiagnosisCertainty(StrEnum):
    GENETIC_CONFIRMED = "genetic_confirmed"
    CLINICAL_DEFINITE = "clinical_definite"
    CLINICAL_PROBABLE = "clinical_probable"
    REPORTED_ONLY = "reported_only"
    UNKNOWN = "unknown"


class Pank2Status(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NOT_TESTED = "not_tested"
    UNKNOWN = "unknown"


class Sex(StrEnum):
    M = "M"
    F = "F"
    OTHER = "other"
    UNKNOWN = "unknown"


class TernaryLabel(StrEnum):
    """Labels are ternary + unknown: forcing binary too early destroys information."""

    POSITIVE = "1"
    NEGATIVE = "0"
    EQUIVOCAL = "equivocal"
    UNKNOWN = "unknown"


class LabelSource(StrEnum):
    CAPTION = "caption"
    RADIOLOGIST_R1 = "radiologist_r1"
    RADIOLOGIST_R2 = "radiologist_r2"
    RADIOLOGIST_R3 = "radiologist_r3"
    CONSENSUS = "consensus"
    GENETIC_AND_RADIOLOGIST = "genetic+radiologist"
    HEADER = "header"
    CLASSIFIER = "classifier"


class SplitRole(StrEnum):
    DEV = "dev"
    CALIBRATION = "calibration"
    EXTERNAL_LOCKED = "external_locked"
    READER_STUDY = "reader_study"
    EXCLUDED = "excluded"


class QCFlag(StrEnum):
    BLURRY = "blurry"
    LOW_RES = "low_res"
    COLOUR_OVERLAY = "colour_overlay"
    DUPLICATE = "duplicate"
    NOT_BRAIN = "not_brain"
    WRONG_PLANE = "wrong_plane"
    HEAVY_ARTIFACT = "heavy_artifact"
    CROPPED_GP = "cropped_gp"


class AnnotationBurnType(StrEnum):
    ARROW = "arrow"
    LETTER = "letter"
    TEXT = "text"
    RULER = "ruler"
    CROSSHAIR = "crosshair"
    ROI_OUTLINE = "roi_outline"
    NONE = "none"


class Structure(StrEnum):
    GP_LEFT = "gp_left"
    GP_RIGHT = "gp_right"
    RIM_LEFT = "rim_left"
    RIM_RIGHT = "rim_right"
    CORE_LEFT = "core_left"
    CORE_RIGHT = "core_right"
    ARROW = "arrow"


class EotGrade(StrEnum):
    """Ordinal grade from docs/04 §1. Grade 1 (iron only, no ring) is the key distractor."""

    ABSENT = "0"
    IRON_ONLY = "1"
    EQUIVOCAL = "2"
    DEFINITE = "3"
    CLASSIC = "4"


#: Licences under which a derived image may be redistributed (docs/11 §1).
REDISTRIBUTABLE_LICENCES = frozenset(
    {
        "CC0-1.0",
        "CC-BY-3.0",
        "CC-BY-4.0",
        "CC-BY-SA-3.0",
        "CC-BY-SA-4.0",
        "CC-BY-NC-3.0",
        "CC-BY-NC-4.0",
        "CC-BY-NC-SA-3.0",
        "CC-BY-NC-SA-4.0",
        "publisher-permission",
    }
)
#: Substrings that unconditionally block redistribution.
NON_REDISTRIBUTABLE_PATTERNS = ("-ND-", "restricted-dua", "all-rights-reserved", "unknown")
