"""QA Automation AI - Automated Test Case Generator & Bug Predictor"""

__version__ = "1.0.0"
__author__ = "QA Engineering Team"

from src.test_generator import TestCaseGenerator
from src.risk_classifier import RiskClassifier
from src.diff_parser import DiffParser

__all__ = ["TestCaseGenerator", "RiskClassifier", "DiffParser"]
