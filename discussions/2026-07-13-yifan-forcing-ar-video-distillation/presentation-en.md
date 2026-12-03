# Forcing Series: The Evolution of AR Video Distillation

## 1. Forcing series: autoregressive video distillation

Technical evolution, 2024–2026; updated through July 2026. This 28-slide report follows the problems, corrections, and branches that turn bidirectional video diffusion into a few-step causal streaming generator.

The core transformation is bidirectional to causal, and roughly 50 diffusion steps to 1–4 streaming steps. The recurring recipe combines ODE/consistency-model initialization, self-rollout, and distribution matching distillation (DMD).

## 2. Two coupled errors

Compressing 50 diffusion steps into 1–4 can reduce visual quality and dynamics: DMD may blur and consistency models may underproduce motion. Autoregressive generation then puts those outputs back into the KV cache, accumulating drift, forgetting, repetition, and motion stagnation.

Few-step errors contaminate history; contaminated history makes the next few-step prediction harder. The target is simultaneously high quality, low latency, long-term stability, and interaction.

## 3. A chain of progressively exposed problems

1. **No streaming:** bidirectional attention needs the future; CausVid introduces causal generation.
2. **History mismatch:** clean training history versus imperfect generated history; Self Forcing.
3. **Initialization mismatch:** a bidirectional teacher does not define the causal flow map; Causal Forcing.
4. **Long-horizon accumulation:** drift, overexposure, repetition beyond training duration; Rolling/Self-Forcing++.
5. **Long student, short teacher:** a five-second teacher cannot teach dependencies over tens of seconds; Context Forcing.
6. **Fixed-sink side effects:** copying the first frame and weakening motion; Reward Forcing.
7. **One-step collapse:** quality, motion, and stability conflict; Causal++, One-Forcing, rCM.
8. **Expensive history:** cache growth and unhelpful context; Light, Dummy, Relax, Echo.

## 4. CausVid: the basic recipe

CausVid establishes a causal architecture, ODE initialization, and asymmetric DMD. A high-quality bidirectional teacher attends over the full video and uses about 50 network evaluations. Its probability-flow ODE trajectories initialize a causal student. A block-causal student is then trained with DMD while the teacher remains bidirectional; inference uses four network evaluations.

Later forcing methods modify different components of this recipe. Source: *From Slow Bidirectional to Fast Autoregressive Video Diffusion Models*, CVPR 2025.

## 5. CausVid: block-causal video DiT

Causality is between chunks, rather than strictly between individual frames. Bidirectional attention within a chunk retains local motion modeling and reuses pretrained weights; cross-chunk attention sees only the current and previous chunks.

A 3D VAE independently encodes chunks of **five latent frames**: C1 covers frames 1–5, C2 6–10, C3 11–15, and C4 16–20. The attention matrix is block lower triangular: each chunk attends bidirectionally within itself, accesses earlier chunks, and masks future chunks. After a chunk finishes, its keys and values are cached before generating the next.

Source: CausVid §4.1.

## 6. CausVid: four-step ODE initialization

Sample a full-video Gaussian latent z, solve the bidirectional teacher's dense probability-flow ODE from noise to clean video, and save solution pairs offline. Select the solutions at the student's four inference times and regress the causal student toward those points.

The four stages move from coarse structure through structure and detail to a clean latent. This gives DMD a stable starting point. The reported implementation uses approximately **1,000 teacher ODE solution pairs**. Source: CausVid §4.3.

## 7. CausVid: asymmetric DMD

The four-step causal student rolls out a video. Add noise at a randomly sampled time to its generated sample. A frozen bidirectional teacher estimates the data score, while an online critic estimates the generator score on the same noisy sample.

The difference **data score minus generator score** provides the DMD gradient for the student. The critic is updated separately using denoising loss on generated samples. “Asymmetric” describes a bidirectional teacher and a causal student: the teacher keeps global supervision while the trained student streams chunks sequentially. Source: CausVid §4.2.

## 8. Self Forcing: use the student's own history

Teacher forcing conditions on real or clean history during training, but inference only has imperfect student outputs. This is exposure bias: training and testing conditions differ.

Self Forcing executes an actual autoregressive rollout during training. Each chunk conditions on previously generated student chunks, and DMD supervises the complete video. Training is therefore closer to inference and uses on-policy histories. Source: *Self Forcing*, NeurIPS 2025.

## 9. Causal Forcing: initialization must also be causal

Self Forcing fixes the rollout distribution but retains a bidirectional-teacher-to-causal-student initialization mismatch. A teacher that sees the full future gives a conditional-expectation solution rather than the student's causal conditional flow map.

Causal Forcing first trains a many-step autoregressive diffusion teacher with teacher forcing. It initializes the few-step student from this causal teacher's probability-flow ODE, then applies self-rollout asymmetric DMD refinement. Source: *Causal Forcing*, ICML 2026.

## 10. Main lineage and four branches

Bidirectional diffusion supplies quality but is slow and cannot stream. CausVid adds ODE initialization and asymmetric DMD; Self Forcing aligns training with student rollouts; Causal Forcing restores the causal flow map using an AR teacher.

The report then separates four branches:

- **Latency/few steps:** Causal Forcing++, One-Forcing, Causal-rCM.
- **Long-video stability:** Rolling, Self-Forcing++, Reward, Context, LongLive, LongLive-2.0/RAG.
- **Systems/memory:** Light, Dummy, Relax, Deep, Echo, Pyramid.
- **Interactive applications:** MotionStream, RealCam, Lip, MV, minWM.

## 11. Four long-horizon intervention points

All seek to stop errors growing beyond the training horizon, but change different components:

- **Rolling Forcing changes generation:** jointly denoise chunks at different noise levels in a rolling window.
- **Self-Forcing++ changes supervision samples:** extract short windows from long student rollouts for local teacher correction.
- **Reward Forcing changes anchors and objectives:** update an EMA sink and favor dynamic samples in DMD.
- **Context Forcing changes teacher information:** give teacher and student matching long history, compressed through slow/fast memory.

## 12. Long horizons: generation and dynamic anchors

**Rolling Forcing:** strict frame/block causality immediately transmits each error to the next prediction. Jointly denoise several frames in a rolling window, progressively increase noise toward the future, retain a first-frame attention sink, and distill over the expanded window. The report describes reduced error growth and real-time minute-scale generation.

**Reward Forcing:** a fixed first-frame sink stabilizes appearance but can copy the opening and suppress motion. An EMA sink absorbs tokens leaving the sliding window while keeping cache size fixed. Re-DMD reweights samples using a VLM dynamics reward. The goal is stability with less first-frame copying and motion decay.

## 13. Long horizons: teacher supervision

**Self-Forcing++:** let the student generate well beyond training duration, sample short windows, have a short bidirectional teacher correct them, and distill corrections back. Backward-noise initialization renoises the selected student latent to retain its content relationship with earlier history. No real long-video data or long-video teacher is required.

**Context Forcing:** a short-context teacher and long-context student have unequal information. Give the teacher access to long history too. Slow Memory stores sparse long-term semantics; Fast Memory preserves recent detail and motion. This expands effective supervision within the compute budget.

## 14. LongLive: train long and test long

This neighboring line does not require the ODE-initialization-to-DMD pipeline.

- **LongLive:** frame-level causal AR, Streaming Long Tuning, short-window attention, Frame Sink, and KV recaching when prompts change. Train over the duration expected at test time to support minute-scale real-time interaction.
- **LongLive-2.0:** addresses memory, parallel-load balance, and throughput with balanced sequence-parallel teacher forcing, NVFP4 training, W4A4 inference, NVFP4 KV cache, and asynchronous streaming VAE. Optional LoRA converts four steps to two.
- **LongLive-RAG:** uses generated latent history as content-addressable external memory. Each block retrieves relevant old latents; Window Temporal Delta Loss reduces local redundancy. Retrieval makes old identity/context recoverable after a sliding window has drifted.

## 15. From 50 steps to one or two

The teacher typically uses 50 steps; CausVid/Self/Causal commonly use four chunk-wise steps. Causal Forcing++ and rCM target two steps with causal consistency distillation or teacher-forced consistency initialization. One-Forcing targets one step through DMD plus GAN stabilization.

The central tension is weak dynamics in consistency-based approaches versus blur in one-step DMD.

## 16. Redesigning initialization for one or two steps

- **Causal Forcing++:** full causal ODE trajectories are expensive. Learn local flow maps between adjacent times with an online teacher ODE step, followed by asymmetric DMD. Two-step generation lowers initial latency and training cost.
- **One-Forcing:** retain self-forcing DMD for distribution and dynamics; add adversarial image/video signals for sharpness and stable one-step AR rollouts.
- **Causal-rCM:** teacher-forced continuous-time consistency modeling supplies stable coverage; self-forced on-policy DMD sharpens the distribution. Its open recipe supports frame/chunk generation in one or two steps.

These objectives are complementary rather than interchangeable.

## 17. Alternatives to the full distillation chain

CausVid/Self use a bidirectional teacher, ODE initialization, and a DMD critic. Causal Forcing adds a many-step AR teacher. Other approaches reduce dependence on these components:

**AAPT:** student forcing plus adversarial post-training. **Resampling Forcing:** self-resampling simulates inference errors during training from scratch. **Mutual Forcing:** few-step and many-step modes share parameters and teach each other.

## 18. Three alternative training routes

- **AAPT:** directly make the causal generator a one-network-evaluation GAN, train on its own histories, and use causal adversarial post-training instead of the DMD critic recipe.
- **Resampling Forcing:** repeatedly resample the model's own outputs to construct histories containing the errors expected at inference. History routing controls the source of conditions; end-to-end training avoids an external teacher and online discriminator.
- **Mutual Forcing:** a native causal model shares parameters between slow and fast modes, with bidirectional self-distillation for synchronized audio-video generation. The teacher becomes the same model's slow mode, reducing architecture/capability mismatch.

## 19. Mutual Forcing: one model, two step sizes

The **fast few-step mode** uses 4–8 network calls and predicts average velocity across a large noise interval. Inputs include the noisy current block, generated history, interval endpoint, and text/first-frame/speech controls. It generates training history and produces audio-video at deployment. Stop-gradient slow-mode results supervise it; ShortCut enforces large-jump consistency and DMD improves distribution quality.

The **slow many-step mode** predicts instantaneous denoising velocity along the ODE. It receives a real current block with added noise, fast-mode history, time, and controls. Paired real audio-video plus sampled noise supplies the flow-matching target.

Both update shared parameters. Fast histories adapt the slow mode to inference conditions; the improving slow mode distills better targets back to the fast mode. Source: Mutual Forcing §3.3.

## 20. History becomes the systems bottleneck

After distillation, the question shifts to managing ever longer, noisier, more expensive history: which attention can be skipped, which frames matter, and how scenes are stored and recalled.

The map includes Light's chunk-aware sparsity; Dummy's short-history heads; Forcing-KV's static/dynamic split; Pyramid's Anchor/Wave/Veil heads; Relax's Sink/Tail/Dynamic History; Deep's Deep Sink and participative compression; LongLive-2.0's low precision and parallelism; Echo's scene recall/forgetting; and Context's slow/fast memory.

The common goal is long-term consistency with a bounded cache.

## 21. Sparse computation and heterogeneous caches

- **Light Forcing:** generic sparsity ignores AR dependencies. Chunk-Aware Growth progressively increases sparsity with chunk contribution; hierarchical frame/block masks preserve important history while reducing quadratic cost.
- **Dummy Forcing:** about a quarter of heads mostly attend to the current frame. Dynamically classify heads, allocate short or long memories, and pack context without retraining.
- **Forcing-KV:** static heads preserve structure; dynamic heads preserve motion. Use structured pruning for the former and segment-similarity pruning for the latter. Functional head types are stable across samples.
- **Pyramid Forcing:** Anchor heads need broad long history, Wave heads show periodic dependence, and Veil heads focus on first/nearby frames. Use heterogeneous lengths and ragged-cache attention.

## 22. History roles, repair, and scene memory

- **Relax Forcing:** dense history is costly and propagates errors/stale motion. Separate a global-stability Sink, a short-term-continuity Tail, and Dynamic History for structural motion guidance.
- **Deep Forcing:** ordinary sinks can cause quality decay, repetition, and slowing. A Deep Sink occupies half a sliding window; RoPE phases realign to current time; Participative Compression retains tokens still receiving recent attention. The report describes training-free extension beyond 12×.
- **Echo-Forcing:** prompt changes require saving scenes, responding to new content, and forgetting irrelevant history. Hierarchical Temporal Memory, Scene Recall Frames, and difference-aware decay support transitions and distant scene recall under a fixed cache.

## 23. Applications beyond real-time generation

Forcing recipes extend to interactive world models, but each application needs its own control interface, supervision, and consistency constraints:

- MotionStream: drawn trajectories, object motion, and camera control.
- RealCam: interactive novel camera views from monocular video.
- Lip Forcing: identity, visual quality, and speech synchronization.
- MV-Forcing: temporal extension with cross-view geometry.
- minWM: a complete data, control-training, distillation, and streaming-deployment pipeline.

## 24. Real-time motion and camera control

**MotionStream:** train a high-quality bidirectional control teacher, then distill a streaming student using Self Forcing. Trajectory/camera/motion-transfer conditions, self-rollout DMD, sliding-window causal attention, and sink/rolling KV maintain constant context. The report gives up to about 29 FPS and indefinite interaction.

**RealCam:** interleave source and target frames into synchronized context pairs for causal distillation. A cross-frame in-context-learning teacher trains a Self-Forcing/DMD student; LoopAug addresses inconsistency around closed camera loops. The result targets real-time variable-length camera-controlled video-to-video generation.

## 25. Specialized world-model constraints

**Lip Forcing:** reference identity and speech synchronization can conflict under CFG. Distill only the teacher trajectory's most reliable synchronization window. A 14B teacher trains a two-step causal student using Sync-Window DMD and SyncNet reward, without inference CFG.

**MV-Forcing:** combine temporal and view autoregression. Reconstruct a source view and render geometric priors for target views; spatiotemporal self-forcing plus DMD bridges long duration and multiple views through 4D geometry.

**minWM:** an open full-stack recipe trains a camera-controlled bidirectional model, an AR diffusion teacher, causal ODE/consistency initialization, and asymmetric DMD, then deploys streaming generation across open backbones.

## 26. Two meanings of consistency

**Diffusion-time consistency** concerns one content instance at different noise times. Different noisy starting points should recover the clean result associated with the teacher trajectory. Consistency distillation, CM, and ShortCut ask how 50 small denoising steps become one or two stable jumps.

**Video-time consistency** concerns identity, motion, causality, and response to prompt changes over successive frames. Exposure bias, long-context supervision, and memory ask why repeated use of generated history drifts.

The axes are coupled: few-step error enters the next frame's history, and temporal drift makes subsequent denoising harder.

## 27. Four few-step consistency failures

1. **Wrong target:** a bidirectional teacher uses inaccessible future frames. Obtain an AR teacher or use causal consistency distillation to align the conditional map first: Causal Forcing and Causal Forcing++.
2. **Scaling cost:** full ODE trajectories require many stored teacher steps and recomputation when settings change. Local adjacent-time supervision avoids an offline trajectory library: Causal Forcing++.
3. **One-step geometry:** strong high-noise trajectory curvature makes straight jumps lose structure/motion. Keep a two-step intermediate anchor, or match output distributions with DMD plus GAN: One-Forcing.
4. **Objective bias:** CM offers stable coverage but averages; DMD sharpens but may seek modes and depend on initialization. Combine forward coverage and on-policy refinement: TF-CM to SF-DMD in Causal-rCM, or ShortCut plus DMD in Mutual Forcing.

## 28. Long-video consistency needs reliable history

- **Clean training history:** align training and test history through real student rollouts, as in Self Forcing, Mutual Forcing's few-step history, and LongLive tuning.
- **Short teacher horizon:** use local corrections from long rollouts (Self-Forcing++) or a long-context teacher (Context Forcing).
- **Stable but freezing anchors:** update EMA sinks, separate Sink/Tail/Dynamic roles, or use Deep Sink and history compression. Stability and motion must be optimized together.
- **Irreversible sliding-window errors:** use retrievable, selective, forgettable memory: Echo scene recall, LongLive-RAG latent retrieval, and Pyramid's head-specific history.

Open problems remain event-level memory, identity recovery after occlusion, 3D world state, and metrics that distinguish stability from inactivity.
