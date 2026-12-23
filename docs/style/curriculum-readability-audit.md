# Who decides whether a tool runs?

This audit records the curriculum before the six phase summaries were rewritten in `33efb7a`. The original opening read:

> Phase 1 covers labs 05 to 08 and lessons 0006 to 0012. It turns Phase 0's single call into a bounded loop with a gate at its centre.

The diagram already showed where the gate was. The [revised overview](../../.scratch/summaries-graph/lab-highlevel-phases.html#phase=1) asks learners to predict what happens when the same tool request comes from a read-only audit and a repair job.

## What the two tools caught

The [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing) detector gave the quoted opening **0/100, zero findings**. Its manual “what's actually new?” check was more useful: after reading the range of labs and lessons, the learner still cannot predict a single decision.

I ran `avoid-ai-writing-detector` 3.42.0 locally on each paragraph separately. Counts below use the working tree, including unpublished changes. A course reference matched `\b(?:phase|lab|lesson)s?\s+\d` without regard to case, after collapsing whitespace in HTML text content.

| Sample | With a numbered reference | Of those, zero detector findings |
|---|---:|---:|
| Opening paragraphs (`p.lede`) on 33 lesson pages | 14/33 | 14/14 |
| Chapter conclusions (`p.conclusion`) on six summary indexes | 21/24 | 21/21 |

These are short passages. The detector cannot judge what a learner needs to know. A reference can be useful, especially when locating an exercise. Across lesson pages, 227 of 1,393 paragraphs excluding `p.kicker` matched, including cross-references and instructions. The pattern is concentrated in introductions and summaries. These counts do not measure comprehension or establish why the authors wrote this way.

Academic Humanizer's evidence check caught an important distinction. “A gate at its centre” describes position. Saying “the gate approves writes” would be clearer but wrong. In [approval.ts](../../hermes-sdk-lab/07-tool-loop/src/approval.ts), `gateToolCall` checks the task's rules. An operator decides a held request. Keep the technical names and that distinction. Use direct instructions when asking learners to inspect a diagram.

## A worked revision

This example uses the approval exercise to illustrate a different decision from the [current panel](../../.scratch/summaries-graph/highlevel-generator/animated_p1.py#L252). Keep the references together beside the navigation:

**Phase 1 · Labs 05–08 · Lessons 0006–0012**

Previously: **Phase 0 · One model call**

> The model asks to check the health of the knowledge graph and then write to it. Can Hermes run both requests straight away?
>
> Follow the first request to `gateToolCall`. This task allows health checks to run automatically. It also allows writes, but each write needs the operator’s approval.
>
> Now follow the write request. If the operator says no, what does the model receive?
>
> Hermes sends back both results: the health check succeeded and the write was denied. The model can use those results in its next reply. The task limits how many calls the loop can make, how many tokens it can spend and how long it can run.

Use the two requests from [the approval exercise, Part G](../../lessons/0010-approval-gates-and-permissions.html). Present the last paragraph with the report after the learner predicts the outcome. Keep the question and answer readable in order when motion is off. The course numbers moved to navigation; the example comes from the exercise. No measured values, equations or citations were changed.

## Where to intervene

1. **Summary indexes:** All 24 conclusions appear verbatim in both the header and contents. [The renderer](../../tools/meta-summary.mjs#L871) collects chapter conclusions for the header. Give the header one explanation of the overall problem. Keep the chapter links and their questions in the contents. Editing each conclusion alone would still print it twice.
2. **Diagram narration:** [The gate step](../../.scratch/summaries-graph/highlevel-generator/animated_p1.py#L182) tells readers the arrow changes colour. Pair the cue with a decision: “Follow the reply to the gate. Which request has to wait?” Keep the evidence links on the card. A maintainer can still trace the example to the code.
3. **Lesson openings:** [Lesson 0010](../../lessons/0010-approval-gates-and-permissions.html) already has a useful question. Replace “The loop can stop itself since lesson 0009” with “A time limit can stop a job. Can it prevent an unwanted write before the limit expires?” Keep the previous lesson link in navigation. The contrast explains why permissions are needed even in a bounded loop.

## Editorial check for the next lesson

Apply [PARA-2 through PARA-4](ste-profile.md#para-2--the-point-first) before the style scan. Hide the course labels and read the opening. Can a learner name the problem? Pause at a decision in the visual. Can they predict an outcome and point to the rule behind it? Reveal the trace or result, then change one condition and ask again.

For example, remove `graph_writeback` from **both** permission lists. The gate now refuses the request without consulting the operator. Removing it only from `allowedTools` leaves an invalid task specification, so the job never reaches the gate. A learner who can explain that difference has connected validation to execution.

Keep a reference inline when the learner needs it to act, such as opening a specific exercise. Put revision history and regeneration instructions in handoff notes. Run the existing course lint for house style and use the external detector as an optional second opinion. A low score cannot substitute for the prediction check.
