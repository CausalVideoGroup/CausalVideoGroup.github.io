# From Video Scores to World Consistency

## 1. From video scores to world consistency

Yichang Jian · August 10, 2026 · A data audit of 66 papers.

Why do autoregressive and long-video evaluations keep adding specialized metrics? For video world models, what can already be measured, and where are effective protocols still missing?

Presentation note: short-video evaluation asks about perceptual quality; world-model evaluation also asks whether the same world persists. The report draws on the presenter's internal data audit.

## 2. The evaluation target has changed

- **Short video:** image quality, motion, text alignment, and continuity between visible frames. How good does this clip look?
- **Long rollout:** accumulated error, identity drift, repetition, collapse, and deterioration of history. Can generation continue reliably?
- **Persistent world:** geometry, memory, and hidden state must remain coherent after changes in camera position and actions. Is this still the same world?

Presentation note: local quality, accumulated failure, and state consistency after interventions are progressively different evaluation targets.

## 3. Evidence boundaries and audit definitions

The audit covers **66 papers**, **137 evaluation runs**, **780 metric-use records**, and **31 human-evaluation protocols**: 35 video/long-video papers, 25 world-model papers, and 6 narrative/other papers.

An evaluation run is one reproducible experimental configuration. A metric-use record is a paper × run × metric combination, including measurement and aggregation. Human protocols record design, workload, and tie handling separately. Metric lineage and prompt lineage are also tracked separately.

Source sheets: 00_README, 01_Paper_Index, 03_Eval_Runs.

## 4. Three evaluator families form an evidence chain

- **Deterministic or specialist metrics:** DINO, CLIP, pixel differences, optical flow, depth, pose, and reconstruction errors. Cheap and stable, but restricted to predefined signals.
- **VLM judges:** character attributes, narrative relationships, physical anomalies, interaction outcomes, and complex rubrics. Broad coverage, but prompts, sampling, and model versions are part of the metric.
- **Human evaluation:** preference, ranking, absolute scores, real/generated discrimination, and explanations of difficult disagreements. Closest to the target, but expensive; protocols cannot be pooled casually.

These families complement one another. Traditional metrics measure specific visual signals, VLMs address complex semantics, and humans calibrate the target and resolve hard disagreements. Sources: 04_Metric_Uses, 06_Human_Eval.

## 5. Prompt selection determines comparability

**17/35** papers use MovieGen prompts, commonly a pool of 1,003 human-written prompts. This pool has no canonical metric. **30/35** use VBench metrics, the main metric lineage in forcing/long-video papers, often without official VBench prompts.

Examples: CausVid uses the first 128 prompts; Rolling Forcing randomly selects 200; Self Forcing's human evaluation uses all 1,003.

MovieGenBench is a prompt pool; VBench is a metric suite. Subsetting, rewriting, duration, and recombining the two change comparability. Source: 05_Prompt_Protocols.

## 6. What VBench consistency metrics actually measure

- **Subject consistency / DINO:** cosine similarity of visual features between adjacent frames and the first frame; an appearance/structure proxy.
- **Background consistency / CLIP:** similarity of image features across frames; a semantic-appearance proxy for background stability.
- **Temporal flickering / pixel differences:** adjacent-pixel differences on low-motion frames, converted to a non-flickering score; local brightness variation.
- **Motion smoothness / AMT:** interpolation-based reconstruction of intermediate frames, aggregated as interpolation consistency; local motion interpolability.

These are useful, auditable proxies. They do not directly measure world state. Source: 04_Metric_Uses.

## 7. The static-video loophole

Local consistency metrics can mistake inactivity for stability:

- Real stability preserves identity while state continues to evolve.
- Freezing gives high similarity but little dynamics.
- Repetition can be locally smooth while the world makes no progress.
- Slow drift is small at each step but large cumulatively.

Long-video evaluation should examine consistency, dynamics, repetition, and degradation together. Source: 09_Alerts; VBench on long videos.

## 8. Specialized long-video metrics keep expanding

- **2025, Rolling:** imaging-quality difference between the first and last five seconds.
- **2025, Self-Forcing++:** Gemini judges sampled frames for drift/collapse.
- **2026, LoL:** normalized L2 collapse toward sink/initial frames.
- **2026, Context:** DINO identity and CLIP-F context.
- **2026, Relax / Ms.:** drift–repetition balance and segment-level image-quality fluctuations.
- **2026, TinyHistory:** attribute-level VLM gates plus FaceID.

The timeline selects custom metrics that can alter evaluation conclusions. Failure definitions are becoming more specific, but they are not standardized. Source: 04_Metric_Uses.

## 9. VLM judges shift uncertainty into protocol design

Does the same character retain their face, clothes, and body structure after a minute? Such attribute-level questions are closer to human descriptions than CLIP similarity, but depend more on the judge's visual and language abilities.

Specify which frames are sampled; whether questions use absolute scores, binary answers, attribute gates, or pairwise comparison; which model version is fixed; and whether calibration targets human rankings or only average correlation. Rules for missing objects also change the statistic.

**Evidence boundary:** Self-Forcing++ validates its judge using two paper authors and 20 prompts. This supports ranking on that sample, not universal validity. Sources: Self-Forcing++, TinyHistory, 06_Human_Eval.

## 10. Human evaluation is not one common number

- **2AFC:** forced binary choice; estimates win rate, not absolute quality.
- **Ranking:** orders several models; candidate sets and cognitive load matter.
- **Likert:** absolute ratings; rater scales need calibration.
- **Elo / Bradley–Terry:** relative strength fitted from pairwise results; depends on the comparison graph and update rules.
- **GSB:** Good/Same/Bad; tie encoding changes the estimate.
- **Real versus generated:** measures distinguishability, not necessarily text alignment or world consistency.

Human-preference percentages require the design, tie treatment, and workload to be interpreted or compared. Sources: 31 protocols, 06_Human_Eval, 09_Alerts.

## 11. Later work limits extrapolation of human alignment

Human alignment means agreement between metric and human preferences/rankings for the **same question, sample distribution, and aggregation level**.

- **VBench:** dimension-specific prompts, metrics, and human preferences support a local claim within the original 16 dimensions.
- **VBench-2.0:** high visible-quality scores can coexist with failures of physics, commonsense, and human fidelity; superficial quality does not establish intrinsic faithfulness.
- **SGC:** when humans judge static-background geometry, VBench background consistency aligns less well: Spearman correlation is .400 for VBench-BC versus .945 for SGC.
- **MBench:** the same epipolar metric has correlations .16 and .94 in text and action settings.
- **STEVO-Bench:** verifier–human agreement must also be compared with human–human agreement.

Report the rubric, distribution, human-agreement ceiling, and disagreements on difficult cases; avoid an unqualified claim of high human alignment.

## 12. World models turn captions into interventions

Open-loop video describes characters, scenes, actions, style, and camera language, then tests whether the sample matches the text: for example, a red car turning left in rain.

Interactive-world conditions specify camera paths, action sequences, revisit trajectories, occlusion, lights-off periods, or event triggers. The conditions themselves define causal tests: look away for four seconds while an object evolves, or return to pose p0 and inspect its state.

Prompt design consequently becomes a scientific question. Examples: MIND, STEVO-Bench.

## 13. Benchmark objectives extend toward functional utility

- **2023, VBench:** visible quality, motion, semantic conditions, and dimension-specific human alignment.
- **2025, VBench-2.0:** intrinsic faithfulness, including physics, commonsense, and human fidelity.
- **2025, WorldScore:** camera trajectories define next-scene generation across world-generation settings.
- **2026, WorldArena:** connects perceptual quality to data engines, policy evaluation, and planning.
- **2026, WorldExam:** extends visual/control assessment to spatial consistency and world reactivity.

The organizing principle is the change in benchmark objectives.

## 14. Three different consistency questions

- **3D consistency:** can different views be explained by one geometry? Evidence includes correspondences, depth/point clouds, and 3D Gaussian reconstruction. Representative anchor: WorldScore.
- **Revisit consistency:** after leaving and returning, are the old place and state recovered? Evidence includes loop closure, pose-matched pairs, and return-view fidelity. Anchor: MIND.
- **Dynamic out-of-sight consistency:** does hidden state continue evolving correctly while an object is invisible? Interventions include occlusion, lights off, looking away, and checking reappearance state. Anchor: STEVO-Bench.

These terms are not interchangeable.

## 15. Three families of 3D-consistency evaluation

- **Image-correspondence constraints:** establish pixel/feature matches across frames and test common camera geometry using epipolar constraints, Sampson error, or reprojection error. Example: WorldScore.
- **Depth/point-cloud geometry:** estimate depth, point maps, and cameras, project views into common 3D coordinates, and compare alignment or cross-view warping. Example: MEt3R.
- **Per-video 3D Gaussian reconstruction:** fit 3DGS to a generated video, then test held-out views using PSNR, SSIM, or LPIPS. Example: Cosmos-Predict1, using Nerfstudio to fit 3DGS, rather than a NeRF evaluator.

DINO/CLIP similarity and VLM judgments provide supplementary evidence, not a 3D measurement.

## 16. Revisit requires an actual return

Define the revisit through a cycle, an out-and-back trajectory, or pose proximity plus temporal separation. Returned views can support PSNR/SSIM/LPIPS, DINO/VPR, SuperPoint, or MEt3R evidence.

Keep automatic quantitative evaluation, human memory scores, and qualitative return demonstrations separate. First-to-last CLIP drift only measures how much the image changed; it cannot establish that the camera returned to the same location.

Examples: MIND, WorldPlay, DreamX-World.

## 17. Dynamic state while out of sight

An ice cube starts melting, with observable shape and water level. Visibility is then interrupted by occlusion, darkness, or a camera turn. Physical evolution should continue while hidden. On reappearance, state should match elapsed time and the process.

Common failures are **freeze, reset, skipped progress, and plausible-looking but incorrect state**. STEVO-Bench and MemoBench use control of observation to examine this distinction.

## 18. The audited algorithm papers do not test hidden dynamics

Among **25 world-model/prediction papers**, counting only protocols the papers actually ran:

- Strict quantitative 3D: **5/25**.
- Automatic revisit: **6/25**.
- Human/qualitative revisit: **1 + 2**.
- Dynamic out-of-sight: **0/25**.

Leaderboard scores are not evidence that an algorithm paper ran a protocol itself. The zero excludes benchmark papers. Source: 11_WM_Consistency_Audit.

## 19. Recommended focus: dynamic entity-level out-of-sight tests

The report proposes a focused diagnostic benchmark rather than a comprehensive benchmark.

The core track would use controllable world models with explicit camera/actions, reproducible occlusion and revisit, and valid interventions. A separate T2V/I2V stress track could use structured visibility scripts, without mixing its ranking with interactive models.

Report a failure vector for state, identity, geometry, and progress before aggregating everything into a total score. Keeping tracks separate avoids confusing control failure with memory failure. Sources: 11_WM_Consistency_Audit, STEVO-Bench, MemoBench.

## 20. A focused, auditable protocol

1. **Intervention:** match visible and hidden trajectories, changing only occlusion, lighting, or camera orientation for the same process.
2. **State:** label entity identity, progress stage, position, shape, and geometry.
3. **Specialist evidence:** use auditable segmentation, tracking, pose, reconstruction, and process-specific measurements.
4. **Semantics:** use a VLM for remaining questions with fixed sampling, rubric, version, and missing-object rules.
5. **Calibration:** ask humans to examine disagreement cases and report human–metric disagreement by failure type.

Suggested outputs: state accuracy, memory, geometry, artifacts, and disagreement. Value comes from matched interventions and auditable evidence, not the number of metrics.

## 21. Evaluate world state after observation is interrupted

Separate metric lineage from prompt lineage. Recognize that DINO, CLIP, and VLM judgments are evidence rather than the world itself. Test whether the world remembers its state and keeps evolving after the camera turns away.

Discussion question: should dynamic out-of-sight consistency proceed to problem definition and a small data pilot? This is the presentation's proposed discussion, not a recorded meeting decision.
