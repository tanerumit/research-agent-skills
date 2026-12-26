# Shared decision boundaries and handoffs

Use when two skills can direct the same decision or a consequential step depends on another capability's result. Check agreement and usability, not merely whether their bodies mention each other.

## Shared decisions

1. Identify the shared decision and its owner, such as verification depth versus test implementation. Read the instructions that each skill would apply there.
2. Check that the consumer respects the owner's policy and that neither side overrides it with a conflicting default. A text search helps locate guidance; a matching name does not prove that the boundary works.
3. Add reciprocal boundary statements when either skill could independently make the conflicting decision and needs to know where its authority ends. Keep an ordinary one-way dependency one-way when the provider needs no consumer-specific instruction. Avoid maintaining lists of every caller.
4. Keep vendored bodies unchanged. Carry the boundary or adapter on the owned side and report any unresolved conflict that an owned instruction cannot fix.

For example, a language skill may own how to write tests while `testing-policy` owns how much verification to run. Both must honor that division if both direct test selection. A generic helper provider need not name every skill invoking it.

## Consequential handoffs

Specify the receiving capability, the minimum inputs it needs, the expected return, and the next action when that return is incomplete or unusable. Reuse the receiver's existing contract rather than defining a competing schema. A sentence or short example can suffice; do not require a formal handoff artifact.

Pass the decision-relevant context and supporting evidence, with pointers to background available on demand. Check that the receiver can access those pointers. Avoid passing whole transcripts by default, but retain uncertainty, constraints, and provenance needed to judge the evidence.

For example, a skill-design handoff to skill-maintenance supplies the changed behavior, affected files and boundaries, checks already performed, and open questions. The return identifies required findings and evidence limits. The author resolves required findings or records their disposition; a missing or incomplete review does not establish successful verification.
