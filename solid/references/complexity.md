# Managing complexity across changes

Separate the rules the problem requires from the effort spent finding, connecting and remembering them. A longer explicit decision can be easier to maintain than a compact expression with hidden effects. Use [the review levels](../SKILL.md#measure-and-decide) for size and [measurement details](metrics.md) for coverage.

## Compare the whole feature

Before and after, ask what a person must do to change the same rule. Look beyond the edited lines when answering these questions.

| Symptom | Inspect | Scoped response |
| --- | --- | --- |
| Each fix adds another special case | Where did the first incorrect value or assumption arise? | Correct the responsible rule and retest the affected callers. Preserve genuinely distinct cases. |
| A convenient file absorbs unrelated logic | Which responsibilities now change for different reasons? | Keep the new operation with its real owner. Leave unrelated debt visible and out of scope. |
| A short caller now requires several jumps | What decision does each stop explain or protect? | Inline pure forwarding added by the change. Keep useful conversions, contracts or policies. |
| A local simplification adds global state | Who can write it and when is it invalidated? | Pass the value or give it the lifetime of the operation, session or window that owns it. |
| A change to one rule reaches unrelated features | Which representation leaked or which rule was copied? | Share the rule at a common boundary or translate the leaking representation locally. |

Check cumulative effects even when no size threshold fires. For example, a fourth patch adds a third retry loop to a caller. Trace which operation owns retries, how many attempts can occur in combination and whether an attempt can repeat a side effect. Prefer one explicit retry decision where the outcome is known. Test attempt count and the failure returned to the user.

## KISS, YAGNI and DRY

Start with the direct solution. Add configuration, a generic type, dependency or extension point only when a current requirement benefits. A one-use unit conversion can prevent a real error. Three similar blocks can still express separate policies.

Share knowledge that must change together. For example, two reports may require the same tax rounding and different display precision. Give both callers the same rounding rule and keep their formatting choices local. Avoid a common formatter with mode flags just to remove similar lines.

## Decide whether to extract

1. Name the independent responsibility and its callers. Identify inputs, outputs, state and failure behavior.
2. Compare keeping the flow together with the proposed boundary. Check whether the change removes knowledge from callers or simply moves it behind another name.
3. Verify the same behavior. Keep a cohesive table, parser or ordered transaction together when splitting would hide ordering or require mutable state to cross boundaries. A project hard gate still requires a compliant solution or a reported conflict.

A warning deserves an actual decision even if the code was already long. At Strict Review, report the specific tradeoff and evidence. Avoid broad cleanup justified only by proximity. If the needed repair lies outside scope, identify its effect and the smallest safe follow-up.
