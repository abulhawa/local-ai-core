# Job application experiment — 18 December 2026

**Decision: parked.** The trial found no additional application completions attributable to a local language model. Keep the existing application pipeline independent. No live application was submitted or modified during this trial.

## Comparison

| Offline task | Deterministic baseline | Qwen 3.5 0.8B |
|---|---:|---:|
| Classify the page or select a route | 20/20 | 6/20 |
| Map a field to a profile key or request review | 34/34 | 28/34 |

The 20 archived inspections were selected to include forms, listings and blocked pages. The replay simulated successful identity and navigation checks. It tested the existing classifier and link selector. It did not establish that the vacancies were still open or that an application could be completed. The model stopped on 13 actual forms.

The field baseline used rules written for this sample. Its score does not estimate performance on unseen forms. The model made four incorrect assignments and requested review twice unnecessarily. It mapped a permit question to a résumé and a GitHub field to LinkedIn. No applicant values were needed.

Qwen 3.5 4B triggered resource guards during loading or after only two to three page decisions, including a text-only variant. Those partial runs cannot support an accuracy estimate. The smaller model completed the test but did not improve the baseline. Earlier [retrieval and browser trials](TRIAL.md) showed promising multilingual search, but neither loaded browser trial passed the uninterrupted 30-minute requirement.

## Practical conclusion

Many archived listings lacked a recorded link to a distinct employer application page. Missing links in saved observations do not prove that the live pages lack them. Prioritize fresh employer vacancies, exact URL verification and deterministic form checks. Refer human verification and unsupported declarations to the applicant. Preserve duplicate-submission safeguards.

No integration or ongoing model service is planned. Reconsider only if a future comparison demonstrates more verified completions or measurably less manual work without disrupting existing workloads. Setup instructions are retained for reproducibility.
