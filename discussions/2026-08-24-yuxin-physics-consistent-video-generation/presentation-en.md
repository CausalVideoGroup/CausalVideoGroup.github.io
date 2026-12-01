# Physics-Consistent Video Generation: Who Teaches the Generator Physics?

## 1. Physics-consistent video generation

Yuxin Wang · August 24, 2026 · CausalVideoGroup.

Who teaches the generator physics? The report examines external simulation, explicit control, learning through training, and inference-time correction. It is not a simple chronological replacement of external by internal physics.

Two recurring questions are where physical knowledge resides—generator, conditions, auxiliary modules, or inference system—and whether a method follows supplied motion outcomes or infers a future from force, mass, and material conditions. Framing source: Lin et al.'s 2025 physics-cognition survey.

## 2. A realistic image does not establish a correct world

Smooth-looking evolution can still violate physics: falling objects hover or accelerate incorrectly; collisions lack appropriate changes in direction, speed, or deformation; matter appears/disappears; objects interpenetrate without contact response; unsupported bodies continue their motion.

Temporal smoothness and appearance continuity are useful prerequisites, not sufficient evidence of correct gravity, contact, conservation, or material response. These conceptual failure examples establish categories rather than quantitative findings. Sources: VideoPhy, PhyGenBench, Physics-IQ.

## 3. What physical consistency means

Object motion, interactions, and state changes in generated video should agree with real-world physical laws. Given a state and conditions, can a plausible mechanism explain subsequent evolution?

Examples include kinematics (position, velocity, acceleration), dynamics (force, mass, contact; F=ma), conservation/boundary constraints, and material/field behavior (rigid bodies, fluids, elasticity/plasticity, light, heat).

These are examples, not a capability hierarchy. Quantitative work concentrates on kinematics and Newtonian rigid bodies; broader material/fluid/thermal judgments often rely on people or VLMs. Sources: Morpheus, PhyGenBench.

## 4. Multiple sources and locations of physical knowledge

Simulators compute explicit states/trajectories before rendering. VLMs and learned dynamics plan or predict motion and supply supervision. Data, representations, and rewards modify weights during training/post-training. Search, guidance, and refinement seek better samples at inference.

One system can combine several routes: PhyCo, for example, uses simulated data, property maps, and VLM reward. For each method, distinguish which component changes and whether the evidence demonstrates following an outcome or inferring it from physical conditions. Sources: the Generative Physical AI and Physics Cognition surveys.

## 5. Knowledge source by entry stage

- **Simulator/explicit state:** initial-state planning; simulated training data/properties; flow/track/map control; reconstruction followed by simulation.
- **VLM/video understanding:** event/coarse-trajectory plans; representation/reward supervision; prompts/guidance; judges/verifiers.
- **Real or simulated video:** supervised/preference training and reference futures.
- **Human/model feedback:** rule descriptions, DPO/RL, online selection, ranking/retries.
- **Measurable laws:** equation priors, loss/reward, constraint guidance, and law residuals.

The matrix is a coordinate system, not a maturity ranking. Internalizing supervision is not automatically better; external simulation can be easier to verify, while learned internal knowledge may generalize more openly with weaker guarantees.

## 6. Audit each component and each claim

Ask whether generator weights or prediction targets change; whether an auxiliary dynamics/VLM/reward module is trained; whether inputs require trajectories, force, materials, or ground truth; and whether inference adds sampling/search/correction.

An evidence ladder runs from examples/VLM scores through measurable laws, parameter extrapolation, single-variable interventions, and mechanism stability across appearances.

A better full system does not locate its knowledge source. Best-of-N does not add knowledge to frozen weights; trained weights alone do not prove compositional laws. Mechanism claims require controlled, stable responses to unseen conditions. Examples: LikePhys, WMReward.

## 7. Let simulation compute motion and generation render it

A typical pipeline estimates geometry, materials, contacts, and velocities from text/image/interventions; computes evolution with simulation or learned dynamics; converts it to trajectories, flow, or property maps; then renders/refines video.

This separates motion computation from visual synthesis. Correctness depends on initial-state estimation, parameters, boundary conditions, and simulator coverage. Typical changes are auxiliary modules, input controls, and inference rather than necessarily the generator backbone. Examples: GPT4Motion, PhysGen, PSIVG.

## 8. Classical simulation pipelines

**GPT4Motion, 2023:** GPT-4 writes Blender scripts; the physics engine supplies basic motion and diffusion supplies appearance.

**PhysGen, 2024:** understand one image, simulate image-space rigid-body motion, then refine with video diffusion.

**PSIVG, 2026:** recover 4D structure from a template video, simulate trajectories, and correct generation in a simulator-in-the-loop system.

Tighter coupling does not eliminate simulation. More precise trajectories do not establish correct state: wrong geometry, materials, or contacts can be simulated very accurately.

## 9. Initial state can be harder than the solver

A single image leaves 3D shape/thickness/occlusion, mass/material/friction/restitution, contacts/support/connections, initial velocity/angular velocity, and external forces underdetermined. Several hidden states can explain the same projection and lead to different futures.

PhysMotion builds a 3D Gaussian representation from one image, simulates intermediate motion with continuum/MPM dynamics, and refines appearance with diffusion. Its system exposes the identifiability problem: an accurate simulator can only give conditionally correct predictions when initial state is ambiguous. Benchmarks should record observability of that state.

## 10. Motion outcomes versus physical causes

**Outcome-like controls:** mask sequences, depth/edges, optical flow, and 2D/3D trajectories often specify much of the future already. Evaluation primarily tests control following and rendering: “follow this path.”

**Cause-like conditions:** position/velocity, force, mass, friction, restitution, and material still require the future to be inferred: “what happens under this force?”

Both are useful but support different physical-understanding claims. Stronger evidence fixes scene/appearance, changes one physical variable, and checks lawful responses and cross-appearance generalization. Examples: InterDyn, PhysCtrl, PhyCo.

## 11. InterDyn: infer responses to one controlled entity

Given an initial scene and a driving entity's mask sequence, the model generates responses of other objects, potentially including rotation after impact, sliding to rest, or chain interactions. Multiple futures can be sampled.

This goes beyond rendering every object's supplied path, but the complete mask sequence already specifies driving-object positions and collision timing. InterDyn freezes the SVD backbone and trains a control branch. It lies between outcome following and physical inference, rather than demonstrating inference from force alone.

## 12. VLMs as physical planners

VLIPP uses a VLM to turn open-world common sense into event order and coarse trajectories, synthesizes temporary motion, extracts optical flow, and conditions video generation with it.

The chain can propagate planning hallucinations, temporary-motion errors, and flow errors. Coverage may exceed handcrafted simulator assets, but semantically plausible motion does not guarantee quantitative laws.

DiffPhy also uses language/multimodal models, but belongs in training supervision because their physical context and feedback fine-tune the generator. Classify by intervention, not the presence of a VLM.

## 13. Learned dynamics modules

**NewtonGen:** Neural Newtonian Dynamics maps state/parameters into latent dynamics guidance, learning positions, velocities, and general evolution with initial-condition and parameter control.

**PhysCtrl:** trajectory diffusion maps 3D points, force, and material into trajectories for elastic, sand, plasticine, and rigid objects, then drives video generation. Its project reports **550,000 simulated animations** for trajectory-network training; this indicates supervision scale, not a controlled efficiency comparison.

Physical knowledge mainly resides in these separate dynamics modules. Receiving their outputs does not establish that the video backbone internalized complete dynamics.

## 14. PhyCo: simulation leaves inference, conditions remain explicit

Simulation varies friction, restitution, deformation, and force to produce **100,000+ videos** with pixel-aligned physical property maps. A ControlNet is supervised, then improved using VLM question-answer rewards for attribute control.

Inference uses an initial image, text, and property maps, without an online simulator or geometry reconstruction. The official project states that the Cosmos-Predict2 video backbone is frozen: the trained component is ControlNet.

The precise claim is a learned plug-in physical-control interface, not that the full base generator has learned general physics.

## 15. Changing how the model generates

Physics can enter through real/simulated data, temporal/physical training objectives, foundation-feature alignment, preferences, measurable rewards, and latent-state prediction. These change weights, representations, or prediction targets in different components.

Inference-time search/guidance changes output without necessarily changing generator weights. Separate model-level modifications from system-level selection. Examples: PISA, VideoREPA, WMReward.

## 16. PISA: what can a little physics data teach?

Controlled free-fall simulations provide specialized data for supervised fine-tuning; a physical reward further adjusts behavior. Improvements are strongest near training heights, velocities, and appearances. Extrapolation to unseen parameters is unstable, and one falling behavior does not demonstrate compositional general physics.

The positive result is that post-training can teach a behavior family. An alternative explanation remains fitting a downward-motion template rather than an intervenable gravity mechanism. PISA is useful because it exposes both gains and generalization/distribution-modeling limits.

## 17. A physics curriculum in training data

**WISA:** decomposes laws into textual descriptions, qualitative categories, and quantitative attributes; the camera-ready version uses WISA-80K.

**Synthetic video:** systematic initial-state/parameter changes give paired, measurable interventions.

**PhysVid:** describes states, interactions, and constraints for local temporal blocks and uses negative-physics prompts at inference.

**DiffPhy:** an LLM supplies physical context and an MLLM supplies training supervision for video diffusion.

More explicit supervision can still teach class or motion templates. Temporal correlation is a prerequisite, not a substitute for contact, force, and material modeling.

## 18. Borrowing representations from video models

VideoREPA aligns a generator's intermediate features with a frozen foundation model's spatiotemporal token relations, transferring structural priors while retaining denoising/generation.

MoAlign argues that general representations entangle appearance and motion, and learns a more motion-focused subspace through optical-flow supervision.

Improved spatiotemporal/physics benchmarks show useful transferred representations, but do not alone establish interpretable states that respond to mass, force, or friction interventions. Better motion statistics may still be correlations.

## 19. Correcting generation through feedback

- **2024, AI Feedback:** VLM binary feedback for dynamic interactions, compared with simpler CLIP/flow rewards.
- **June 2025, RDPO:** reverse sampling from real videos automatically constructs physical preference pairs.
- **August 2025, PhysHPO:** instance/state/motion/semantic preference levels.
- **November 2025, PhysCorr:** dual rewards distinguish within-object stability from between-object interaction.

All update generation according to an evaluator-defined objective. Ask whether feedback comes from humans, VLMs, real video, or verifiable laws, and whether the model exploits shortcuts such as visual cleanliness or smoothness instead of physics.

## 20. Verifiable physical rewards

NewtonRewards extracts physical proxies using frozen optical-flow and appearance tools, then rewards lower law residuals. Examples include nearly constant acceleration, mass-like conservation to prevent shrinking/disappearance, and local collision/motion constraints.

This moves from overall plausibility judgments toward repeatable sample-level calculations. Optical flow approximates velocity; higher-level appearance features approximate mass-like signals. Both measurement error and narrow law coverage remain limitations.

Public rules are easier to audit than a single VLM score, but narrower measurable laws generally cover fewer open-world phenomena. The report avoids adding unverified numerical claims for related PhysRVG work.

## 21. Latent physical dynamics as prediction targets

DreamWorld combines pixels with multiple foundation-model features to integrate geometric, semantic, and spatiotemporal information into a world representation.

Phantom jointly predicts future video and latent physical dynamics, bringing the states governing evolution into the prediction target.

Three tests remain: can the latent be interpreted as physical state; can changing force/mass/material produce directed changes; and does the same mechanism transfer across appearances? Better latent/video performance alone does not establish a stable intervenable mechanism.

## 22. Inference may reveal existing useful signals

WMReward uses V-JEPA-2 world-model prediction surprise to score candidates, supporting Best-of-N, gradient guidance, or both. Seeking Physics in Diffusion Noise trains a lightweight verifier on intermediate video-DiT features and prunes low-scoring trajectories early.

Neither updates video-generator weights. The results support a better combination of existing model and scorer, and predictive physical-plausibility signals in frozen features, rather than newly internalized physics.

Include candidate count, scorer bias, and additional compute in comparisons.

## 23. Sampling can damage existing motion priors

PhaseLock / Physics in 2-Steps observes that early few-step outputs can retain better motion structure while later visual refinement improves texture but erodes motion phase. It extracts an early motion prior and injects it into full denoising through latent-delta guidance.

Self-Refining Video Sampling reuses the frozen generator as a denoising autoencoder, with predict-and-perturb inner loops and uncertainty-based selective refinement, without an external VLM.

Physical failure may reflect insufficient knowledge, representations, objectives, or sampling—not just missing physical training.

## 24. Stronger model or stronger system?

- Physical data changes weights and improves behaviors/benchmarks, without establishing general cross-law mechanisms.
- Representation alignment changes intermediate features, without proving interpretable physical state.
- Preferences/rewards change weights and evaluator scores, without establishing evaluator-independent generalization.
- Latent dynamics change prediction targets, without proving stable interventions.
- Inference alignment changes search/sampling, without internalizing physics in weights.

Specify whether the updated component is a backbone, adapter, ControlNet, independent dynamics network, or reward model. System claims also require evaluator, candidate-count, inference-budget, and failure-mode reporting.

## 25. Benchmarks evaluate different objects

Open-text generation asks whether final video follows semantics and physics. Real-observation continuation compares predicted futures with controlled experiments. Trajectory/law tests measure residuals, conservation, or invariants. Internal-preference probes compare model likelihoods of valid/invalid clips. Evaluator tests ask whether a judge detects physical errors.

One ranking cannot simultaneously establish output quality, internal understanding, and evaluator accuracy. Inputs, freedoms, assumptions, and questions differ. Examples: VideoPhy, Physics-IQ, Morpheus, LikePhys.

## 26. Open-world benchmarks: broad but judge-dependent

**VideoPhy to VideoPhy-2:** separate semantic adherence from physical common sense, then extend action-centered, fine-grained rules and hard examples.

**PhyGenBench/Eval:** mechanics, optics, heat, and materials, judged through key phenomena, temporal behavior, and overall naturalness.

**PhyWorldBench:** basic/composite motion, humans/animals, and anti-physics prompts.

These offer coverage but often lack measurable complete initial state/ground truth. Visual quality can confound physical judgment; VLMs may rationalize incorrect outcomes. Keep semantic success, appearance quality, and physical validity separate.

## 27. Real futures, law residuals, and internal preferences

**Physics-IQ:** initial observations from controlled real experiments; compare generated futures with repeated experiments' motion regions/evolution. Does prediction match this physical system?

**Morpheus:** extract 2D trajectories and test dynamical equations, energy, acceleration, and momentum invariants. A future need not be unique to satisfy a law.

**LikePhys:** use visually matched valid/invalid video pairs and compare the diffusion model's own likelihood preference. This probes internal ranking, not generated appearance quality.

Stronger quantitative control usually narrows conditions. Different data versions/settings should not be mixed into one scale or size ranking.

## 28. Audit the benchmark itself

Physics-IQ Verified audits prompts, ground-truth activation, scoring, and aggregation. The report gives **57.6%** of samples with at least one potential measurement issue; **69/198 prompts (34.8%)** judged unclear; and **Kendall tau .46** between original/verified rankings of six models.

Because multiple protocol components change, absolute scores are not directly comparable across the two versions; rank changes can be discussed cautiously.

Avoid circular evaluation by separating training rewards and final judges. Sanity-check real videos and known counterexamples, report multiple seeds and Best-of-N cost, separate semantic/visual/physical failures, and combine open-world judgments, measurable laws, and human evidence.

## 29. Discussion: transferable physical mechanisms

Simulation, explicit control, learned supervision, and inference optimization will coexist. The unresolved goal is a mechanism that generalizes across scenes, responds correctly to physical-variable changes, and remains stable over time.

1. Should physical state be explicit and interpretable, or implicit in generator latents?
2. When search finds more plausible videos, is that generator capability or system capability?
3. Can a fixed scene with isolated changes to force, mass, or friction establish lawful responses?

A proposed comparison fixes backbone and budget, varies supervision interfaces, and tests unseen parameters, appearances, combinations of laws, and longer horizons. These are presentation discussion prompts, not recorded decisions.
