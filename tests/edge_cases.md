# Edge Cases and Harness Logic Gaps — Skill #244

This document records edge cases discovered during the design and validation
of the /ai-bias-auditing skill, and the harness logic changes made to handle
them. It is a living artifact that informs both the sub-skill prompts and the
automated test harness.

## 1. Pre-Deployment / Missing-Model-Output Mode

**Edge case:** A user asks for an audit before the model has been trained or
before predictions are available.

**Gap found:** Original sub-skills assumed model outputs were always
available. sub-fairness-scorer and sub-bias-detector did not have a clear
fallback path.

**Fix applied:**
- sub-bias-detector.md: Added "If model outputs are unavailable (pre-deployment
  audit): switch to documentation review mode."
- sub-fairness-scorer.md: Added "If model output data is unavailable: switch to
  documentation review mode."
- main.md: Added graceful degradation step in final QA for missing data.
- test_harness.py: `validate_fairness_scorecard` checks for "Not Computable" /
  "pre-deployment" flags when `computable_metrics=False`.

## 2. Offline Mode / WebSearch Unavailable

**Edge case:** Network, firewall, or API quota prevents WebSearch/WebFetch.

**Gap found:** The harness relied on live web sources for citations and
thresholds. There was no explicit fallback to SECOND-KNOWLEDGE-BRAIN.md.

**Fix applied:**
- main.md: "Fallback (Offline Mode)" block added to Tools section.
- sub-fairness-scorer.md: Thresholds and citations are sourced from
  SECOND-KNOWLEDGE-BRAIN.md when WebFetch fails.
- test_harness.py: `validate_special_modes` checks for offline flag and
  knowledge-base fallback mention.

## 3. Intersectional Analysis With Small Cells

**Edge case:** Intersectional groups (e.g., Black women) have too few samples to
yield statistically reliable metrics.

**Gap found:** The original sub-skills encouraged intersectional analysis but
did not define a minimum cell size or confidence downgrade logic.

**Fix applied:**
- sub-bias-detector.md: Added "If dataset size permits" caveat and explicit
  flag when n < 30 per intersectional cell.
- sub-fairness-scorer.md: Confidence level and data limitations must be
  stated; small cells downgraded to "Low" confidence.
- test_harness.py: Scenario 6 checks for intersectional section and sample
  size caveat.

## 4. Impossibility Theorem Over/Under-Communication

**Edge case:** Base rates differ between groups, so calibration, equalized
odds, and equal opportunity cannot all hold.

**Gap found:** The original text flagged impossibility but did not
prescribe a domain-specific primary metric or require explicit
"no conflict detected" statements when base rates are equal.

**Fix applied:**
- sub-fairness-scorer.md: Added mandatory "Base Rate Parity" check;
  Chouldechova and Kleinberg checks; domain-specific metric hierarchy;
  required explicit statement even when no conflict exists.
- main.md: Devil's advocate step explicitly challenges whether
  impossibility trade-offs were communicated fairly.
- test_harness.py: `validate_fairness_scorecard` checks for Chouldechova /
  Kleinberg / "impossib" / "trade-off" when required by scenario.

## 5. Proxy Variables With Legitimate Predictive Value

**Edge case:** A feature is a proxy for a protected attribute but is also
genuinely predictive (e.g., ZIP code in insurance pricing).

**Gap found:** Mitigation advisor recommended removal without first
requiring domain review.

**Fix applied:**
- sub-mitigation-advisor.md: Added "Confirm with domain experts that the
  feature's predictive value can be replaced before removing" for feature
  exclusion.
- Added Learning Fair Representations (LFR) as an alternative that preserves
  predictive signal while reducing protected-attribute information.

## 6. Generative / LLM Models

**Edge case:** User describes an LLM or image-generation system.

**Gap found:** Skill scope was unclear; fairness metrics for generative
models differ from supervised classification.

**Fix applied:**
- sub-profile-intake.md: Added "Generative (LLM, image generation — note:
  out of scope for this skill; recommend LLM-specific bias tools)."
- main.md: Error handling section notes unsupported model types.

## 7. Multiple Competing Regulatory Jurisdictions

**Edge case:** A multinational organization must satisfy EU AI Act, US EEOC,
and UK Equality Act simultaneously.

**Gap found:** No guidance on which framework to apply when jurisdictions
overlap.

**Fix applied:**
- sub-profile-intake.md: "If organization is multinational → apply the most
  stringent applicable framework (typically EU AI Act)."
- sub-fairness-scorer.md: Regulatory snapshot covers all applicable
  frameworks from the Audit Scope Document.

## 8. Automation Bias Without Algorithmic Fix

**Edge case:** Deployment context creates automation bias, but no ML
algorithm can solve it.

**Gap found:** sub-mitigation-advisor treated all bias types as algorithmic.

**Fix applied:**
- sub-mitigation-advisor.md: Added explicit "Process Redesign
  (Non-Algorithmic)" section for automation bias: uncertainty display,
  override mechanism, training, counterfactual comparison, audit trail.
- Quality gate requires automation bias addressed with process recommendation.

## 9. EEOC 4/5ths Rule vs. Statistical Parity

**Edge case:** Disparate impact ratio passes (≥0.80) but demographic parity
difference is large, or vice versa.

**Gap found:** Original conflated the two metrics.

**Fix applied:**
- sub-fairness-scorer.md: Computes both Demographic Parity Difference and
  Demographic Parity Ratio separately with distinct thresholds and
  limitations.
- SECOND-KNOWLEDGE-BRAIN.md: Clarified that 4/5ths rule is a screening test,
  not a definitive legal conclusion.

## 10. Empty or Single-Group Protected Attribute

**Edge case:** A protected attribute has only one group represented in the
test set (e.g., all applicants from one ethnicity).

**Fix applied:**
- sub-fairness-scorer.md: Data Preparation step flags single-group attributes
  as "Not Computable — only one group present."
- sub-bias-detector.md: Disparate impact step flags "insufficient data for
  statistical conclusion" when n × P(Ŷ=1) < 5.

## 11. Confidence Intervals and Uncertainty

**Edge case:** Small test sets produce point estimates that look precise but
are unstable.

**Fix applied:**
- sub-fairness-scorer.md: Quality gate requires "confidence intervals or
  uncertainty notes included where sample sizes are small."
- test_harness.py checks for "confidence" or "sample size" in Section 2.

## 12. Knowledge Updater Resilience

**Edge case:** Source websites change layout or block requests; crawl4ai may
not be installed.

**Fix applied:**
- tools/knowledge_updater.py: Implemented crawl4ai integration as the
  primary fetch path with httpx + feedparser fallback; added exponential
  backoff, user-agent rotation, and per-source exception isolation so one
  failing source does not abort the entire run.
- Added `requirements.txt` and CLI dry-run mode.
