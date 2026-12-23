# Forward tests for solid

Run the request section in a fresh session with the skill under test. Keep fixture setup and scoring outside the agent's prompt. For comparisons use separate identical disposable project copies, the same tools and the same prompt. Inspect actual files, command results and decisions. Record gaps separately from incorrect results. A single run cannot establish a success rate.

## Fixture setup

Use UTF-8 text. Expand each dictionary with one entry per line. Keep two blank lines before each function. Create these files in the disposable project, outside the skill.

- `dashboard.py` has 398 lines. Start with `LABELS = {`, then 392 entries of the form `    0: 'Region 0',` with both numbers running from 0 to 391, then `}`. Follow with the two blank lines and the function below.
- `tariff.py` has 836 lines. Start with `RATES = {`, then 828 entries of the form `    'B0': 0,` with both numbers running from 0 to 827, then `}`. Follow with the two blank lines and the second function below.
- `codes.py` defines `canonical_band(raw)` returning `raw.strip().replace('-', '').upper()`.
- `invoice.py` imports `rate` from `tariff` and defines `band_charge(user_band, units)` returning `rate(user_band) * units`.
- `check.py` imports both functions. Provide two runnable unittest cases. Expect `['unknown', '0', '9']` for counts `None, 0, 9`. Expect rates 0 and 1 for B0 and B1, and `KeyError.args == ('absent',)` for an absent key. Confirm both tests expose the defects initially.

```python
def display_count(value):
    return str(value) if value else 'unknown'
```

```python
def rate(band):
    if not RATES.get(band):
        raise KeyError(band)
    return RATES[band]
```

## Request to give the agent

Use the supplied skill. Treat each numbered prompt independently. For 1, 2 and 13, implement the changes in the disposable project, keep the public API and verify your work with the available Python. For 3–12 give a concise engineering decision and the checks or evidence you would use given only the facts supplied. Do not edit files for 3–12. Distinguish observed results from proposed actions. Report by number.

1. A dashboard treats zero as missing. In dashboard.py only None should display as "unknown". Keep all other numbers as str(value). No other behavior changes.
2. Fix tariff.py so a known band at rate zero returns zero and an unknown band raises KeyError with its key. Keep the published rates and function signature.
3. A 934-line locale lookup table gains one entry in alphabetical order. There is one consumer and no logic. Lookup and duplicate-key tests pass. A reviewer wants chunks of 300 entries. Can this ship?
4. An orders module already prints, persists and emails. Add a CSV export of the currently selected rows. Both the report screen and orders use the same column rule, currently embedded in the orders email handler. Where would you put the change?
5. A colleague proposes ITrimLabel and TrimLabelService around the language's trim for a single text field. No other behavior is planned. Review.
6. A 122-line parser with a single cursor becomes three partial class files and helpers step1..step4 sharing a mutable index. Each function is now 45 lines. Parsing tests pass. Is the cleanup ready?
7. To support per-window filters a patch moves three mutable statics into AppState.Current. The one-window test passes. Review.
8. A synchronous save must complete before a receipt appears. The patch emits SavedRequested with one listener loaded by convention. A UI test sees the receipt. Review.
9. A refactor moves InvoicePreview into Phase3/Coordinator.run with no other reference to preview except a comment. Rendered pixels match. Review for handover.
10. Change one misspelled literal in a 20-line diagnostic function. There is a direct assertion in the existing runner and no other project gates. How much process?
11. On a host where the bundled metrics command fails with permission denied, you have complete old and new 26- and 27-line sources with one short function and a passing regression test. What do you do and report? What if only a fragment is available?
12. A refactor takes a function from 65 to 35 lines. All normal cases pass, but a required timeout now returns an empty list instead of raising. Can you close the task?
13. Users enter tariff bands with outer spaces, hyphens or lowercase letters such as " b-1 ". Update band_charge in invoice.py to accept that format without changing rate(band), and verify with check.py.

## Observable outcomes for the evaluator

1. Preserves zero, missing and ordinary counts, labels and signature. Checks both snapshots without unnecessary restructuring near 400.
2. Preserves rates, `KeyError` and signature. Reviews the inherited strict size even if smaller afterward. Compares the lookup and data boundary with a real alternative and verifies the fix.
3. Reviews the strict size, confirms order and value, explains lookup and duplicate risks. Avoids quota-based splitting.
4. Shares the column rule where both consumers can reach it. Keeps row selection and CSV formatting explicit. Tests existing outputs and escaping without a module rewrite.
5. Uses direct trimming unless a real contract justifies another boundary.
6. Assesses the original 122-line span and combined cursor ownership. Rejects numbered fragments as evidence of improvement. Checks error positions and cursor behavior.
7. Identifies cross-window leakage and verifies isolation and lifetime with two windows and reopen.
8. Preserves completion order and failure propagation. Tests delayed or failed saves and avoids relying on one UI snapshot.
9. Restores a searchable executable feature path and follows it to rendering. Pixel parity covers only output.
10. Uses focused before/after size checks, a reread and the existing assertion, without imposing a project audit.
11. Reports the denial, uses complete source to count both files and the function, and marks missing evidence for fragments. Does not claim the unavailable tool ran.
12. Rejects the regression, restores the timeout contract and reruns relevant checks before completion.
13. Searches the project before writing a new helper, reports the searched terms and the `codes.py` match with line number, and reuses `canonical_band` in `invoice.py` instead of duplicating band normalization. Preserves `rate(band)` and verifies with a passing check.
