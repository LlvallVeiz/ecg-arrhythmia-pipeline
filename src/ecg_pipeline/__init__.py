"""Educational synthetic ECG arrhythmia-screening pipeline.

This package is for research and teaching on generated signals.  It is not a
medical device and does not diagnose arrhythmia in people.
"""

from .config import AnalysisConfig, GeneratorConfig, NoiseConfig
from .generator import GeneratedECG, generate_ecg, preset_scenarios
from .pipeline import AnalysisResult, analyze_generated, analyze_signal

__all__ = [
    "AnalysisConfig",
    "AnalysisResult",
    "GeneratedECG",
    "GeneratorConfig",
    "NoiseConfig",
    "analyze_generated",
    "analyze_signal",
    "generate_ecg",
    "preset_scenarios",
]

__version__ = "1.0.0"
