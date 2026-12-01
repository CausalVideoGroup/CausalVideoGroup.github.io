# Key References

Selected from Jinyuan Hu's 2026-11-30 [presentation](presentation.html). Method descriptions and evidence boundaries below follow the supplied report; the full deck contains the broader bibliography.

## 1. InstructVideo: Instructing Video Diffusion Models with Human Feedback

- Link: https://arxiv.org/abs/2312.12490
- Type: method
- Why important: Establishes an early route for adapting image-derived rewards to video generation.
- Role in this topic: Adds noise to real videos and uses truncated reward backpropagation during denoising.
- Main limitation: Frame-level image rewards provide limited evidence about temporal behavior.
- Discussion question: Which improvements survive evaluation by a motion-sensitive video critic?

## 2. VADER: Video Diffusion Alignment via Reward Gradients

- Link: https://arxiv.org/abs/2407.08737
- Type: method
- Why important: Demonstrates how differentiable reward information can reduce the sample cost of video alignment.
- Role in this topic: Represents direct reward-gradient optimization with truncated backpropagation and memory-saving choices.
- Main limitation: Requires useful differentiable rewards and can exploit their weaknesses.
- Discussion question: How much temporal information is lost when only a few frames or steps contribute gradients?

## 3. VideoDPO: Omni-Preference Alignment for Video Diffusion Generation

- Link: https://arxiv.org/abs/2412.14167
- Type: method
- Why important: Provides an offline video-preference alignment route without manual pair annotation.
- Role in this topic: Automatically constructs preferred/rejected video pairs and weights a diffusion preference objective.
- Main limitation: Automatic rankings inherit evaluator bias, and pairs reflect an older model distribution.
- Discussion question: Can higher preference scores coexist with less motion or reduced diversity?

## 4. Improving Video Generation with Human Feedback — VideoAlign / VideoReward

- Link: https://arxiv.org/abs/2501.13918
- Type: method / benchmark
- Why important: Supplies video-specific preference data and separate visual-quality, motion-quality, and text-alignment reward signals.
- Role in this topic: Connects reward modeling with Flow-DPO, Flow-RWR, and reward-guided inference.
- Main limitation: Evaluation by the same reward model used for optimization is not independent human validation.
- Discussion question: Do gains transfer to unseen generators and independent temporal evaluations?

## 5. Flow-GRPO: Training Flow Matching Models via Online RL

- Link: https://arxiv.org/abs/2505.05470
- Type: method
- Why important: Makes flow-model sampling compatible with online policy-gradient updates through an ODE-to-SDE construction.
- Role in this topic: Provides the Gaussian transition probabilities and group-relative optimization foundation.
- Main limitation: The original experiments described in the report are on images; rollout cost and terminal-reward credit remain issues for video.
- Discussion question: Which design choices transfer from image generation to long video trajectories?

## 6. DanceGRPO: Unleashing GRPO on Visual Generation

- Link: https://arxiv.org/abs/2505.07818
- Type: method
- Why important: Demonstrates GRPO across diffusion and flow models, including large video generators.
- Role in this topic: Provides video evidence for online group-relative optimization and practical sampling choices.
- Main limitation: Video rollout remains expensive, and a shared video-level advantage gives coarse attribution.
- Discussion question: Do independent evaluators confirm improvements in motion and prompt adherence?

## 7. DenseDPO

- Link: https://arxiv.org/abs/2506.03517
- Type: method
- Why important: Identifies a preference-learning bias toward videos that move less and therefore exhibit fewer artifacts.
- Role in this topic: Constructs related candidates from one source video and applies preferences to short temporal segments.
- Main limitation: Local preferences depend on pair construction and do not directly establish long-horizon consistency.
- Discussion question: How can preference data distinguish motion errors from a legitimate preference for stronger motion?

## 8. DiffusionNFT

- Link: https://arxiv.org/abs/2509.16117
- Type: method
- Why important: Offers a forward-process regression alternative to stochastic-trajectory policy optimization.
- Role in this topic: Uses implicit positive and negative policies to attract high-reward samples and repel low-reward samples.
- Main limitation: The original experiments described in the report are on images; guidance compatibility and stability require attention in video adaptations.
- Discussion question: Does the efficiency advantage hold when sampling and critic costs are included?

## 9. PRFL

- Link: https://arxiv.org/abs/2511.21541
- Type: method
- Why important: Moves reward computation into the noisy video latent space to avoid pixel decoding.
- Role in this topic: Reuses generator features for a reward head and applies truncated reward-gradient updates.
- Main limitation: A latent critic must remain meaningful across noise levels and changing generator distributions.
- Discussion question: Which motion and physical errors remain detectable without decoded video?

## 10. Reward Forcing

- Link: https://arxiv.org/abs/2512.04678
- Type: method
- Why important: Connects reward feedback with distillation of streaming video generators.
- Role in this topic: Weights distillation gradients by reward and adds a compressed history mechanism.
- Main limitation: Reward-weighted distillation differs from explicit policy-gradient RL; long-horizon repetition and drift remain relevant tests.
- Discussion question: How much improvement comes from reward weighting versus the history mechanism?

## 11. AR-CoPO

- Link: https://arxiv.org/abs/2603.17461
- Type: method
- Why important: Studies block-level credit assignment in few-step autoregressive video generation.
- Role in this topic: Branches candidates at a selected video block and uses their relative outcomes to update that block.
- Main limitation: The report describes a surrogate for policy probability and notes that reward gains need not translate into broad benchmark gains.
- Discussion question: Can block-local updates improve later consistency without suppressing diversity?

## 12. IsoVRBench

- Link: https://arxiv.org/abs/2610.17234
- Type: benchmark
- Why important: Tests whether reward models respond to individual video properties through controlled corruptions.
- Role in this topic: Probes temporal-order sensitivity by shuffling or repeating frames while retaining much of their appearance.
- Main limitation: Sensitivity to synthetic corruptions is one evaluator property and does not establish reliability on all natural generation errors.
- Discussion question: Should a critic pass temporal-corruption tests before serving as an RL reward?

## 13. WorldCycle

- Link: https://arxiv.org/abs/2608.04964
- Type: method
- Why important: Uses action-cycle consistency to obtain reward without a unique ground-truth future.
- Role in this topic: Extends generator alignment to interactive world models through reversible actions and repeated cycles.
- Main limitation: Cycle consistency alone does not establish general dynamics correctness for irreversible or ambiguous events.
- Discussion question: Which consistency rewards remain meaningful when the underlying action is not reversible?
