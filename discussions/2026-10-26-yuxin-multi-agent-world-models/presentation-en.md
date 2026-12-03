# Multi-Agent Problems in World Models

## 1. Multi-agent problems in world models

Yuxin Wang · October 26, 2026.

This reading-group presentation organizes video-related world-model research by the distinct problems introduced by multiple agents. It is neither an exhaustive paper-by-paper reading nor a claim that the six parts already form one connected system. The introduction begins with latent action models (LAMs).

## 2. Six parts

The sequence is multi-agent action learning; multi-agent control; other agents' behavior and responses; video imagination for cooperative planning; shared worlds and persistence; and generalization/scaling in agent count.

Seven papers are core readings, with other papers providing contrasts. Literature cutoff: **October 23, 2026**. The audience is assumed to know AI but may be new to LAMs; the complete relationship map is postponed until the end.

## 3. What a latent action model learns

Video shows changes without necessarily supplying action labels. A LAM learns an internal representation of action/dynamics for prediction and control. During training, later frames help infer change; current frames plus the inferred representation predict the future.

The single moving character is an original teaching diagram, not a paper experiment or a supplied “move left” label. Future-frame inference is a training operation, not advance knowledge at deployment. With several actors moving simultaneously, how should their changes be separated? Sources: FLAM §3–4; PlaySlot §3.

## 4. One actor walks left while another jumps

Inputs are before/after frames; individual action labels are unknown. Can two simultaneous changes be represented separately instead of mixing them into one latent action?

The desired factors should be separately modifiable, but learned factors need not correspond one-to-one with real agents. A/B colors and the movement descriptions explain the diagram; they are not identity/action supervision. Source: FLAM §3–4.

## 5. FLAM: follow the example through training

Decompose visual changes into factors, infer a latent action for each from before/after representations, and use the complete current scene plus those actions to predict one shared future image.

The two illustrated pathways are teaching simplifications, not isolated per-agent predictors or guaranteed real-agent identities. Correlated entities may merge into one factor. The simplified diagram omits image-tokenizer training and regularization. Source: FLAM §4.1–4.2.

## 6. FLAM's original architecture

The three corresponding operations are scene-slot decomposition, inverse-dynamics inference of factor actions, and forward prediction/aggregation into the next frame.

The image tokenizer is trained first; slot decomposition, inverse dynamics, forward prediction, and aggregation are then learned jointly. Slots provide separate representational locations, while dynamics can reference all current slots to retain interactions. Future frames infer actions during training. Outputs are factor representations and reconstructed/predicted video. Source: FLAM Figure 3.

## 7. Intervening on one action channel

FLAM's qualitative example changes the blue entity's inferred action and observes the altered trajectory. It supports separately modifiable motion representations, without establishing true action labels or intentions.

Other entities retain actions inferred from the original video; they are not autonomously choosing responses. Jointly moving entities may share a factor. Sources: FLAM §4.3, Figures 6–7.

## 8. Object and particle decomposition

**PlaySlot:** object slots lead to per-object latent actions, predicted slots, and decoded video. Actions combine discrete prototypes with continuous variation; multi-entity evidence includes simple moving objects.

**LPWM:** latent particles and stochastic latent actions predict future particles/video, explicitly representing local-motion uncertainty. Particles need not correspond to whole agents.

Compare the decomposition unit, action representation, and prediction output rather than repeating every training detail. Sources: PlaySlot §3/Figure 2; LPWM §4–5.1.

## 9. Factors are not necessarily agents

OTF-LAM decomposes local visual changes into shared primitives but aggregates them into **one final latent action**. GDLAM uses grouped latents and spatial gates, but groups need not map to individual agents.

These are brief background contrasts, not principal evidence for independently controlling agents. Moving from one scene-level action to several change channels does not establish agent correspondence. The next section changes the task: actions are supplied rather than discovered.

## 10. Given controls must reach the correct character

Now A's and B's actions are explicitly provided. Inputs include visual history, individual actions, and required agent information; outputs should show the correct character executing each control.

Smooth movement by two characters is insufficient if their controls are swapped. The directions in the teaching diagram illustrate ownership, not paper outputs; ActionParty defines actions relative to character orientation. Source: ActionParty §1, §3.1.

## 11. ActionParty: trace one character's instruction

Associate an action with its subject-state representation, then use spatial information to affect the corresponding character region. Follow A's color through action, state, and output, then do the same for B.

There are two bindings: whose action it is, and where that subject is. Video and subject positions are jointly updated; characters are not rendered independently and pasted together. Training uses action and coordinate supervision. Source: ActionParty §3.1–3.3.

## 12. ActionParty's two bindings in the original figure

Maintain subject-state tokens; bind each supplied action to its state; use position information to bind it to spatial video regions; jointly predict video and next subject states, then continue the correspondence.

Action masks and spatial biases serve different bindings. Subject-state tokens are not automatically discovered real identities from unlabeled video. Source: ActionParty Figure 2, §3.1–3.3.

## 13. Read actions and predicted positions together

In ActionParty Figure 6, select one character, find its action annotation, and inspect later frames and predicted positions. This illustrates multi-agent control/state prediction beyond image-quality evaluation.

Action arrows are relative to character orientation, not necessarily absolute image-left/right. Tests across games and agent counts do not by themselves establish training on few agents and generalizing to arbitrary counts. Source: §4.2.

## 14. Incantation: per-character language actions

Video history plus separate language action slots conditions subsequent video. ActionParty emphasizes correct action-to-person binding; Incantation adds a perspective on expressing actions and reusing semantics across entities.

Training still uses action supervision. Semantic reuse does not imply zero-shot operation in arbitrary games. This raises the next question: if only one's own action is given, where do other characters' next actions come from? Sources: Incantation §3.1, §4.2.

## 15. Only one's own action is supplied

External input no longer specifies every character's next move. Future video must include other agents' unspecified behavior; several responses may be reasonable.

Two routes are to learn behavior implicitly in video prediction or explicitly infer state and select actions. COMBAT and WorldMind are both core readings in different environments, not a controlled performance ranking.

## 16. COMBAT: behavior appears in generated video

In the teaching example, only A's forward/punch action is supplied; B's response emerges in the shared predicted video. A retreat is one possible visual outcome, not a guaranteed reaction or separately output action label.

The model learns interaction patterns directly through video prediction. The diagram is fictional explanatory material; COMBAT's actual environment is Tekken 3. Source: §3.

## 17. COMBAT: implicit opponent behavior

In Tekken 3, video history and **Player 1's action** condition the next game-video segment. Opponent behavior is included in visual dynamics rather than selected as a separate action instruction before rendering.

The paper has RGB and RGB-plus-pose versions. Although data collection records both players' actions, Player 2's actions are not used as policy-conditioning/supervision in this setup. Future frames remain training targets. Source: §3.1–3.3, Figure 2a.

## 18. What COMBAT's behavior metric establishes

The authors compare action counts and punch/kick proportions between generated and original clips. Figure 5 plots training stage versus the ratio of these proportions; a value near one indicates closer punch/kick statistics.

This is behavioral-statistics evidence, not win rate or proof of generally appropriate tactical timing. Other evaluation includes total action and health changes; RL for goal-directed policy training is future work. The figure's RAC label differs from the text's ARC name; the explanation follows the stated punch/kick definition without altering the original figure. Sources: §4.2–4.3, §6.

## 19. WorldMind explicitly selects the other agent's action

Without an externally specified next move for B, infer state, select an NPC action, then condition video generation on it.

Geometry is estimated from images; skill history/cooldowns are computed from action records. A language model combines these with skill mechanisms and aligns the chosen plan to video-generation time. Generated results feed the next round. The example skills/retreat are teaching assumptions, not a reported trajectory. Source: WorldMind §3.

## 20. Understanding, deciding, conditioning, generating

WorldMind separates state understanding from images/skill history; NPC planning from state/skill mechanisms; conversion into temporally aligned conditions; and video generation, whose output returns to understanding.

These are modules of one system, not four world models. Training the geometric branch uses engine-state labels, but inference does not read real engine geometry. Action records alone cannot supply relative positions, while issued skills can determine cooldown history. Source: Figure 3, §3.

## 21. Follow a state-to-behavior example

Read WorldMind Figure 4 from spatial/skill state through selected NPC action and language condition to the next video. The Binding of Isaac row provides one example; the blurred Game A region is already present in the authors' figure.

The example explains information flow, not a proof that language-model reasons are correct. Appropriate actions still depend on state estimation, skill descriptions, and generation execution. Source: §4.

## 22. Two behavior sources

**COMBAT:** other behavior is implicit in future video; interfaces are one's own controls and optionally pose. The question is what behavior patterns video prediction can learn.

**WorldMind:** an explicit decision module selects actions first; interfaces include compact state, skill mechanisms, and action conversion. The question is how understanding and decisions connect to generation.

They are mechanism contrasts, not same-data/environment rankings or mandatory successive components. Next, consider how predictions help choose one's own cooperative action.

## 23. Predicting consequences is not yet choosing an action

An agent sees a partial scene and does not know all future partner actions. Cooperative planning does not mean centrally commanding every partner: infer likely partner behavior and choose one's own next action.

COMBO uses a video world model as a predictive tool alongside candidate proposals, evaluation, and search. The shared preparation scene is a teaching example. Sources: COMBO §3.1, §5.

## 24. COMBO: imagine consequences for alternatives

For each candidate own action, imagine the joint consequence with a hypothesized partner action, then evaluate/search and choose one's own action.

The video model outputs candidate futures; the planner outputs an action to execute. Both partner conditions and visual futures are predictions, so observation must be refreshed after execution. Different candidate actions should lead to different futures. The bread/plate success example is explanatory, not a reported experimental trajectory. Sources: COMBO §4–5.

## 25. COMBO: composing individual action conditions

Current visual scene plus per-agent action text produces **one joint future video**. The method decomposes joint actions into individual text conditions and composes diffusion predictions inside generation.

Training also includes a joint-action-conditioned stage, so interaction data is not wholly avoided. Score composition does not generally solve contradictory actions; the paper discusses that failure. The output supports evaluating candidate plans, not separate first-person videos for each agent. Source: Figure 2, §4.1–4.2.

## 26. Video prediction inside a planning loop

COMBO proceeds from local RGBD observations to a projected/completed top-view world estimate; candidate own actions and inferred partner actions; imagined video; evaluation/tree search; and execution of one's own selected action.

Proposing own actions and inferring partners may interact rather than form a rigid serial order. The generator is one planning component, not the whole decision system, and COMBO does not directly connect the preceding behavior papers. Source: Figure 3, §5.1–5.3.

## 27. How imagination changes a plan

COMBO Figure 5 compares planning examples under different search budgets. Follow the task goal, alternative plans, and why predicted consequences change the selected action. A video model predicts consequences; planning chooses execution.

A qualitative case is not the full task-performance result; see §6 for that evidence. Different actions can legitimately create different futures. By contrast, multiple views of one fixed joint-action future should agree, motivating the next section.

## 28. A door opened by A should also be open for B

Fix one action event and generate future videos from both agents' initial observations and controls. Views need not look identical, but common facts—same door, time, and open/closed state—must be compatible.

This original teaching example is not a ME-World door-opening experiment. Multi-view compatibility also does not establish correctness of every physical process. Source: ME-World §1–3.

## 29. Three shared-world checks

ME-World Figure 2 distinguishes **action consistency**, **environment consistency**, and **state-update consistency**: a subject's motion, shared layout, and interaction-induced changes should correspond across views.

The original categories do not include identity as one of these three labels. Occluded events need not be visible from every view, and consistency is not pixel identity. Sources: §1–3.

## 30. ME-World: joint generation rather than after-the-fact matching

Express every agent's supplied action in each target viewpoint, combine geometrically aligned shared environmental history, and jointly update multiple videos while retaining separate views.

Future body/head actions are given conditions, not autonomously chosen by this method. Joint denoising does not mean one common image, and aligned history is not complete truth about all off-screen events.

The principal experiments use two agents; an N-stream architecture description is not arbitrary-count validation. Source: ME-World §3.1–3.4.

## 31. Shared actions and shared memory serve different roles

When generating A's view, receive not only A's action but also B's movement represented in A's geometry. Shared geometrically aligned history supplies environmental references.

One constrains present interaction; the other carries scene information. They cannot replace one another. Action projection is not copying identical text, and shared memory cannot guarantee recovery of every unseen event. Source: ME-World Figure 3, §3.3–3.4.

## 32. Compare synchronized views of the same event

In ME-World Figure 5, align the GT and Ours columns at the same time across two views, then inspect people and common scene content. The paper also measures environment, state updates, and identity.

These examples cover tested real/synthetic scenes, not arbitrary agent counts. After observing a door opening, what happens if an agent turns away and later returns? Sources: §4, Figures 4–5.

## 33. Off-screen persistence and distributed generation

**OverSeer:** jointly generates a fixed auxiliary view with moving agent views, helping track off-screen changes and revisits. The auxiliary camera is not another agent/action stream; it too is predicted, not omniscient ground truth. ME-World already has shared memory.

**WorldCast:** clients generate local video while exchanging player states and scene memory. This is a distributed implementation of a shared-world objective. The paper synchronizes by video blocks and does not resolve every network-asynchrony issue. Sources: OverSeer §3/Figure 2; WorldCast §3/Appendix G.

## 34. Two training agents, four at use time

Adding C and D requires their own controls, identities, views, and interactions while A's controls remain assigned to A. Agent count means active entities, not additional cameras.

Identity/condition generalization comes before computational scaling. The two-to-four diagram and colors explain the task; they are not experimental screenshots or required clothing. Source: Gamma-World §1, §3.

## 35. Gamma-World: identities plus communication

Assign distinct codes from a predefined identity pool; each agent retains separate inputs/outputs while exchanging relevant information through a shared hub rather than connecting every video token pairwise.

Training randomizes pool assignments; more test agents use additional pool codes. The illustrative six-code pool is not the paper's fixed size. The hub is not another agent or an average replacing all agents. Source: Gamma-World §3.2–3.3.

## 36. Identity codes and hub attention

Symmetric identity encodings distinguish agents without permanently binding slots to semantic roles. Hub attention gathers and routes inter-agent information through a small shared representation while preserving agent-specific representations.

The pool is bounded by encoding dimension, not infinite, and this does not establish arbitrary runtime joining/leaving. No simplex-rotation derivation is needed to understand the interface. Source: Gamma-World Figure 2, §3.2–3.3.

## 37. An actual two-to-four-agent test

Gamma-World Figure 5 reports synchronized four-agent views after training with two agents. Rows are agents, columns advance time, and the first column gives initial states.

Inspect whether new agents have their own views/controls in a common scene. This is evidence within the tested range, not arbitrary-count generation. A compute-versus-count curve is not validation of quality at every count. Sources: §4–5.

## 38. Multics: organize information as agent count grows

The teaching example has A/B opening a door and C/D carrying a box. Related interaction can be processed within groups, with cross-group exchange when the box movers approach the door.

Multics organizes player, group, and global information. Groups adapt to interactions and compute budgets rather than permanently isolating rooms. Count scaling depends on both reusable identity representations and communication structure. The door/box example is not a paper experiment. Source: Figure 2, §3.2–3.3, §4.3.

## 39. Six problems compared

- **Action learning:** video without per-agent action labels; learn separate motion representations. FLAM.
- **Control:** each agent's action/instruction is supplied; bind it to the correct actor. ActionParty.
- **Other behavior:** own controls supplied, others unspecified; generate their behavior. COMBAT/WorldMind.
- **Cooperative planning:** partial observations and shared goals; use predictions to select one's own action. COMBO.
- **Shared worlds:** one world, multiple views/actions; maintain compatible common facts. ME-World.
- **Count generalization:** fewer agents during training; retain identity/control/communication for more. Gamma-World.

This is a reading map, not an already integrated technical system.

## 40. Questions for further study

1. How do learned channels map to active agents rather than passive objects/local changes?
2. How can action binding survive occlusion, contact, and role swaps?
3. What data/interfaces distinguish implicit behavior from explicit decisions?
4. Which prediction errors affect cooperative decisions rather than only visual quality?
5. How can views remember off-screen changes and verify shared history on revisits?
6. Which identity/communication structures transfer across counts, and which remain training-scale limited?

These are reading-group entry points, not claims that the topics are unexplored.

## 41. Misassigned control or legitimate interaction?

An unimplemented discussion test has two settings. First, hold initial state and B's action fixed while changing A's action, checking control ownership and common-object consequences across views. Second, specify only A's action and let B's response mechanism generate behavior, checking whether it is modeled rather than replayed.

Fixing B's action does not mean B's state cannot be affected by contact. Legitimate interaction must be distinguished from wrong control assignment. This is a proposed observation exercise, without results, assignments, or a claimed new method.

## 42. Seven core readings

In presentation order: **FLAM (2026)** for factorized latent actions; **ActionParty (2026)** for persistent action/subject binding; **COMBAT (2026)** for implicit opponent behavior; **WorldMind (2026)** for understanding/decision/generation loops; **COMBO (2024 / ICLR 2025)** for cooperative video imagination; **ME-World (2026)** for shared actions/history across views; and **Gamma-World (2026)** for identity/count generalization.

Paper links require networking; local text/figures work offline. Detailed reading analysis and boundaries are in the references page.

## 43. Supporting readings retain distinct roles

Five comparisons: PlaySlot (object prototypes/continuous actions), LPWM (particle-level stochastic futures), Incantation (per-character language/semantic reuse), OverSeer (fixed auxiliary views/off-screen state), and Multics (hierarchical communication).

Two LAM backgrounds: OTF-LAM aggregates local changes into one action; GDLAM groups need not equal agents. One distributed-generation perspective: WorldCast coordinates local generation through shared state.

Lower-priority readings are retained for these specific contrasts; their roles do not imply they are interchangeable or jointly implemented.
