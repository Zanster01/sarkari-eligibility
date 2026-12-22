"""Explainable eligibility engine.

Every scheme returns one of:
  eligible      - all known criteria pass
  check         - nothing fails, but some answers are missing (unknown)
  not_eligible  - at least one criterion fails
with a human-readable reason for every single criterion, so the user can see
*why* — not just yes/no. Missing answers never silently count as a pass.
"""
from __future__ import annotations

from .schemes import SCHEMES

DISCLAIMER = ("Simplified educational rules. Scheme criteria change and state "
              "variants differ - verify officially on myscheme.gov.in or the "
              "scheme's official portal before applying. Applying is free; "
              "never pay an agent for eligibility information.")


def _eval_criterion(criterion, profile):
    """Return (status, label) where status is pass / fail / unknown."""
    if "any_of" in criterion:
        results = [_eval_criterion(c, profile) for c in criterion["any_of"]]
        if any(s == "pass" for s, _ in results):
            return "pass", criterion["label"]
        if all(s == "fail" for s, _ in results):
            return "fail", criterion["label"]
        return "unknown", criterion["label"]

    field, op, value = criterion["field"], criterion["op"], criterion["value"]
    if field not in profile or profile[field] is None:
        return "unknown", f"{criterion['label']} (answer missing: {field})"
    actual = profile[field]
    if isinstance(actual, str):
        actual = actual.strip().lower()
    if op == "eq":
        ok = actual == value
    elif op == "in":
        ok = actual in value
    elif op == "gte":
        ok = actual >= value
    elif op == "lte":
        ok = actual <= value
    elif op == "truthy":
        ok = actual is True
    elif op == "falsy":
        ok = actual is False
    else:
        raise ValueError(f"unknown op: {op}")
    return ("pass" if ok else "fail"), criterion["label"]


def evaluate(profile, schemes=SCHEMES):
    """Evaluate a profile dict against all schemes. Eligible first."""
    results = []
    for scheme in schemes:
        checks = [_eval_criterion(c, profile) for c in scheme["criteria"]]
        if any(s == "fail" for s, _ in checks):
            status = "not_eligible"
        elif any(s == "unknown" for s, _ in checks):
            status = "check"
        else:
            status = "eligible"
        results.append({
            "id": scheme["id"], "name": scheme["name"], "level": scheme["level"],
            "benefit": scheme["benefit"], "status": status,
            "reasons": [{"result": s, "label": label} for s, label in checks],
            "documents": scheme["documents"],
        })
    order = {"eligible": 0, "check": 1, "not_eligible": 2}
    return sorted(results, key=lambda r: (order[r["status"]], r["name"]))


def document_checklist(results, documents_have=None):
    """Union of documents needed for eligible + check schemes, minus owned."""
    have = {d.strip().lower() for d in (documents_have or [])}
    needed, seen = [], set()
    for r in results:
        if r["status"] == "not_eligible":
            continue
        for doc in r["documents"]:
            if doc.lower() not in seen and doc.lower() not in have:
                seen.add(doc.lower())
                needed.append(doc)
    return needed


def format_report(profile, results):
    lines = ["SarkariEligibility report (fictional/demo profile only)",
             f"Profile: {profile}", ""]
    marks = {"eligible": "✅ ELIGIBLE", "check": "❓ CHECK (missing answers)",
             "not_eligible": "❌ NOT ELIGIBLE"}
    for r in results:
        lines.append(f"{marks[r['status']]}  {r['name']} [{r['level']}]")
        if r["status"] != "not_eligible":
            lines.append(f"    {r['benefit']}")
        for reason in r["reasons"]:
            icon = {"pass": "✓", "fail": "✗", "unknown": "?"}[reason["result"]]
            lines.append(f"    {icon} {reason['label']}")
    checklist = document_checklist(results, profile.get("documents_have"))
    lines += ["", "Document checklist (for eligible/check schemes):"]
    lines += [f"  [ ] {d}" for d in checklist] or ["  (nothing missing)"]
    lines += ["", "⚠️ " + DISCLAIMER]
    return "\n".join(lines)
