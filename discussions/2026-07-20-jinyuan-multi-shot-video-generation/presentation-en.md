# Multi-Shot Video Generation: From Joint Denoising to Online Directing

## 1. Multi-shot video generation

Literature report, July 2026, covering 2023–2026. Good individual shots are only the beginning: changes need cinematic meaning, and consistency must survive cuts.

The report asks how multiple shots share information, following holistic joint denoising, shot-level autoregression, causal streaming, and external systems/agents. A wide establishing shot, close-up, and reverse over-the-shoulder shot illustrate distinct camera roles.

Multi-shot generation is more than concatenating short clips: hard cuts deliberately create change while selected character, prop, environment, and narrative states must persist.

## 2. Task definition and boundaries

Inputs are a global story/character specification plus ordered per-shot descriptions. Outputs contain explicit hard cuts; viewpoint, composition, action, space, or time may change while the narrative remains coherent.

Long video emphasizes duration; multi-shot emphasizes boundaries and dependencies. A scene is a narrative space/time unit and may contain several shots. The report covers methods explicitly modeling shot boundaries and shot-level dependence. A model chunk counts as a shot only when it corresponds to a semantic shot boundary.

Consistency means preserving what should persist and changing what should change, rather than making every shot visually similar.

## 3. Four routes and report structure

- **Holistic joint:** one bidirectional call jointly generates all shots.
- **Shot-level AR:** repeated calls each generate one complete shot conditioned on finished shots.
- **Causal streaming:** frames/latent chunks roll out from reusable bounded state.
- **System/agent:** external planning, references, verification, and retries.

The first three describe the renderer's inference interface; the fourth is orthogonal. A shot-AR model can remain bidirectional within each shot and is not automatically a streaming model. The final three slides compare trade-offs, benchmarks, and discussion questions.

## 4. Holistic joint generation

Per-shot captions, boundaries, and durations are usually fixed before inference, possibly after LLM story decomposition. All visual tokens communicate bidirectionally in one denoising call; future shots may affect earlier ones, avoiding sequential rollout-error accumulation.

The central problem is caption–shot alignment: each shot should follow its caption while sharing visual information with others. Costs include total-context scaling, a complete script, and recomputation for local edits.

## 5. Holistic-joint evolution

First-public-release timeline:

- **December 2024:** MinT aligns timed event captions with one joint video (CVPR 2025).
- **March–May 2025:** LCT introduces interleaved RoPE (ICCV 2025); Mask2DiT text–segment masking and ShotAdapter transition tokens appear (CVPR 2025).
- **June–August 2025:** EchoShot targets portrait identity (NeurIPS 2025); CineTrans learns real cinematic hard cuts (ICLR 2026).
- **October–December 2025:** HoloCine scales context; MultiShotMaster grounds references; ShotDirector controls transitions/cameras (CVPR 2026).
- **March–June 2026:** ShotVerse plans camera trajectories; MAVIN binds audio, visuals, and characters.

Consistency is the continuous goal; alignment, context length, and directing interfaces are the evolving means.

## 6. Alignment through attention masks

**Mask2DiT:** shot i attends only to caption i, while visual tokens retain full cross-shot communication. This separates local semantic control from global visual consistency.

**CineTrans:** visual block-diagonal masks appear in selected DiT layers to learn hard cuts; unmasked layers continue global exchange.

**ShotDirector:** a Global–Local Shot-Aware Mask exposes characters, story, and transition descriptions globally, while photography/camera descriptions apply only to their own shot.

Masks explicitly encode access boundaries, but cut positions still need to be specified in advance.

## 7. Alignment through positional geometry

Special RoPE preserves attention while changing position geometry. Each shot has a local clock; the model must distinguish a next frame from a new shot restarting time.

**LCT:** interleave caption/video pairs and assign non-overlapping position intervals: local 3D position plus a pair-specific offset. Geometry remains consistent within a pair while pair order is distinguishable.

**EchoShot:** SaRoPE marks shot-local time/cuts; TaRoPE shares shot identity between a caption and its video interval.

**MultiShotMaster:** Narrative RoPE uses phase shifts for boundaries; STPA RoPE binds references to specified shot, time, and region. Diagram intervals are illustrative.

## 8. Alignment through transition tokens

ShotAdapter inserts **K−1 transition-token copies for K shots**. Duration and the local mask determine where a caption applies; the token reinforces the learnable operation of cutting there.

The ablation without transition tokens but with the local mask still produces multi-shot video. Tokens are control handles, not the sole source of multi-shot capability. Training mainly uses artificially assembled two-/three-shot examples, and the interface does not yet distinguish complex edit types such as shot/reverse-shot.

## 9. HoloCine: longer holistic contexts

HoloCine's primary contribution is scaling joint generation, rather than a fourth caption-alignment primitive. Training data covers approximately **5, 15, and 60 seconds**, with up to roughly **13 shots** in the longest examples. These are training-coverage figures, not hard inference limits.

Sparse Inter-Shot Self-Attention keeps dense within-shot attention and exchanges representative/summary tokens across shots, reducing full-context quadratic cost. Window Cross-Attention maintains prompt alignment.

The trade-off remains complete-script offline generation; compressed cross-shot communication may miss fine-grained distant state. Original figure: HoloCine Figure 2.

## 10. Joint generation becomes a directing interface

**ShotDirector:** cut-in, cut-out, shot/reverse-shot, multi-angle, and 6-DoF camera control. **ShotVerse:** a VLM planner creates globally coordinated camera trajectories, connecting intent to rendering. **MAVIN:** routes visual/audio conditions by shot and binds appearance, voice, and character identity.

The report argues that value is moving beyond another mask/RoPE variant toward camera, audio, reference binding, and planner–renderer alignment.

## 11. Shot-level autoregression

Each diffusion call completes one shot. Retrieve or compress evidence from completed history, jointly denoise the current shot, then append/update memory.

Unlike holistic generation, finished past shots cannot be revised by future ones. Unlike causal streaming, attention within the shot may be fully bidirectional, and the whole sampling call generally finishes before the shot is returned.

The central risks are memory drift and exposure bias. Progress concerns memory organization, retrieval, updates, and verification, rather than simply storing more frames.

## 12. Memory evolution in shot-AR

- **August 2025, Cut2Next:** previous-shot context and editing relations.
- **December 8, 2025, OneStory:** caption-guided selection across the full history with compact conditioning.
- **December 2025, FilmWeaver/StoryMem:** specialized temporal/shot caches and dynamic keyframe memory.
- **May 2026, EM-Vid:** entity-indexed latent patches.
- **June 2026, Memento:** subject-reconstruction supervision verifies memory.

Memory evolves from passive visual context into selected, compressed, specialized, writable, and testable generation state. Dates denote first public releases.

## 13. OneStory: global but compact history

The current caption queries all historical shots for semantically relevant latent frames, rather than always choosing the latest shot. An Adaptive Conditioner patchifies context according to importance, compresses it to memory tokens, and concatenates these with current noise tokens.

This allows global historical scope with a compact condition budget and sequential addition of captions. It does not provide an automatic story planner. Retrieval correctness is limited by errors already present in generated history. Original figure: OneStory Figure 3.

## 14. FilmWeaver: two temporal scales

A **Shot Cache** retrieves top-K keyframes from old shots for identity/background recall. A **Temporal Cache** retains recent current-shot frames for motion continuity and extension.

The same diffusion model supports text-to-video, new-shot generation, shot extension, and full-cache extension through in-context conditioning. Cross-shot identity and within-shot motion need different memory roles.

“Arbitrary length” describes architectural extensibility; it does not prove drift-free infinite rollouts. Original figure: FilmWeaver Figure 2.

## 15. Memento: memory should reconstruct the subject

A generated-history bank supports dual-query retrieval. Long-term queries seek stable identity evidence across distant shots; short-term queries seek pose, action, and local continuity. Caption plus retrieved memory conditions the next-shot generator.

Training jointly optimizes next-shot generation and memory-based subject reconstruction, making memory quality subject to an auxiliary test rather than only implicit similarity.

The open question is whether such supervision can also verify props, spatial relations, character relationships, and event outcomes, rather than subject appearance alone. The diagram is conceptual.

## 16. Memory becomes writable state

**Cut2Next:** previous-to-next relationships and references. **StoryMem:** dynamic keyframe selection, latent concatenation, and negative RoPE. **EM-Vid:** entity-related latent patches, entity-indexed retrieval, and budgeted updates, reducing irrelevant background leakage.

LCT's context-causal mode and Mask2DiT's conditional extension illustrate hybrid capabilities between joint and shot-AR models; classification still follows the main inference interface.

The trend is from frame storage toward entity/state organization, fixed budgets, and auxiliary verification.

## 17. Causal streaming

Streaming means causal generation **inside** shots at frame/latent-chunk granularity, reusable or bounded KV/latent/reference state, and prompts arriving during generation without recomputing emitted content.

Calling a model repeatedly to produce whole shots is insufficient. Streaming offers low initial latency, appendability, and runtime interaction, but cannot revise emitted past content; errors propagate through causal state.

## 18. Causal distillation background

CausVid supplies block-causal architecture. Self Forcing/AAPT train on generated history to address the history gap. Rolling Forcing/LongLive address long-horizon rollout. Causal Forcing organizes few-step causal distillation.

ShotStream, CausalCine, and LongLive 2.0 share this infrastructure. The linked July 13 group presentation contains the detailed forcing formulas, variants, and training stages.

## 19. ShotStream: next-shot teacher to streaming student

First train a bidirectional next-shot teacher from sparse cross-shot history plus global/local captions. DMD distills roughly **50 teacher steps into a four-step causal student** that appends shots and streams chunks within each shot.

A **Global Cache** stores sparse cross-shot frames; a **Local Cache** stores recent chunks in the current shot. RoPE discontinuity at a cut prevents global reference frames from being mistaken for continuous current-shot predecessors.

Two-stage self-forcing adapts first to generated within-shot chunks, then to generated historical shots. The report gives approximately **15.95 FPS on one H200**. First release: March 2026.

## 20. CausalCine: native multi-shot causal prior

First learn a native multi-shot causal base from real long multi-shot video through 2N packing and parallel teacher forcing. Then use ODE initialization, self-forcing DMD, and adversarial refinement to produce a four-step student.

**Content-Aware Memory Routing (CAMR)** retrieves top-K relevant distant KV entries and combines them with recent local KV under a fixed budget, rather than truncating solely by temporal distance.

The contribution is the causal prior and history routing. The reported **16 FPS uses a 14B backbone on eight H200s**, so it is not directly comparable with ShotStream's single-card speed. First release: May 2026.

## 21. LongLive 2.0: runtime shot switching

Each latent chunk can have its own text condition. Changing the prompt during generation starts a new shot without requiring the complete storyboard in advance. Training directly uses real multi-shot long videos with shot descriptions and clean-history-to-noisy-target supervision.

A **global sink** permanently preserves initial reference frames for identity. At each cut, a **shot-level sink** binds the new shot's opening frames as local anchors, without recomputing old history/global references. Effective KV is global sink plus current shot sink plus recent sliding-window history.

This slide focuses on multi-shot control rather than quantization, parallelism, or asynchronous decoding. First release: May 2026.

## 22. Systems and agents

External systems divide a story into shots/assets/camera plans, manage character/prop/background references, call a joint/shot-AR/causal renderer, then inspect, repair, or retry.

The stages are defined by decision flow, not the number of agents: planning followed by one-way execution; selection/state management during generation; and visual feedback that changes later prompts, memory, scheduling, or retries. This layer is orthogonal to renderer architecture.

## 23. Decision-loop evolution

- **September 2023–December 2024:** VideoDirectorGPT, DreamFactory, and ViGoT plan scenes/layout/entities/scripts/keyframes, then execute mostly one-way. Finished visuals rarely change the plan.
- **June 2025–January 2026:** AniMaker reviews/selects candidates; VideoMemory maintains references for characters, props, and backgrounds. Decisions enter the process, mainly as local selection or state management.
- **May–June 2026:** A2RD retrieves/synthesizes/refines/updates; IAMFlow checks visuals asynchronously; CoTriSyGen revises future prompts/memory; GroundShot verifies references and reschedules shots.

The key boundary is whether generated evidence merely gets saved/selected or actually changes subsequent policy.

## 24. VideoDirectorGPT and DreamFactory

VideoDirectorGPT uses GPT-4 to decompose stories into scenes, layouts, entities, and consistency groups, then renders Layout2Vid segments. DreamFactory distributes scripts, characters, keyframes, rendering, and assembly among specialized agents.

These early systems introduce structured filmmaking intermediates, but planning precedes rendering and actual generated frames usually do not return to the planner. Knowing the intended result is different from revising the plan using visual evidence.

## 25. ViGoT: keyframes before video

A training-free system uses GPT-4o for five-field per-shot scripts, portrait/IP embeddings for identity anchors, text-to-image keyframes, DynamiCrafter image-to-video clips, and adjacent latent transitions.

A one-sentence story can initiate the whole pipeline. “End-to-end” here describes one-click user experience rather than joint training. Identity depends primarily on explicit references; long-term action, prop state, and world-state memory are weaker. Original figure: ViGoT Figure 2.

## 26. VideoMemory: persistent external assets

A Dynamic Memory Bank separately stores character images and age/costume state, prop appearance/attributes, and recurring backgrounds. A Storyboard Agent retrieves or creates references before keyframe/I2V generation and updates the bank as states change.

This supports distant entity reappearance and recognizable changes such as new clothing or aging, rather than resampling appearance each shot.

The boundary is that it maintains intended reference information without diagnosing finished video and triggering local repair. It is state management rather than a complete visual-feedback loop. Original figure: VideoMemory Figure 3.

## 27. GroundShot: generated visuals become decision evidence

Rather than rendering strictly in story order, schedule the shot best suited to establish entity references. Generate a candidate, verify grounding quality, and write only reliable references into memory before serving other shots.

Generated evidence can therefore alter scheduling, saved references, subsequent prompts, and retries. AniMaker mainly selects local candidates; VideoMemory maintains assets without finished-video diagnosis. GroundShot, A2RD, IAMFlow, and CoTriSyGen illustrate stronger feedback loops.

The 2026 change is visual evidence entering decisions, rather than merely adding more agent roles. GroundShot first appeared in June 2026.

## 28. Four-route trade-offs

- **Holistic joint:** strongest global bidirectional coordination; weak appendability; high initial latency; full-context cost; local edits often require rerendering all content; context scaling is the main risk.
- **Shot-AR:** indirect global coordination; strong appendability; medium initial latency; memory-dependent cost; rerender from an affected shot onward; memory drift/exposure bias.
- **Causal streaming:** indirect global coordination; strong appendability; low initial latency; bounded cache; past edits are difficult although rollout can continue; accumulated causal error.
- **Agent systems:** coordination depends on planning/repair; strong appendability; usually high/variable latency; external-asset/API costs; targeted shot repair with future updates; verifier bias, mismatch, and cost.

Fix interaction, editing, retry, and API requirements before claiming a single best architecture.

## 29. Benchmarks are emerging, without a shared standard

Most papers still build their own tests: ShotAdapter has **48 prompts** with two/three/four shots and same/different backgrounds; FilmWeaver has **20 Gemini-generated five-shot stories**; ShotStream and CausalCine each use their own **100-prompt** set; VideoMemory has **54 cases** with four/eight/twelve shots and entity recurrence.

Prompt sets, references, shot counts, resolution, evaluators, and hardware differ, so scores cannot simply form a leaderboard.

Specialized benchmarks include MSVBench (hierarchical scripts/references, 20 methods), EntityBench (140 episodes, 2,491 shots, up to 50 per episode), GroundBench (controlled grounding difficulty), MuSS (multi-shot subject-to-video), and MSAVBench (audio-video). None yet provides a common standard across offline, streaming, and agent settings. Snapshot: July 2026.

## 30. Shared world state: discussion

1. Where should holistic and causal architectures meet? Could causal interaction be combined with periodic bidirectional repair, using holistic generation as a global-quality reference?
2. Should memory contain frames, latent patches, entity assets, or writable world state? How can prop and event states be verified beyond character appearance?
3. When systems use different numbers of candidates, API calls, and retries, how can quality, latency, and cost be compared fairly?

The report characterizes 2025 as getting multiple shots into shared generation context, and 2026 as online extension, history-state management, and visual feedback into subsequent decisions. These are presentation questions, not recorded meeting outcomes.
