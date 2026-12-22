"""SarkariEligibility Engine — explainable government-scheme eligibility.

Simplified educational rules; always verify officially before applying.
"""
from .engine import DISCLAIMER, document_checklist, evaluate, format_report
from .schemes import PROFILE_FIELDS, SCHEMES

__all__ = ["DISCLAIMER", "PROFILE_FIELDS", "SCHEMES",
           "document_checklist", "evaluate", "format_report"]
__version__ = "0.1.0"
