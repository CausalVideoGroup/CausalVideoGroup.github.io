# Video Editing Frontiers

## 1. Video editing frontiers

Peiyuan Zhu · September 28, 2026. Inputs are a source video, instruction, and controls; goals are intended changes, non-target preservation, and temporal coherence.

The report covers editing mechanisms (FlowEdit, DynaEdit, SAMA, Bernini, TIDE), controllable appearance/dynamics/interactions, persistent editing across time/shots/turns, and data/evaluation. The recurring questions concern sampling/learning/representation, region and interaction control, and state/memory/feedback.

## 2. What changes when we edit a video?

Editing ability can arise through sampling (inversion, FlowEdit, DynaEdit), learning (SAMA, Bernini, TIDE), or image-prior transfer (Qwen-Video-Edit, EditVid).

Target changes can be expressed through masks/keyframes/references, action/point/camera trajectories, or physical interventions/object removal. Persistence crosses duration, shots, and turns, requiring identity references, overwrite/undo semantics, and memory.

Ask whether training pairs change only the target and whether evaluation detects missed edits, interference, and history drift.

## 3. Change, preserve, and condition

Appearance replacement, motion/camera changes, and interaction deletion need different scopes. Removing a catcher may require changing the ball's future; keeping its original trajectory can be incorrect preservation.

Preserve identity, unrelated context/events, and still-valid earlier edits. Text specifies semantics; masks/references specify scope/appearance; keyframes/tracks supply additional pixel/path answers.

Fix the input interface when comparing models, and evaluate edit success separately from non-target preservation. Examples: VACE, Kiwi-Edit, MotionV2V, JAVEdit.

## 4. Training-free editing

Inversion/feature reuse (FateZero, TokenFlow) transfers source trajectories and attention/features; reconstruction errors propagate and strong reuse restricts geometry changes. Direct flow correction (FlowEdit to DynaEdit) uses target-minus-source velocity on a clean source latent; sampling stability matters. Keyframe/correspondence methods (AnyV2V, EditVid) propagate edited appearance but struggle at occlusions/newly revealed regions.

“Training-free” still uses pretrained models. Count inversion steps, dual branches, candidates, and external first-frame editing. The trade-off is source preservation versus freedom to rewrite spacetime structure.

## 5. FlowEdit

FlowEdit constructs a source-to-target editing ODE without inversion. Initialize the main editing state from the complete clean source, then accumulate target-conditioned minus source-conditioned velocity. The two model queries share a noise residual to reduce random differences unrelated to conditions.

The main state is the content being edited; noisy query states are auxiliary model inputs. Higher maximum noise permits larger structural change but risks source layout. The original work edits images with SD3/FLUX; DynaEdit uses a Wan video backbone on full video latents. Temporal priors come from that backbone.

## 6. DynaEdit

DynaEdit extends FlowEdit to maximum-noise queries to rewrite actions/dynamic events. **SGA** samples early candidate directions, extrapolates clean edits, and favors source-aligned structure. **ANC** progressively increases noise correlation across later sampling steps to reduce jitter.

A frozen Wan2.1 I2V-14B reads source/target first frames; new appearance often comes from an external image editor. There is no editor training. Inputs include the full source, captions, and first frames. SGA and ANC address coarse early structure and later sampling stability respectively.

## 7. DynaEdit: candidate selection and noise correlation

Truncated noise intervals better preserve source motion; maximum-noise queries release coarse structure but need stabilization. Candidates use different noise, while each candidate's source/target queries share noise. The paper uses **five candidates for the earliest three steps**, then one.

Weak early correlation allows exploration; stronger late correlation reduces high-frequency instability. Fixed noise throughout can lock in a wrong early structure. Correlation follows ODE solver steps.

Global cosine similarity is only a soft preference, without a protected-region guarantee. Count added calls and sensitivity to CFG, SGA temperature, and target first frames. The main edit state still starts from the source.

## 8. Image-to-video transfer

**Qwen-Video-Edit** learns a temporal interface: Wan video VAE latents become a virtual image grid for a Qwen image DiT. Train projections first, then adapt the editing backbone with data including Ditto-1M. Optional Wan enhancement adds cost.

**EditVid** keeps FLUX.2 Klein frozen, uses sparse causal KV for neighboring frames and correspondence transfer for distant ones, reconstructs the source trajectory, and blends edits/source through a latent-difference soft mask.

Both borrow image priors, but differ in training, temporal coupling, and inference cost.

## 9. Learning an instruction editor

**SAMA** jointly predicts semantic tokens and noisy target video in one DiT, supervised by SigLIP target anchors and recovery tasks for motion.

**Bernini** predicts continuous target ViT features with an MLLM, then renders from clean source/reference latents.

**TIDE** combines Gemma semantic conditioning, role embeddings for token purposes, VAE conditions for visual detail, and progressive multitask training.

All condition on clean visual evidence, but semantic supervision enters at different locations and trains different objects.

## 10. SAMA

Semantic Anchoring and Motion Alignment combines **65 semantic slots: 64 local plus one global**, trained using target-anchor-frame SigLIP features. Video recovery tasks—cube inpainting, speed perturbation, and tube shuffle—teach source-motion priors.

Stage 0 uses approximately **2.5 million image-edit pairs**; roughly **1.029 million video-edit triplets** adapt joint editing. At inference semantic slots start from noise and are generated with target video; the target anchor frame is training supervision only.

Motion recovery teaches understanding/preservation; successful target-action rewriting needs separate verification.

## 11. Bernini

An MLLM planner predicts target ViT features from source, instruction, and references, producing contextual hidden states. An MLP connector passes these into the DiT while retaining native T5 text conditions.

A Wan renderer receives clean source/reference VAE features and denoises only target latents. Preservation relies on both clean visual conditions and paired supervision. The retained Figure 3 panels show inputs, planner, and renderer.

## 12. Training Bernini's planner and renderer

1. **Planner, 256p/2 FPS:** ViT flow matching learns target semantics; text next-token prediction retains language/understanding.
2. **Renderer, 480p/16 FPS:** VAE latent flow matching trains video generation, updating DiT and text encoder.
3. **Joint, 480p/16 FPS:** combine three losses and later add chain-of-thought data.

Natural-transition supervision includes **20 million video pairs** from two clips of one real video and nearly **30 million image pairs** from tutorial keyframes. Propagated V2V, motion-aware V2V, and references add instruction alignment; adjacent-pair sampling drops gradually to zero in Stage II. Transition priors alone do not ensure non-target preservation.

## 13. Local and compositional control

Masks specify **where** (VACE/VOID), edited keyframes **what it looks like** at one time (AnyV2V/PropFly), references **which appearance** (TIDE/Bernini), and compositional instructions **which operation belongs to which subject/region** (CoinVE).

A correct operation on the wrong region is still failure. First frames cannot constrain objects appearing later; reappearance needs temporal correspondence. Local preservation depends on region binding and how outside-region evidence enters generation.

## 14. PropFly

A frozen Wan teacher evaluates the same noisy input under low/high CFG, constructing online one-step clean-estimate pseudo-pairs for condition changes. A VACE-style adapter learns Guidance-Modulated Flow Matching; condition projections and attention are updated while the teacher is frozen.

An edited first frame usually supplied by an external image editor specifies target appearance; the full source supplies scene/motion. The learned task is propagating appearance through time, primarily preserving source motion.

## 15. CoinVE

Separate instruction queries represent each operation through Qwen3-VL and feed region/control branches. A mask predictor locates regions; GateNet adjusts operation scope; region-aware Q-Blending controls cross-attention and reduces attribute leakage.

The backbone combines **Wan-14B and Qwen3-VL-8B**. CoinVE-200K provides **two to five operations per sample**, per-operation masks, and a composite mask.

Evaluate individual-operation success, all-operation success, and non-target preservation. Related resources: CoVEBench, ReBind.

## 16. Motion, action, and camera control

Action text specifies events/intent; pose/depth specifies body/geometry; point tracks specify identity, position, visibility, and motion; camera paths change viewpoint and reveal new regions.

“Approach the cup, pick it up, drink” requires ordered contact and object interactions beyond one trajectory score. Appearance propagation usually preserves motion, while action substitution must release that constraint. Smoothness is not action completion. Examples: DynaEdit, Goku, MotionV2V, NeoVerse, World in World.

## 17. MotionV2V

TAPNext extracts sparse source 2D point tracks. Users specify target motion/timing with Bezier curves. A trained ControlNet-like DiT branch controls a **frozen CogVideoX-5B** while clean source RGB supplies appearance.

Frame interpolation, time resampling, and spatial transforms construct pseudo-counterfactual pairs with motion differences and tracks. Target tracks provide extra supervision for displacement; contact relations still depend on generative priors.

## 18. Action substitution is not appending

Instruction: “The man does not walk toward the door; instead, he drinks water.” The edited example adds drinking near the end but preserves the original walking.

The target event appears, yet the source event is not replaced. A successful substitution requires both presence of the new action and disappearance of the replaced action. This is an example diagnosis, not a general performance score.

## 19. VOID: counterfactual deletion

Delete an object and regenerate interactions affected by its absence. A quadmask separately labels deletion, affected, overlap, and protected regions; overlap permits counterfactual movement through the old object's position.

The pipeline uses source RGB, quadmask, and description, with VLM/segmentation preparation, generation, and optional flow-guided second-pass refinement. Removing a catcher can require changing the ball's later path. Preservation is defined by the intervention, allowing necessary consequences to change.

## 20. PhysEditWorld

UE5 changes gravity while replaying identical controls with fixed scene, initial state, controller, and camera rules. Videos, actions, and physical states are recorded. For a jump, **1.0g** lands earlier than **0.1g** under the same initial conditions/input.

LoRA training on Wan2.2/LingBot-World teaches response to gravity conditions; reported examples show changed falling motion. Current evidence concerns gravity-conditioned generation/replay. Editing gravity in a real source video while preserving other content remains unverified.

## 21. World models and video editing

World in World uses visual/geometric evidence for camera rerendering. NeoVerse uses dynamic Gaussians plus completion, with appearance editing in its appendix. ActionSplice changes motion/camera controls during an ongoing rollout. PhysEditWorld supplies gravity-replay supervision.

Source-video editing changes existing observations and checks non-target preservation; rollout intervention changes generated actions/state and checks response, prefix preservation, and later consistency. Camera tests concern viewpoint consistency; action/gravity tests must also verify trajectories and interactions.

## 22. World in World

Clean visual states store observation, warp, and geometric evidence with camera/time/validity metadata. Correspondence-guided attention routes evidence; evidence-wise CFG controls each source's influence.

The **LingBot-World-2 backbone is frozen**. Editing still needs an edited first frame, mask, and description. Main quantitative evidence is camera rerendering; distinguish validated abilities from prospects such as long-term memory. Related work: NeoVerse, GaussianDWM++.

## 23. Explicit scenes, ongoing chunks, and paired branches

**NeoVerse:** reconstruct dynamic Gaussians from monocular video and use generation to complete unseen views.

**ActionSplice:** a trained corrector updates an ongoing chunk when new control arrives. Receipt step r is a solver step; boundary m is output-video time. CST-T corrects the suffix, with strict prefix preservation in the transport representation; final pixels still need testing.

**Twin Rollouts:** shared randomness defines counterfactual branching comparisons, with experimental validation still pending in this presentation.

## 24. Long video and streaming

**MLV-Edit:** training-free offline chunk extension with boundary blending/global anchors; overly strong anchors can suppress real changes.

**LiveEdit/JoyAI:** trained source-aligned causal editors and DMD reduce steps but must handle generated-history errors.

**SVEET/StreamEdit:** transfer offline control into streaming models or organize training-free dual-branch sampling.

What crosses boundaries—pixels, latents, KV, or references—sets persistence. Report first-frame latency, steady throughput, peak memory, total duration, and duration-dependent drift; offline duration, causal output, and real-time response are distinct goals.

## 25. JoyAI-Video-Edit

T2I/T2V/I2I/V2V pretraining gives bidirectional editing; causal adaptation with Source-Anchored DMD yields **two-step sampling**; AR distillation, KV caching, and causal VAE support long rollouts.

Steady operation uses **eight RGB frames per chunk**, bounded KV, a first-chunk sink, and continuous source inputs. Reported **30.19 FPS on B200 at 720×1280** combines few-step distillation, FP8, kernels, and VAE optimizations. Quantitative long-horizon evidence reaches **one minute**.

Throughput is not initial latency; an open-ended interface still requires long-horizon drift testing.

## 26. SVEET

Learn stylization/inpainting/depth controls on bidirectional Wan2.1-VACE-1.3B with temporally independent attention and task-specific branches. Transfer control to a **frozen causal backbone** using orthogonal projection of LoRA updates to reduce conflict with the causal feature gap.

Bidirectional training sees future context that causal rollout lacks. Masks/depth are additional task conditions and must be counted. A frozen deployment backbone does not mean no offline control training.

## 27. MSEditor

Depth/camera reprojection creates multi-view proxy supervision for consistent appearance edits across cuts. Cross-Shot Packing and a Supervisory Adapter combine shots/conditions in one token sequence; sparse cross-attention shares identity and target appearance.

The backbone is **Wan2.1-14B**; inputs include source, masks, and an edited first frame. Difficult tests involve subject absence/reappearance and large viewpoint changes, beyond adjacent-shot similarity.

## 28. MMLVE-Agent

Locate shots/entities, assign instructions, render using before/after references through HappyHorse 1.0, then inspect and revise prompts using positive/negative feedback. A Global Memory Card shares visual references across shots.

The benchmark has **25 cases**; valid denominators and service-refusal handling affect means. Cross-shot consistency can arise from external reference management as well as model-internal attention.

## 29. Multi-turn editing needs current edit state

Keep immutable original identity; change a red shirt to black; change the background while retaining black; undo the shirt change while retaining the background.

Memory-V2V retrieves relevant history, dynamically tokenizes/compresses it, and injects it into the DiT. Selective undo also requires records of active, overwritten, and revoked edits with their object/scope. Historical images alone cannot identify which changes should remain.

## 30. Apply, hold, undo

The example changes the left person's clothing to black and the right person's sweater to dark blue, keeps both in a second turn, then restores original colors in a third.

Inspect operation-to-person binding, persistence of valid edits, and restoration in the same video. Success requires all three, not just one target frame.

## 31. Editing agents

**Aurora:** a Qwen3-VL-8B LoRA agent retrieves references, grounds objects, and makes structured plans; Wan2.2-TI2V-5B renders pixels, with Qwen3.5-4B supplying editing conditions.

**MMLVE:** assigns shots, maintains target appearance with a Global Memory Card, diagnoses failures, and revises prompts for an external editor.

To attribute gains, fix editor/call budget and vary retrieval, assignment, and repair. Record tool accuracy, edit success, calls, waiting time, service refusals, retries, and final failure rate.

## 32. Where target videos come from

Synthetic editing of real sources (Senorita/InsViE) preserves source correspondence but can inherit failed edits/filter bias. Paired I2V generation (Goku movement) may alter motion and backgrounds together. Online teacher estimates (PropFly) inherit teacher limits; simulation replay (PhysEditWorld) inherits variable/domain coverage.

Check identity, background, and motion mismatches outside the target. Record why difficult examples are filtered and how that changes the task distribution. Pair validity, not sample count/task labels alone, determines supervision quality.

## 33. What counts as a successful edit?

**Instruction following:** correct object, attribute, action, event order, region, and time; evaluate every operation and all-operation success.

**Preservation:** identity, background, active earlier edits, and temporal/shot/turn history, while allowing necessary counterfactual consequences.

**Quality/coherence:** appearance, flicker, motion/contact, long-horizon accumulation, and audiovisual content/synchronization where relevant.

High source similarity may indicate either successful preservation or no editing at all. Sources include VEFX-Bench, CoVEBench, JAVEdit, and the September 26 local benchmark audit.

## 34. Choose benchmarks by the question

Visual editing: FiVE/IVEBench/VEFX. Compositional binding: CoVEBench/CoinVE-Bench. Motion/structure: Goku-Bench/MotionV2V. Physics/world diagnostics: CRONOS/What-If World.

Inspect instructions, preservation, quality, per/all-operation completion, event/trajectory/camera outcomes, and non-target changes. Text-only, edited-keyframe, mask, and track interfaces supply different amounts of target information. Preserve missed-edit, wrong-entity, collateral-change, and drift failures. Generation/physical-prediction diagnostics should not be merged into instruction-edit rankings.

## 35. Can the judge detect no editing?

Return the source directly as output to test instruction-following discrimination. The September 26, 2026 protocol snapshot reports:

- **VEFX Motion33:** no-edit IF **2.7089**, scale 1–4, Reward-4B; higher than tested editors under that protocol.
- **Omni Temporal-200:** Overall **33.340**, full video, Qwen3-VL-32B; higher than existing editor results in that setting.
- **IVEBench Short64:** IS **1.6875**, scale 1–5, Qwen2.5-VL-72B; this setting gives unedited outputs low scores.

These are different scales, not directly comparable numbers. No-edit is excluded from editor rankings and diagnoses conservative-output misclassification.

## 36. Evaluation protocol

Specify sampled evidence (for example 12 frames versus full video), time positions, audio, resolution, judge version/prompts, and separate completion/preservation/quality rubrics. Calibrate with no-edit, human disagreements, failure rates, and valid denominators.

The local audit finds score/ranking sensitivity to frame versus full-video inputs, with direction depending on judge capacity. Fix cases/interfaces, retain failures, report components and intervals. More context provides more evidence, not automatically greater accuracy.

## 37. Action and object interaction

Ground actions in existing source instances: pick up the original floor bone, rather than create a replacement. Verify contacts, grasping/pouring/releasing, penetration/sliding, and state changes along time. Multi-agent handovers require correct participants, handoff timing, and object continuity.

Replacing a throw with placing the same ball in the original box requires the old throw to disappear and necessary consequences to change. Source identity/geometry/state must become usable action/contact constraints. Evaluate each interaction and all interactions together.

## 38. Dog–object interaction

Task: the dog picks up the **original bone on the ground**. Source/archived-target/LucyEdit posters are at **2.40 seconds**; Omni Flash at **3.25 seconds**.

The original bone is tan; the archived target starts with a differently shaped white bone already in the mouth. LucyEdit leaves the original bone on the ground and changes fur color. Gemini Omni Flash approaches the bone near the end, without visible lift-off in the clip.

A mouth-held-bone image alone is insufficient. The same object must move continuously from ground to mouth with plausible contact and later motion.

## 39. History and multi-turn editing

Keep visual evidence and a current edit-state record. Compare last-output, full-history, and structured records; test identity/persistence under compression. Overwrites such as blue-to-red-to-green need correct reference resolution and active-color tracking.

Selective undo must retain unrelated edits and revisit dependent steps: undoing a handover may invalidate later receiving/placing actions. Occlusion, shot changes, and repeated re-encoding challenge identity/state recovery. KV stores only some computational history, not complete edit semantics. Compare memory policies under fixed read/memory budgets.

## 40. Recover intervenable state from source video

What geometry, contact, and velocity are observable, and what hidden-state uncertainty remains? Compare 2D tracks with 3D state after occlusion. Translate instructions such as pickup into instance identity, contact time, and lift-off conditions.

After an intervention, change required recipient/object responses while preserving unrelated content. Compare one-shot generation with state-feedback correction. Hidden geometry, mass, and friction may be estimates; incorrect estimates corrupt predictions. Counterfactual training pairs require verifying interventions/consequences and excluding editing-artifact shortcuts.

## 41. Agents and world-model planning

Plans must translate objects, shots, and operation dependencies into executable masks/tracks/references/state. Fix the editor while comparing condition interfaces and separately record grounding, control, and rendering errors.

Verifiers should detect wrong-object substitution, false contact, forgotten history, and no-edit. Repairs should retain successful regions. Under matched call budgets, compare retries, rollback, latency, completion, and stopping reasons.

Agent proposals, world-model predictions, editor outputs, object IDs, active edits, and version dependencies must agree. Value requires executable plans, localized failures, recoverable edits, and higher real task completion under equal budgets.

## 42. Benchmark design and judge reliability

Include contact, original-object reuse, event substitution, and history-dependent sessions. Calibrate judges on no-edit, replacement-object, and wrong-order negatives, reporting misclassification. Match sparse/full-video evidence, add event timestamps, and check brief contact failures.

Group models by text/mask/track inputs and generation budgets; retain refusals, retries, costs, and confidence intervals. Multiple futures may be valid: define acceptable outcomes through objects, events, and active history rather than one target-similarity score.

Audit train/test overlap, pair/synthetic bias, and hard-case filtering. Benchmarks should localize wrong objects, contact failures, residual old actions, and forgotten edits with transparent evidence and task cost.
