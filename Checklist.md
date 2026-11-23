# COSC 329 submission audit

The comparison uses the original one-person Option 3 specification, all 22 entries in the supplied ZIP, and the Final Project Deliverables screenshot. “Full” means the specified artifact or behavior was demonstrated within the one-person scope. “Partial” identifies evidence or functionality still missing. The screenshot lists 50 points at the top and 70 across its six rubric rows. The weights below follow the rows; no course grade is inferred.

## Original plan and evidence

| Requirement | Before review | Evidence and gap at intake | Change or final verification | Final |
|---|---|---|---|---|
| 1. Approximately ten variables | Full | model.py and original network diagram show ten variables. | Graph, topological ordering and nine arcs checked. | Full |
| 2. Three concept difficulties | Full | D1–D3 each have easy/hard states. | Controlled pair changes only D1; M1 moves from .72 to .32 and light becomes moderate. | Full |
| 3. Mastery, stress and exam proximity | Full | Quiz evidence and two time cutoffs used by decision.py. | Checked extreme quiz evidence and both sides of each time boundary. | Full |
| 4. Variables, edges and CPTs | Full | Report and expanded CSV included. CSV lacked an independent reconciliation. | Test compares all 604 exported cells with live CPTs and validates coverage. | Full |
| 5. Handcrafted probabilities | Full | Mastery priors, quiz likelihoods, gain and strain tables in report and model. | Retained parameterization; report explains interpretation, calibration limits and possible data collection. | Full |
| 6. Inference task and queries | Full | M1–M3 and action-conditioned Pass queried. | Recomputed the worked posterior and all four predicted outcomes. | Full |
| 7. Existing inference algorithm | Full | pyagrum.VariableElimination in decision.py; installability questioned. | Installed pinned 3.4.0 in a fresh Python 3.12 environment and ran exact inference. | Full |
| 8. At least three actions | Full | Four distinct durations, breaks and rest. | All four appear in captured demo.txt; event bodies in scenarios.json. | Full |
| 9. Balance exam success, strain and effort | Full | Additive utility in decision.py; deadline modifies gain in the Pass CPT. | Ran a four-weight experiment with fixed probabilities. | Full |
| 10. Expected utility for every action | Full | Original worked example and 36 comparison rows. | Independent eight-state sums reproduce all 36 utilities; stress sweep saved separately. | Full |
| 11. Maximize feasible utility | Full | Constraints checked before selecting a maximum. | Tested unrestricted rankings and reduced availability of 0, 1 and 2 hours. | Full |
| 12. Calendar integration and repeated planning | Partial | Mock and Google adapters existed. A midnight exam raised an error on a multi-day run. Live Google unverified. | Fixed midnight boundary; exercised mock CLI, conflicts, reruns, declines and Google SDK contract including 404/409. No real account used. | Full for required mock fallback; live partial |
| 13. Simulate adaptation | Full | Nine profiles, four controlled comparisons and a four-day input. | Reproduced all cases through normal entry points; full inputs, probabilities, selections and outcomes retained. | Full |
| 14. Deliver runnable source, tests and examples | Partial | ZIP included source and tests; basic install yielded 30 passes and one missing Google SDK failure. | Pinned verified direct versions. Core suite reports optional skips; full 48-case run passes. | Full |
| 15. Report, diagram and presentation | Partial | Five-page report, diagram, editable copy and presentation existed. Results discussion and test criteria needed detail. | Preserve design and worked example, add test table, sensitivity results, discussion and delivery instructions. | Full |
| 16. Reproducible sensitivity experiment | Missing | Report mentioned a hypothetical weight change. No experiment script or data. | sensitivity.py writes 16 rows; tests check probability invariance and utility shifts. | Full |
| 17. PDF-only delivery with accessible source | Missing | Original report did not provide code access from the PDF. | Private repo plus an embedded, extractable source ZIP; README explains access fallback. | Full for delivered files; grader's private-repo permission unverified |

## Final rubric review

| Criterion | Weight | Intake | Final evidence | Outstanding qualification |
|---|---:|---|---|---|
| Documentation | 5 | Partial: incomplete file map and bug/status inventory | README maps every file to a feature and documents setup, both modes, tests and limitations. | Linux was the verified platform. |
| Features completed | 30 | Partial: midnight case failed | Nine mock profiles exercise every action, four-day trace demonstrates replanning; report explains feature scope. | Live Google authorization remains unverified. |
| Features working and tested | 10 | Partial: base install failed one test; terse log | 48 passing tests in full environment. All test functions, fixtures, example input and named outcomes included. | No measured grade or stress outcomes. |
| Code link/testable | 5 | Partial: source ZIP existed; no PDF access route | Repository URL, source attachment, separate full ZIP, clean installation and reproduction commands. | Private repository requires grader access; PDF attachment works offline in a compatible reader. |
| Report overall | 10 | Partial: test evidence and source delivery incomplete | PDF and editable report cover model, all CPT parameters, worked math, calendar, results, tests and conclusion. | Handcrafted model, no training stage. |
| Report discussion | 10 | Partial: brief interpretation and hypothetical alternative weight | Controlled comparisons, actual 16-row sensitivity run, break-even calculation, competing explanations and concrete evaluation design. | Findings describe simulated decisions. |
