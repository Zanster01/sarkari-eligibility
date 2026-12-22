# SarkariEligibility Engine 🇮🇳

**Answer a few questions → which government schemes you may qualify for, with
reasons and a document checklist.**

Schemes exist, but eligibility rules are buried in PDFs — and agents charge
money for information that is free. This is a small, explainable **rules
engine** over 16 well-known central schemes (PM-KISAN, Ayushman Bharat,
Ujjwala, Mudra, e-Shram, Atal Pension, scholarships…): every yes/no comes with
the exact criteria that passed, failed, or are still unknown.

> ⚠️ **Verify officially.** Criteria here are simplified educational summaries;
> schemes change and state variants differ. Always confirm current
> eligibility, amounts and dates on
> [myscheme.gov.in](https://www.myscheme.gov.in) or the scheme's official
> portal before applying. Applying is free — never pay an agent. This project
> deliberately states **no benefit amounts or deadlines**, so nothing here can
> go stale and mislead you.

## Quick start

```bash
python3 -m sarkari_eligibility demo                              # fictional demo profile
python3 -m sarkari_eligibility check examples/profile_student.json
python3 -m sarkari_eligibility check examples/profile_farmer.json --json
python3 -m sarkari_eligibility ask                               # interactive questionnaire
python3 -m sarkari_eligibility list                              # all 16 encoded schemes
python3 -m unittest discover -s tests                            # 9 tests
```

Open `demo.html` in any browser for the offline questionnaire (single file,
no internet; answers never leave the page). The demo's rules are generated
from the same Python data, so they cannot drift apart.

## Demo output (fictional 34-year-old woman farmer, UP — real run, trimmed)

```
✅ ELIGIBLE  PM Awas Yojana – Gramin (rural housing) [Central]
    Housing assistance for eligible rural households (amount as per current official guidelines).
    ✓ Lives in a rural area
    ✓ From a low-income / eligible household category
    ✓ Does not already own a pucca house
✅ ELIGIBLE  Atal Pension Yojana [Central]
    ✓ Age 18 or above
    ✓ Age 40 or below
    ✓ Has a bank account
    ✓ Not an income-tax payer
❌ NOT ELIGIBLE  Post-Matric Scholarship for SC students [Central/State]
    ✗ Category is SC
    ✗ Currently a student
    ✓ Family annual income within the scheme ceiling (verify current ceiling)

Document checklist (for eligible/check schemes):
  [ ] Bank account details
  [ ] Land records (khatauni)
  [ ] Ration card / family ID
  ...
⚠️ Simplified educational rules... verify officially on myscheme.gov.in...
```

## How it works

- **Declarative rules** (`sarkari_eligibility/schemes.py`) — each scheme is
  data, not code: criteria like `age between 18 and 50`, `occupation in
  [farmer]`, or `any_of: [SC/ST, woman]` (Stand-Up India), plus its document
  list. Adding a scheme = adding one dict.
- **Three-valued logic** (`engine.py`) — `eligible` / `check` (answers
  missing) / `not_eligible`. A missing answer is **never** silently treated
  as a pass; it is reported as `?` with the field name.
- **Document-gap analysis** — one merged checklist across all
  eligible/check schemes, minus documents you already have
  (`documents_have` in the profile).
- Profile fields: age, income, state, category, gender, education,
  occupation, rural/urban, land, bank account, tax-payer status, and a few
  scheme-specific flags. All example profiles are fictional.

## Honest limitations

- **Simplified criteria.** Real eligibility has exclusions, quotas,
  state-wise variants and document-level verification this MVP does not model
  (e.g. PM-JAY household categories, PM-KISAN exclusion list). "Eligible" here
  means "worth checking officially", not a guarantee.
- 16 central schemes only; no state schemes yet, no deadline tracking
  (deadlines change — a wrong date is worse than none).
- No Hindi UI yet; the questionnaire is English.
- Not affiliated with any government body.

## Roadmap

State-scheme packs (UP first) · Hindi/English UI · document-gap → nearest
CSC guidance · rule versioning with "last verified" dates per scheme.

## License

MIT © Tushar Parihar ([@Zanster01](https://github.com/Zanster01)) — part of a
series of offline-first tools for Indian problems.
