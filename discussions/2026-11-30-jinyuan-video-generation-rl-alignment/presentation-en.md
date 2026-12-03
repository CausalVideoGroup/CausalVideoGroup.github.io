# Reinforcement Learning Alignment for Video Generation

## 1. Reinforcement learning alignment for video generation

Jinyuan Hu · November 30, 2026. Survey of main methods, early development, research problems, and frontier topics, covering **December 2023–November 2026**. Paper months follow first arXiv versions in the supplied presentation.

The original deck supports arrow/space navigation, G for contents, F for fullscreen, and underlined glossary terms. This reading edition follows all 46 slides; original equations and source links accompany the relevant sections.

## 2. What “Video RL” means here

The main object is a **video generator**: diffusion/flow policies output videos and are post-trained with learned rewards, preferences, or rules. Examples include VideoAlign, DanceGRPO, and video successors to Flow-GRPO.

Separate this from video-understanding RL, where a multimodal model outputs text and rewards answer correctness/localization, and from agent RL inside a video world model, where the generator serves as an environment. Boundary cases include training video judges such as VideoScore2 or tool-using agents such as VideoGen-Agent while keeping the generator frozen.

## 3. Why align video generation with RL?

Pretraining fits a mixed-quality distribution without directly optimizing human priorities: anatomy, natural motion, physical persistence/gravity, prompt completion, and long-horizon stability.

SFT requires good target demonstrations. Rewards/preferences can be easier to obtain, support nondifferentiable whole-video goals, and target errors in the model's own outputs.

The report cites Step-Video-T2V, Seaweed-7B, Seedance 1.0, HunyuanVideo 1.5, and Kling-Omni as industrial post-training examples. It relates preference alignment to a shift toward verifiable physical/geometric goals.

## 4. Outline

Part 1 formalizes flow matching as an RL problem and compares reward gradients, DPO, online policy gradients, and reward-weighted regression.

Part 2 covers December 2023–June 2025: scarce video rewards/expensive sampling, then video-specific critics and online flow-model RL. Part 3 covers July 2025–June 2026: efficiency/stability, credit assignment, trustworthy rewards, specialized reward sources, and streaming. Part 4 covers July–November 2026: algorithm refinement, few-step alignment, adapting/testing rewards, spatial credit, test-time methods, world models, audio-video, and agents.

## 5. Part 1: main methods

The section proceeds through conditional video-generation goals, flow matching and denoising-MDP formalization, four uses of reward, and a comparison of their assumptions/costs.

## 6. Generators and alignment objectives

Diffusion examples include ModelScopeT2V, VideoCrafter2, and CogVideoX. Flow/rectified-flow examples include Wan2.1/2.2, HunyuanVideo, LTX-Video, and Open-Sora. Derived settings include few-step T2V-Turbo and Self-Forcing-style streaming models. Text, first images, videos, and camera trajectories condition a typically DiT-based generator in VAE latent space.

Rewards target appearance/aesthetics (framewise HPS/PickScore/LAION), motion (VideoAlign MQ; VBench dynamics for evaluation), text alignment (TA/VLM checks), physics (flow/acceleration/V-JEPA/VLMs), geometry (3D reconstruction/reprojection/camera smoothness), and identity (face/subject critics).

## 7. Flow matching: noise, ODE, and training

Time t ranges from zero for clean data to one for Gaussian noise. Interpolation is x_t=(1−t)x_0+t*epsilon, with velocity target epsilon−x_0. Integrating the learned field gives a trajectory; generation runs from one to zero.

Euler discretization assumes locally constant velocity over a small interval. Training samples time/noise, constructs the noisy latent, regresses velocity with squared error, and sometimes replaces the text condition with an empty condition to support classifier-free guidance (CFG). The original mathematical expressions are retained below.

## 8. Flow matching: inference

Sample an initial Gaussian latent and a decreasing time schedule, for example **50 steps**. At each step combine conditional and unconditional velocities with CFG, then take an Euler update.

Predicted clean data and predicted next latent are equivalent parameterizations: estimate the clean sample and noise from the current latent/velocity, interpolate them at the next noise level, and recover the same Euler update after substitution. Original equations follow.

## 9. Denoising as an MDP

State is the condition, noise time, and current latent; action is the next latent; policy is its conditional distribution. Prompts and initial Gaussian noise define starting states. Decode the final clean latent and score it; intermediate rewards are usually zero. The goal is expected terminal reward.

An ODE action is deterministic conditional on state, with randomness only in initial noise, so it lacks the ordinary stochastic per-step density used in policy-gradient updates. Replace ODE sampling with an SDE to obtain Gaussian transitions with closed-form log probabilities.

## 10. ODE to SDE: Gaussian actions

Add fresh Gaussian noise while correcting velocity to remove an appropriate amount of model-estimated old noise. The estimated initial noise at the current point follows the average velocity and need not equal the actual originally sampled noise.

The correction preserves the local noise variance to first order and matches ODE marginal distributions in continuous time. Each transition is Gaussian with mean equal to the corrected Euler drift and covariance proportional to noise variance times step length. This gives computable action probabilities. The supplied derivation/formulas are reproduced below.

## 11. Reward-gradient optimization

Generate, evaluate a differentiable reward, minimize negative reward, and backpropagate through the reward, VAE, and sampling chain into the generator.

Truncated backpropagation, checkpointing, and partial-frame decoding save memory; PRFL instead scores noisy latents without pixel decoding. Gradients can be informative and sample-efficient, but require differentiability, considerable memory, and resistance to reward exploitation.

Image antecedents are ReFL, DRaFT, and AlignProp; video examples are InstructVideo, VADER, T2V-Turbo, PRFL, and NewtonRewards.

## 12. DPO: error differences instead of likelihood ratios

Use a reference generator to produce/rank candidates per prompt, save preferred/rejected clean latents, and discard denoising trajectories. Sample a shared time/noise, corrupt both latents, and evaluate policy/reference velocity errors against the flow targets.

A Bradley–Terry-style preference loss uses differences between policy and reference errors for the preferred and rejected clips. This substitutes a tractable denoising/flow objective for the original likelihood-ratio form.

Offline training avoids online rollouts and differentiable rewards, but stale preference distributions and static-video bias remain. Examples: Diffusion-DPO, VideoDPO, VisionReward MPO, Flow-DPO, DenseDPO. Original loss/gradient expressions follow.

## 13. DDPO and online group-relative gradients

DDPO treats DDPM denoising as a multistep MDP with already-Gaussian transitions. Prompt-level reward statistics define advantages; REINFORCE or importance-sampled/clipped estimators update without a value network.

Flow-GRPO/DanceGRPO first construct SDE transitions, sample a group per prompt, normalize rewards within the group, and use clipped probability ratios. KL can constrain deviation from a reference.

The report emphasizes that removing a critic is not Flow-GRPO's new contribution: DDPO already lacked a value network. The key flow-model construction is ODE to SDE.

## 14. A complete flow-GRPO iteration

Synchronize a rollout-policy copy and keep the reference frozen. Sample a group of Gaussian initial latents, run SDE trajectories, save states/actions/old log probabilities, decode final videos, and compute group-normalized advantages.

For training, recompute probabilities of the same saved actions, form importance ratios, compute equal-covariance Gaussian KL to the reference, and optimize a clipped advantage objective with regularization. Minibatches can reuse the trajectory batch before new rollouts.

Inference returns to ODE sampling: Flow-GRPO uses **10 training sampling steps and 40 inference steps**. Black-box rewards are allowed, but rollouts are costly and shared trajectory advantages give coarse denoising-step attribution.

## 15. Reward-weighted regression

Generate videos, score clean latents with any black-box reward, map scores to positive weights such as exponentiated scaled reward, add forward-process noise, and fit weighted flow-matching regression. Data may be fixed offline or regenerated online.

This resembles SFT on one's own samples: learn more from good samples and less from bad ones, without differentiating reward or computing stepwise probabilities. RWR dates to Peters/Schaal (2007); AWR replaces reward weights with advantages.

Examples: LiFT weights good/medium/bad as **.9/.2/.05**, VideoAlign Flow-RWR, and Reward Forcing Re-DMD. Positive weights only reduce learning from poor samples; they do not repel them.

## 16. DiffusionNFT's implicit positive and negative policies

DiffusionNFT adds repulsion from low-reward samples and extrapolation relative to an old model. Normalize reward to [0,1], predict old/current velocities on the same noisy latent, and mix them into implicit positive/negative policies. A reward-weighted regression objective moves toward good samples and away from bad ones.

For an individual sample, reward **1** extrapolates toward the regression target, **.5** leaves the old prediction unchanged, and **0** moves oppositely. The report discusses beta **1 for stability** or **.1 for faster reward growth** and relates extrapolation strength to guidance.

Arbitrary ODE solvers and no stored trajectory are benefits. CFG compatibility and weight/EMA sensitivity motivate later VideoAWR/DiffusionART work. Original equations follow.

## 17. Comparing four uses of reward

- **Reward gradients:** online, differentiable rewards, no per-step likelihood; strong directional signal but high memory and exploitability.
- **DPO:** offline/multiround preference pairs, no differentiable reward or stochastic trajectory; stable/simple but distribution-shifted data.
- **Online policy gradients:** on-policy, arbitrary black-box rewards, SDE likelihoods and clipping; exploration with expensive rollouts/coarse credit.
- **Reward-weighted regression:** online/offline, black-box rewards, no SDE likelihood; flexible samplers and efficient training, with guidance/stability issues in the described variants.

The difference is how reward enters gradients, pairwise preference classification, log-policy advantages, or forward-process regression weights.

## 18. Part 2: early development

December 2023–June 2025 moves from borrowed image rewards to video-specific rewards and online GRPO. The report separates the first stage, December 2023–December 2024, from the enabling reward/algorithm developments of January–June 2025.

## 19. Early constraints: no video critic and expensive sampling

Framewise HPSv2/PickScore cannot judge full motion; DDPO-style video rollouts are expensive. Early economical routes were reward gradients (InstructVideo, December 2023; VADER, July 2024), reward-aware distillation (T2V-Turbo, May 2024), and offline preferences (VideoDPO, December 2024).

VideoScore appeared in June 2024; LiFT and VisionReward in December 2024 added rationale-based and multidimensional evaluation.

## 20. InstructVideo

Rather than starting from pure noise, select real WebVid10M clips, corrupt to **tau=.6**, and run about **12 DDIM steps**, backpropagating only the last step through LoRA on ModelScopeT2V. SegVR randomly samples a frame per segment; TAR emphasizes central frames for HPSv2 feedback.

Reported in-distribution HPSv2 is **.2506 to .2717** (DRaFT **.2584**); **75.5%** of users prefer visual quality over the base. The report identifies it as an early image-reward/truncated-gradient video-alignment route and stresses that starting samples are real data, not model rollouts.

## 21. VADER

Differentiate aesthetic/HPSv2/PickScore/detection/action/V-JEPA rewards through generated videos into LoRA. Keep only the last K steps, often one, with mixed precision, checkpointing, and sampled decoded frames.

Backbones include VideoCrafter, Open-Sora1.2, ModelScope, and Stable Video Diffusion. Reported test HPS is **base .24, DDPO .23, DPO .24, VADER .32**; DDPO aesthetics change only **4.49 to 4.52**. Human visual-fidelity preference over ModelScope is **79%**. The report gives training on a single **16GB GPU** and emphasizes sample efficiency.

## 22. T2V-Turbo and VideoScore

**T2V-Turbo:** add image-text/video-text reward gradients to one-step clean predictions already available during consistency distillation of VideoCrafter2/ModelScope. Four-step generation leads the reported VBench comparison and is preferred to 50-step teachers in human evaluation.

**VideoScore:** VideoFeedback has **37,600 clips from 11 generators**, rated by **20 annotators** on **five 1–4 dimensions**. Mantis-Idefics2-8B predicts scores. Reported human Spearman correlation is **77.1 versus GPT-4o 23.0**, and GenAI-Bench preference accuracy **78.5**; Best-of-5 is useful.

The report frames these as early reward-plus-distillation and reusable open-video-critic milestones.

## 23. VideoDPO

OmniScore combines quality/semantic alignment to automatically form preferences from **10,000 prompts × four videos**. Select highest/lowest scoring candidates and weight pairs by score-distribution rarity in a Diffusion-DPO objective.

Tested backbones include VideoCrafter2, T2V-Turbo, and CogVideo. VideoCrafter2 VBench rises **80.44 to 81.93**, semantic score **73.42 to 77.38**. This is the report's early systematic offline video-DPO example without manual preference annotation.

## 24. Critics that explain and separate dimensions

**LiFT:** about **10,000 human rationales** train VILA-1.5 critics (13B/40B) to explain then label good/medium/bad. Weights **.9/.2/.05** drive RWR on CogVideoX-2B with real-video mixing. Critic-40B accuracy is **93.55% versus GPT-4o 69.96%**; the aligned 2B model exceeds the 5B comparison on 16 VBench metrics.

**VisionReward:** CogVLM2-Video answers **64 yes/no questions**, weighted to human preference. MPO forms pairs only when no dimension is worse. Data includes **81,000 samples/five million answers**. Reported preference prediction improves **17.2%**, generation pairwise wins **31.6%**, and multi-object score **68.43 to 71.54** relative to stated baselines.

## 25. Two enabling pieces in early 2025

**VideoAlign, January:** **182,000 human preferences** train VideoReward's separate VQ/MQ/TA scores.

**Flow-GRPO/DanceGRPO, May:** ODE-to-SDE construction gives computable transition probabilities for online group-relative updates. Flow-GRPO's own experiments are on images; DanceGRPO validates video with HunyuanVideo.

Background: GRPO originates in DeepSeekMath (February 2024) and is popularized by DeepSeek-R1 (January 2025).

## 26. VideoAlign and VideoReward

**16,000 prompts**, **12 generators**, and **182,000 comparisons** cover visual quality, motion, and text alignment. Qwen2-VL-2B uses a tie-aware Bradley–Terry loss and separate scores. LoRA experiments implement Flow-DPO, Flow-RWR, and inference-time Flow-NRG.

On tie-excluded VideoGen-RewardBench, accuracies are **VideoReward 73.59%, VisionReward 67.59%, VideoScore 50.22%, random 50.30%**. Constant-beta Flow-DPO gives VBench **83.41**, versus time-varying **80.90** and base **83.19**.

The open **26,500-pair** benchmark and small multidimensional critic facilitate reuse. Reported generated-video win rates use VideoReward itself, not independent human evaluation.

## 27. Flow-GRPO: image-only foundation

Use Gaussian SDE transitions, group-normalized advantages, clipped updates, and reference KL. Train sampling with **10 steps**, infer with **40**. On SD3.5-Medium, GenEval improves **.63 to .95**, text-rendering accuracy **59% to 92%** using rule/OCR/PickScore rewards.

This is an algorithmic basis for later video RL; the original paper's evidence is image-only. The important innovation is stochastic flow sampling, not removing a value network already absent in DDPO.

## 28. DanceGRPO: video evidence

Represent diffusion and rectified-flow sampling as SDE MDPs. Samples in a prompt group share initial noise; each reward is normalized within the group before summing. The described setup omits KL and samples about **60%** of trajectory steps for training; the first roughly **30%** are observed to matter most.

Backbones include HunyuanVideo, SkyReels-I2V, FLUX, and SD1.4. On HunyuanVideo, VideoAlign VQ rises **4.51 to 7.03 (+56%)**, MQ **1.37 to 3.85 (+181%)**. This provides a unified image/video GRPO demonstration.

## 29. DenseDPO and industrial practice

DenseDPO constructs two reconstructions of one corrupted real video so motion is shared, then scores **one-second segments**, ignoring ties. It addresses preference for low-artifact, low-motion samples. Dynamics rises **80.25 to 85.38** with **10,000 rather than 30,000 annotations**.

Step-Video-T2V uses final-stage DPO and periodically updated rewards; Seaweed-7B adds positive-sample SFT and separates T2V/I2V; Seedance1.0 alternates specialized general/motion/aesthetic critics with reward-gradient generation training, reporting stronger results than DPO/PPO/GRPO in its setting. The report places industrial online-GRPO adoption later in 2025.

## 30. Part 3: five research problems

July 2025–June 2026 work addresses expensive/unstable training, credit assignment, evaluator exploitation, reward sources beyond generic critics, and alignment of streaming generators.

## 31. Efficiency and stability

**MixGRPO (image-only):** stochastic training in a sliding denoising window, with ODE elsewhere; FLUX iteration time **291 to 149 seconds**, accelerated **83**.

**DiffusionNFT (image-only):** forward regression without trajectory likelihood; SD3.5-M GenEval **.24 to .98 within 1,000 steps**, versus Flow-GRPO **.95 after over 5,000**.

**SAGE-GRPO:** integrated rather than first-order noise variance plus reference/update KL controls; HunyuanVideo1.5 VideoAlign **.81 versus .48** for the no-KL comparison.

**Flash-GRPO:** one shared training time per sample group and time-dependent gradient scaling; Wan2.1-1.3B HPSv3 **4.64 to 5.42** over naive one-step training.

## 32. Credit assignment

A terminal score does not identify which denoising step, temporal segment, or image region caused an error. DenseDPO localizes preferences to temporal segments.

**TempFlow-GRPO (image-only)** follows a deterministic path, branches with noise at one step, then completes deterministically; score differences are attributable to the branch point. Noise-dependent loss scaling is added. GenEval is **.97 versus Flow-GRPO .88 at 3,800 steps**.

Controlled differences can be confined to a segment, step, or block (AR-CoPO), while later TVRL/LoGo use VLM attribution and 3D reconstruction for spatial credit.

## 33. Reward reliability and exploitation

**RewardDance:** a generative judge compares output with a reference and uses yes probability. Scaling InternVL **1B to 26B** sustains reward variation longer; on Seedance1.0 ReFL, T2V GSB rises **+28% to +49%**, I2V **+29% to +47%**.

**TaRoS:** downweights saturated/non-discriminative reward components within groups; Wan2.1-14B VBench **81.46 to 82.09**.

**SoliReward:** cleaner pass/fail judgments create preference pairs, with ties for two acceptable clips. Physics/deformation accuracy is **78.5% versus VideoAlign 54.4%**, and Hunyuan human fidelity **.84 to .90**.

Generative judges, adaptive weights, and cleaner labels aim to reduce reward hacking.

## 34. Specialized, latent, and rule-based rewards

**Identity-GRPO:** about **15,000 pairs** train Qwen2.5-VL-3B; VACE identity improves **2.61 to 3.10 (+18.9%)**.

**PRFL:** the generator's first **eight layers** plus a score head learn from **23,500 good/bad videos** to score noisy latents; one final gradient-carrying step updates generation. Wan2.1-14B dynamics **25 to 81**, anatomy **68.9 to 90.4**, with **1.4×** per-step speedup over pixel rewards.

**NewtonRewards:** differentiable flow/acceleration and V-JEPA2 mass-like constraints reduce motion error **12.4%**.

**VGGRPO:** a 3D convolution connector maps VAE latents into Any4D geometry features for camera/reprojection rewards. Epipolar error **.142 to .093**; reward computation **41 versus 55 seconds**.

## 35. Streaming alignment

Few-step causal blocks have little stochasticity, complicating GRPO ratios, while whole-video rewards obscure block credit.

**Self Forcing** is distillation rather than RL: generated-history training addresses exposure bias; reported **17 FPS/H100**, VBench **84.31**.

**Reward Forcing** weights distillation gradients exponentially by reward and maintains an EMA history sink; **23.1 FPS/H100**, 60-second dynamics **67.0 versus LongLive35.5**. It is reward-weighted distillation, not conventional policy-gradient RL.

**AR-CoPO** branches by changing one block's noise, scores the full video, and updates that block using a distance-based probability surrogate. VideoAlign **7.76 to 8.22**, with little VBench change.

## 36. Part 4: frontier topics

July–November 2026 topics are algorithm refinement, few-step alignment, adapting rewards, validating critics, spatial/long-horizon credit, test-time alignment, interactive world models, and audiovisual/agent applications.

## 37. Common configurations and open questions

The report's snapshot uses Wan/Hunyuan flow DiTs, often 1.3B research models with 14B validation; Self Forcing for streaming; VideoAlign/HPSv3/VLM and physical/geometric rewards; partial/single-step GRPO or DiffusionNFT-style regression; mostly LoRA where specified.

Open issues include temporal blindness/reward hacking, motion/diversity collapse (DPP-GRPO/TaRoS), mostly five-second single-shot evidence, audiovisual verifiable rewards, evaluator versus online-teacher supervision (PhysOPSD), and low-compute training without likelihoods. Industrial pipelines combine DPO, online RL, and online distillation.

## 38. Refinements across all four algorithm families

**Gradients:** SURE predicts uncertainty and downweights unreliable latent-reward gradients; FewStepRL compares adaptations to few-step generators and favors reward gradients when rewards are differentiable.

**Preferences:** PSDPO weights physical/semantic agreement and curricula; cIPO pairs real video with degraded reconstruction; VARI groups paraphrases for contrastive DPO.

**Policy gradients:** single/few-step SDE GRPO appears in industrial recipes; TVRL reweights relevant tokens with VLM gradients; RA-GRPO uses reflective inversion at a random step.

**Regression:** MeanFlowNFT derives instantaneous from average velocity; VideoAWR retains CFG during sampling but trains toward CFG-free deployment; DiffusionART aggregates a common prompt-level improvement direction and substitutes trust-region constraints for task-sensitive EMA.

## 39. Aligning few-step generators

**Reward Lightning:** a latent reward model and Homologous Preference Distillation jointly optimize adversarial distillation/alignment for **one to four steps**. Preference accuracy gains over pixel/latent baselines are **11.0%/14.7%**, average VBench gain **2.1%**.

**DM-Align:** preference-guided DMD combines acceleration/alignment with pairwise or group losses, without multistep rewards or ODE-to-SDE conversion. Reported maximum VBench gain **6.55**, net human preference **+48%**.

**BlockAlign:** directly align the deployed student through segment-boundary states and average-velocity supervision, without retraining teachers/redistillation. Wins/losses versus unaligned are **54.0:33.3%**; up to **82.7%** wins over main-head-only supervision; online training **3× faster**.

## 40. Adapting rewards as the generator changes

**CoRe:** a fixed internal-feature reward head can be exploited outside its training distribution. Update the head **ten times per generator update** and add low-quality real negatives.

**GenRM-Flow:** the reduction in denoising error relative to a reference supplies an implicit reward, avoiding a separate reward network for DPO/RWR-like methods.

**GARM/TABO:** adapt critics to generated-video distributions and softly cap reward to prevent unlimited score inflation; compatible with VADER/GRPO.

The goal is to reduce distribution mismatch rather than assume a once-trained judge remains reliable.

## 41. Test and calibrate the critic

**FIRM-Video:** verify dimension-specific temporal checklists before scoring; Qwen3-VL-8B trained on about **88,000 examples**, with top reported Best-of-8 VBench totals across three generators.

**RewardVerse:** generate prompt-specific weighted rubrics, score by expected five-level rating, train judge/rubric with RGPO. Human PLCC **.554 versus VideoScore2 .433**; used for Wan2.2-A14B GRPO.

**IsoVRBench:** controlled frame shuffling/repetition/step reductions change one property without human labels. Best judge detects shuffled order only **60.8% versus humans100%**.

**EmoReward:** track each critic's reliability and adjust next-round weights without retraining critics. Validation must extend beyond aggregate human agreement.

## 42. Spatial and long-horizon credit

**TVRL:** a VLM answers prompt-specific yes/no questions; gradients identify contributing image regions and upweight their tokens inside GRPO. Reward remains a whole-video scalar, without training another reward model; tested on HunyuanVideo1.5.

**LoGo:** 3D reconstruction divides a revisited scene into voxels, using local reprojection error with global reward. The report describes tests on **three 14B world models and three post-training methods**, plus TrajectoryBench for long camera-controlled rollouts.

Credit assignment expands from time to space/3D and longer videos.

## 43. Test-time alignment without generator updates

**TANGO:** predict one step ahead and test whether estimated noise resembles isotropic Gaussian noise, then search around deviation. On 15-second clips, reported FVD improves **28.3%**, VBench **3.1 percentage points**.

**CachedSearch:** score cheap cache-accelerated candidates and fully regenerate only the winner. Ranking correlation **.905**; at **N=8**, retain **94.7%** of Best-of-N benefit for **63%** cost.

**AlignGraft:** apply the velocity difference of aligned/unaligned small models to a frozen larger backbone, without an inference reward model.

**PartiCam:** sequential Monte Carlo particles repeatedly resample by camera-trajectory reward with global/local refinement. These methods complement training-time RL.

## 44. Interactive world models

Here the action-conditioned video generator itself is trained, although a unique true future may not exist.

**WorldCycle:** reversible/repeated action cycles supply self-verifying consistency rewards for DiffusionNFT-style training of **8B WorldPlay**. Drift falls up to **44%**; composed-action accuracy **.136 to .553**.

**WorldReward:** compare chunks of **four actions** with structured visual evidence and aggregate votes for action/quality preference. Human agreement exceeds GPT-5.5 by **1.5–3.6 points**; supports HY-WorldPlay1.5 NFT training.

**PAVXploreRL:** V-JEPA2, robot-specific, and no-reference quality rewards support noisy out-of-distribution actions without paired futures; Wan2.2-TI2V-5B improves **5.6%** on average.

**PhyS:** SFT on **120,000 interactions**, distill **14B to1.3B**, then online relative-reward RL with temporal credit routing. PhysicsIQ improves **18.2% over teacher**, **23.7% over Self Forcing**. Three of these four use NFT-style methods.

## 45. Audio-video generation and agents

**AV-GRPO:** explore one modality while freezing the other and use modality-specific objectives; includes a five-dimensional audiovisual dataset.

**VideoGen-Agent:** GRPO trains an **8B Qwen3-VL director** to plan/call Seedance or Wan-VACE; generators stay frozen.

**Video-Coder:** train a Blender-coding agent, render coarse motion/layout sketches, and have a frozen generator refine them.

**HiPhy:** train a prompt-rewriting reasoning policy with per-process/per-stage plus global physical/semantic rewards; Wan2.1/Veo3 remain frozen. Reported maximum physical-common-sense gain **44%**, semantic-alignment gain **80%**.

Distinguish generator optimization from optimization of a strategy that uses it.

## 46. Takeaways

The unified view treats denoising as an MDP, with SDE transitions for ordinary likelihood-based policy gradients. Four families use reward through differentiation, preferences, online advantages, or regression weights.

The major research problems are efficiency/stability, attribution, reliable judges, specialized rewards, and streaming. Later work combines alignment/distillation, adapts and tests critics, localizes spatial/3D credit, searches at inference, and extends to interactive/audiovisual/agent settings.

The report's synthesis is that bottlenecks move among reward, optimizer, and credit assignment. In its late-2026 snapshot, GRPO is a common industrial recipe while research increasingly targets cheaper, more trustworthy rewards—including generator-internal signals—and deployment settings beyond conventional multistep clips.
