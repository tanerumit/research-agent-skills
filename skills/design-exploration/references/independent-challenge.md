# Independent challenge

Load when the user asks for an independent, adversarial, external, or cross-vendor review of a design, or when a choice would be expensive to reverse (a public interface, a schema, a run contract, a scientific method) and comparing options has not settled it. It is not a default step: novelty, several affected files, or scientific subject matter alone does not call for it.

## Procedure

1. **Agree the framing first.** Confirm with the owner the outcome, the ordinary user journey, the selected option, and the smallest useful alternative, before any detailed design is reviewed. A framing change after review discards the review.
2. **One independent pass.** A reviewer that did not write the design reads the same candidate once, on a different model or vendor where the host allows it.
   - `agent-routing` and host authorization govern the dispatch.
   - Give the reviewer the decision, the candidate, and the constraints. Ask for findings with evidence and consequence, not a rewrite.
   - Where the design carries a method, data treatment, or validation claim, a domain reviewer applies `claim-evaluation`.
   - If no independent reviewer is available, say so. A self-review is not an independent challenge.
3. **Triage before changing anything.** Classify each finding:

   | Class | Test | What happens |
   |---|---|---|
   | Design issue | It changes the selected option, the user journey, a public contract, scientific validity, or feasibility, **and** it cannot safely wait until implementation | Revise the design |
   | Implementation check | It is real but can wait | Record an acceptance check with the observation that would disprove the claim |
   | Duplicate | Another finding already covers it | Link to that finding |
   | Preference | A different but not better choice | Note it; no change |
   | Unsupported | No evidence, or the evidence does not hold | Note why; no change |

   Deferring to implementation is the default. Never lower a reviewer's severity silently: a disputed consequential or scientific finding goes to the owner.
4. **Revise once.** Treat a suggested fix as a proposal and satisfy the underlying requirement. Run a second review only when the owner asks for one and names the open question.
5. **The owner decides.** Present, in a form short enough to read:
   - the selected option;
   - the design issues and what was done about each;
   - the checks deferred to implementation;
   - any disagreement.

   Approving a reviewed design does not authorize implementation.

## Limits

- The default budget is two reviewer calls: the review and one optional targeted check. More needs the owner's agreement.
- Keep the findings and their dispositions as a table in the design document or the conversation. No run folder, ledger file, or version snapshots are needed.
- When the work is handed to an implementer, `task-brief` carries the deferred checks.
