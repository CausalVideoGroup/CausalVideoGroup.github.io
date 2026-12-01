# Video Reasoning: 26 Papers in Chronological Order

## 1. Video reasoning

Yichang Jian · October 12, 2026. Give a video model an initial image and a text instruction, ask it to depict a solution process, and objectively check correctness.

This chronological review asks who does the reasoning, what counts as correct, where reasoning occurs, and whether it can be taught. The opening example is Veo 3 solving an irregular maze from only an initial frame and text. Suggested opening time: one minute.

## 2. Four recurring disputes

Does video reason itself, or does language do the work? Should evaluation inspect the final frame or the complete process? Does reasoning unfold through video frames or denoising steps? What improvements come from synthetic data, methods, and scale?

The sequence is September–November 2025 initial claims/qualification; December conflicting conclusions; February–April 2026 data/mechanism studies; May–July methods for improvement; and August–September recalibration. The concluding slide returns to the same four questions.

## 3. Paper 1: Veo3-ZS, September 2025

Without training, Veo 3 receives an initial frame and instruction and solves mazes, symmetry completion, and visual analogies. On 5×5 mazes, **pass@10 is 78% versus Veo 2's 14%**. The paper includes 62 qualitative tasks across perception, modeling, manipulation, and reasoning, proposing video models as general visual foundation models.

Important qualifications follow on the next slide: best-of-ten reporting, prompt sensitivity, and a possible API rewrite contribution. Original paper: arXiv 2509.20328.

## 4. Chain-of-Frames and its qualifications

The paper analogizes frame-by-frame solution development to language chains of thought: water fills branches in breadth-first order or a robot navigates around a wall. At this stage it is an analogy, without mechanism experiments.

Results use pass@10; changing symmetry prompts changes scores by **40–64 percentage points**; and the authors acknowledge that Sudoku solutions may come from Vertex's prompt rewriter. The paper also shows failures. Paper 14 later examines denoising steps as an alternative account. Suggested time for these two slides: 2.5 minutes.

## 5. Paper 2: VChain, October 2025

GPT-4o plans consequences, gpt-image-1 renders keyframes, and a per-prompt LoRA adapts Wan2.1-1.3B. Text plans alone fail to override the generator's physical prior: a rubber duck sinks, while keyframe conditioning makes it float and a stone sink. A floating steel ball illustrates a similar error.

The comparison separates correct language plans from successful visual execution. Source: arXiv 2510.05094.

## 6. Paper 3: MME-CoF, October 2025

A benchmark of 59 problems evaluates six closed models with Gemini-2.5-Pro on five 0–4 dimensions. Best overall Sora-2 averages **1.72**; even the best instruction-alignment score is **0.59**.

Smooth pattern replay does not establish rule-following: numbered points form a swan rather than the required duck; a red point takes a shortcut through a building. The conclusion is that these models are not yet independent zero-shot reasoners. Source: arXiv 2510.26802.

## 7. Paper 4: ThinkingWithVideo, November 2025

Sora-2 appears to solve GSM8K at **98.9%** and beats GPT-5 on visual geometry (**40.2 versus 29.7**). But 98.9 reads the spoken audio answer; the final frame gives **75.7**. Disabling Wan 2.5's prompt rewriter takes GSM8K from **78.4 to zero**. Only **13.91%** of correct-answer cases have a fully correct process.

The presenter's audit finds 13 of the 26 reviewed papers use closed APIs without discussing built-in rewriting. Are our own prompt extenders enabled? Source: arXiv 2511.04570.

## 8. Paper 5: TiViBench and VideoTPO

TiViBench contains **595 problems, 24 task types, three difficulty levels**; strongest Sora 2 has **27.9% single-sample success**.

VideoTPO generates two videos per round, has GPT-4o compare/criticize/rewrite prompts, and defaults to two rounds without changing generator weights. Wan2.1 improves **8.40% to 18.15%**, HunyuanVideo **4.03% to 10.25%**, exceeding best-of-five under original prompts. Formatting/font instructions can make 23+65 appear as 88 without inserting the answer.

Prompt improvements transfer poorly across models and can hurt some dimensions. Source: arXiv 2511.13704.

## 9. Paper 6: Gen-ViRe and quantitative priority

Gen-ViRe criticizes appearance/alignment benchmarks and earlier qualitative demonstrations, but its claim to the first quantitative reasoning assessment is disputed in this presentation. Veo3-ZS already had seven quantitative tasks on **September 24, 2025**; MME-CoF scored reasoning on **October 30**, 18 days before Gen-ViRe's **November 17** release, without being cited.

Its more substantive methodological difference is goal-only prompts rather than step instructions. It does not measure image quality, so the quality-versus-reasoning slogan is not itself an experimental result. Source: arXiv 2511.13853.

## 10. Paper 7: VR-Bench separates reaching from correctness

Across **7,920 maze videos**, reaching the goal and exact shortest-path correctness differ sharply. Zero-shot success reaches up to **83%** in a task setting, but exact match only **5.6%**; VLM exact match can reach **36.1%**. Sora 2 cuts diagonally through walls and Veo 3.1 changes the maze.

The presenter computes five-task mean success/exact-match percentages from Table 1: Sora 2 **62.16/2.24**; Veo 3.1 pro **46.10/1.12**; GPT-5 **33.32/17.50**; Gemini 2.5 Pro **18.06/16.12**; Wan2.2-5B **12.48/0**; LoRA-trained Wan-R1 **83.04/39.72**.

Wan-R1 wins exact match in four categories but loses Sokoban: **4.2% versus 23.6%/25.0%**. Source: arXiv 2511.15065.

## 11. Paper 8: V-ReasonBench judges the final frame

Thirteen tasks across four dimensions use six closed models and pass@5. Final-frame scoring uses rules when possible because VLM judges miscount grids; reported human agreement is **97%**.

Sora-2 scores **72% structured solving** but **26.7% physics**, below Hailuo-02/Vidu-Q2. Four- versus eight-second Sudoku examples both alter given digits and fail; only two example groups are shown, not a statistical duration study.

The authors acknowledge correct endings with wrong processes but retain endpoint evaluation due cost/noise. Longer output is not automatically longer reasoning. Source: arXiv 2511.16668.

## 12. Paper 9: RULER-Bench

Forty consequence-prediction tasks test rule consistency; best Veo3.1 scores **48.87**. A U-tube illustrates equal water levels versus incorrect asymmetric results.

When GPT-o3 adds the expected result directly to prompts, the presenter's five-category averages from Table 4 improve **55.1 to 62.6 for Veo3.1**, **45.5 to 56.7 for Sora2**, still far from perfect; games are excluded. The presenter also flags a table arithmetic issue: **62.62−50.97=11.65**, while the printed delta is 9.65.

Even explicitly stated consequences may not be rendered correctly. Source: arXiv 2512.02622.

## 13. Papers 10–11: opposite December conclusions

VMEvalKit reports reasoning ability with **68% for Sora-2**, using 3×3 mazes, Sudoku missing one cell, 15 problems per category, one sample, and GPT-4o endpoint judgments.

MMGR reports video-maze best **3.67%** and Sudoku **zero**, using 3×3 to 13×13 mazes, **1,853 problems/10 tasks**, and framewise pixel checks requiring every constraint. A Veo-3 path reaches the goal but crosses a wall in frame four and removes one in frame five, so fails.

Different difficulty and scoring can reverse conclusions. Sources: arXiv 2512.05969 and 2512.14691.

## 14. MMGR: video versus image

With the same maze image, video models animate the starting block toward the goal; evaluators track it frame by frame and require unchanged walls/legal motion. Image models draw one continuous route; evaluators check connectivity, wall avoidance, and unchanged layout.

Across eight shared MMGR tasks, the best image model leads: **9.17 versus 3.67 in mazes**, **72.69 versus 10.61 in math**. Other tasks favor video: irregular mazes give Veo 3 **75%** versus Nano Banana **zero** in Paper 1. Physical-commonsense motion tasks are video-only because a still image cannot express the whole causal process.

The time dimension is useful only when the task benefits from it; it also introduces cross-frame invariance failures.

## 15. Paper 12: VIPER inspects the process

Rejudging the same videos with full-process rules gives endpoint/full-process success percentages: **Sora 2 47.0/23.3; Veo 3.1 56.1/20.3; Wan 2.6 42.6/18.6; Seedance 1.5 41.1/9.5; Hunyuan 1.5 27.5/8.1; Wan 2.2 26.6/7.7**. Endpoint rates are **2.0–4.3 times** larger.

GPT-5 samples one frame per second against task rubrics. A spinning-chair task requires slowing as raised dumbbells increase radius; this rule is in the judge rubric, not explicitly the generation instruction. A barely rotating example fails process evaluation. Source: arXiv 2512.24952.

## 16. Paper 13: VBVR's million-video training set

VBVR has **150 programmatic abstract tasks** across perception, transformation, spatial, abstraction, and knowledge categories. One hundred tasks each supply 10,000 training videos: **one million training videos and 7,500 tests**; rule-based scoring has reported human Spearman correlation above .9.

Its comparison table reports task/train/test counts: Veo3-ZS **69/0/2,128**; MME-CoF **12/0/120**; VideoThinkBench **24/0/4,149**; TiViBench **24/0/595**; Gen-ViRe **24/0/72**; VR-Bench **5/6,336/1,538**; V-ReasonBench **13/0/326**; RULER **40/0/622**; MMGR **10/0/1,853**.

These are VBVR's table definitions, which need not match every earlier paper's headline task counts. The field previously emphasized testing over reproducible training/scaling. Source: arXiv 2602.20159.

## 17. VBVR improves with data, then saturates

Wan2.2 LoRA overall scores by training size are **0: .371; 50k: .549; 100k: .623; 200k: .689; 300k: .682; 400k: .682; 500k: .685**. Human performance is **.974**; zero-shot Sora 2 **.546**.

The 50 unseen tasks improve **.329 to .610** but remain about .15 behind seen tasks. LTX-2.3 also saturates after 200k, near .51.

The report emphasizes controllability before reasoning: a polar bear crossing walls or an appearing extra bowl means the scene itself is not held fixed.

## 18. Paper 14: reasoning across denoising steps

Decoding clean predictions at successive denoising steps shows early alternatives, middle commitment, and late detail refinement. Perturbing all frames at one denoising step reduces **.685 to below .3**; perturbing one frame throughout denoising leaves about **.6**.

Reducing roughly 100 frames to 17 gives **.663**, while one-frame generation gives **.581**. This challenges a literal Chain-of-Frames account in favor of Chain-of-Steps, without making video time irrelevant. The presenter flags a suspicious repeated .685 row at 33 frames in Table 5. Source: arXiv 2603.16870.

## 19. Denoising behavior, ensembles, and distillation

Qualitative examples show working memory under occlusion, early correction, and recognition before action. Paper 23 later measures how rare correction is.

A training-free ensemble averages layers **20–29** across seeds at the first denoising step. Relative to **.685**, gains for **2/3/4/5/6 seeds** are **+.003/+.031/+.044/+.035/−.010**; three seeds give **.716**, four **.729**, six **.675**.

Distilling to four steps reduces **.685 to .605**, raising whether acceleration removes useful reasoning computation.

## 20. Paper 15: MME-CoF-Pro's stepwise rubrics

The successor expands **59 problems/12 types to 303/16**, with per-problem rubrics averaging **4.6 steps**, judged by Gemini-2.5-Flash. On ten videos rated by ten humans, Spearman correlations are **.61 for step rubrics, .17 for instruction alignment, −.41 for endpoint correctness**; this remains a small validation sample.

No-hint reasoning/visual-quality means are **Veo 3.1 55.9/49.5; fast 55.9/47.6; Sora 2 49.9/60.9; Seedance pro 35.7/43.9; fast 37.5/47.4; Kling 2.1 13.8/65.1; Cosmos-Predict2 28.6/37.8**. Kling has highest visual quality and lowest reasoning.

Text-hint changes in that order are **+4.2,+3.4,+7.4,+2.6,+3.1,−.4,+7.9**; first-frame drawn hints on eight categories give **+10.8,−2.5,+4.3,+.6,+5.5,+3.1,+6.0**. Arrows may be rendered as scene content. Source: arXiv 2603.20194.

## 21. Paper 16: ChEaP locks routes early

In icy-lake mazes, predicted routes are largely fixed by step five. Early seed filtering achieves comparable accuracy with **3.3× less compute**; routes over 13 moves remain difficult and the model may move the gift instead.

Success by path length, full-seed generation / early selection / selection-plus-chaining: **≤5: 65/93/94%; 6–9: 68/85/91%; 10–13: 7/16/67%; ≥14: 0/2/15%**.

Chaining continues from a useful last frame for at most three clips. The external scorer knows obstacles and goal coordinates; that information is not learned solely from video generation. Source: arXiv 2603.30043.

## 22. Paper 17: CLVG-Bench and multi-turn failure

Text/image/audio/video contexts span six broad categories and 47 subcategories. In interactive teaching, users randomly answer correctly/incorrectly and the model generates the next response.

Seedance 1.5/2.0 score below **10% in turn one**, **zero in turns two/three**, and **zero full-session success**. Seed 2.0 preprocessing/script planning raises per-turn results to about **45–60%**, sessions to **26%/34%**. Single-turn logic improves **21.3% to 49.0%** with VLM interpretation/rewriting.

The authors describe external VLMs as partial remedies; generator reasoning still needs training. Source: arXiv 2604.19193.

## 23. Paper 18: CollabVR's plan–render–check loop

A VLM plans only the next step; the video model generates a short bidirectional segment from the previous last frame; the VLM diagnoses failures and retries from the same frame up to three times.

VBVR-Wan2.2 improves **.671 to .757**. One/two/four-sample best-of results are **.671/.694/.707**, generating **3.70/7.40/14.80 seconds** per problem; CollabVR uses **10.91 seconds**. VLM-call cost is excluded, qualifying matched-compute claims.

About half of segments pass first try; **14.7%** are rescued by regeneration; **35.9%** fail all three. Gains belong to the video-plus-language system, with generator weights unchanged. Source: arXiv 2605.08735.

## 24. Paper 19: three ways to use test-time compute

**Naive scaling:** choose among samples or ensemble seeds. It cannot select solutions the model cannot generate; best-of-five moves **.666 to .683**, taking **14 to 70 seconds**.

**VLM as solver:** write plans/prompts, as in VideoTPO/CollabVR. Correct text may still be hard to render; this comparison gives VideoTPO **.634 in 57 seconds**.

**VLM as teacher:** generate task-specific checks and directly optimize the generator, reaching **.781 in 69 seconds**; generic checks give **.712**. Source: arXiv 2606.02564.

## 25. Task-specific yes/no rewards and per-problem LoRA

A **4B VLM** reads the initial image/instruction and writes one endpoint check plus **one to three process checks**. It evaluates **24 frames** after each update; probability of “yes” is the reward, with gradients updating LoRA.

First-denoising-step optimization gives **.781** versus **.705** for the last step. Endpoint-only gives **.758**, process-only **.692**, baseline **.666**. Average optimization is **16 updates/69 seconds**. On RULER, **46.4 rises to 68.2**, above Veo 3.1's **65.0**.

Remaining failures often reflect the teacher missing violations; judge reliability is the bottleneck.

## 26. Paper 20: OpenCoF reasoning tokens

LoRA on **17,000 videos/11 tasks** improves Wan2.2-I2V-A14B, with optional **16 visual tokens** before video tokens or **16 text tokens** before text tokens. Text encoder/VAE remain frozen.

VIPER full-process success for base / data tuning / visual tokens / text tokens is **3.3/7.5/8.2/8.8%**. Corresponding MME-CoF scores are **1.00/1.30/1.34/1.35**; Gen-ViRe **.304/.391/.441/.406**; RULER **55.8/56.8/59.6/57.7**.

The base result is rerun by OpenCoF, versus **7.7%** in VIPER's paper. Token versions train five epochs versus two for plain fine-tuning. All four score zero on symbolic whiteboard tasks. Source: arXiv 2607.08763.

## 27. Paper 21: autoregressive speed versus revisability

HDR studies streaming video reasoning. Bidirectional diffusion jointly revises all frames through denoising; AR emits chunks conditioned on past output, reuses cache, and supports closed loops, but cannot revise emitted mistakes.

With the same Wan2.2-5B and **18,000 training videos**, bidirectional/AR success is **60.0/34.2%** and per-latent wait **37.9/.72 seconds**. Mazes fall **90% to 12%**, often due premature branching or disappearing content.

HDR retains noisy coarse representations before fine streaming output to delay commitment. Source: arXiv 2607.15278.

## 28. HDR's duration is ordinary; reasoning depth increases

HDR uses **125 frames at 16 FPS: 7.8 seconds**, comparable with eight-second Veo3-ZS/VR-Bench examples and 5.4-second OpenCoF training clips.

The presenter counts moves in six project examples: one-stroke drawing **9**, water pouring **10**, 3×3 sliding puzzle **11**, Sokoban **12**, five-disk Hanoi **22**, and 9×9 maze **24**. These are example counts, not claims about optimal solution lengths. Earlier examples include one-move chess/Sudoku and up to eight moves in 3×3 mazes.

Framewise scripts require every move legal and final completion. Untrained Wan2.6 gets **2.16%**, Veo zero on this setup.

## 29. HDR: hierarchical denoising

Arrange **32 latents into six levels: 1,2,4,8,16,32**. Generate coarse levels first and refine; only the finest streams. Coarse levels use **five denoising steps**, finest **50**, retaining uncertainty longer.

Success by one through six levels is **34.2,38.4,40.1,59.2,60.3,60.3%**, matching bidirectional **60.0%** on average. With one denoising step HDR/bidirectional score **34.7/17.8%**; with 2% training data **50.0/31.2%**.

Prefill costs **16.2 seconds versus AR's 2.4**, despite about .70 seconds per latent afterward. Maze/Sokoban/one-stroke remain worse than bidirectional; Hanoi/pouring are better. Late wall/color failures remain.

## 30. Paper 22: VIPE changes input realism

On a 100-problem three-choice physical task (chance **33.3%**), Veo3.1 improves **41.3% to 59.3%** after realistic first-frame editing. Three things change: image, prompt (only the red ball moves; boards remain static), and ball-tracking scorer.

Line-drawing / 3D-nonrealistic-control / realistic scores are **Wan2.2 32.4/35.0/42.3%; Veo3.1 41.3/44.0/59.3%; Omni Flash 56.3/64.5/67.5%**. Realism effects therefore vary by model.

Twenty original-image samples with voting give **50.0%**, versus **59.3%** for one realistic sample and up to **68.0%** with voting. The paper reports an eight-second Veo clip at $3.20. Automatic image edits reduce earlier maze error only **2.6–18.4%**; demos are not the same evaluation set. Source: arXiv 2607.25537.

## 31. Paper 23: VGI-Bench's realistic process tests

Twenty-seven tasks in visual organization, spacetime dynamics, structured puzzles, and physical operations require legal intermediate steps. A VLM combines completion and rubric scores; strict success requires both perfect.

Human/problem-answering performance is **97.1%**. Model strict success: **Seedance2.0 14.0; MiniMax-H3 12.1; VBVR-Wan2.2 11.0; Kling3.0 9.5; Sora2 6.2; Veo3.1 5.3; Wan2.2 2.3; Hunyuan1.5 1.0%**.

VBVR fine-tuning gains depend on structural similarity to training: **15.3 to 55.8 (+40.5)** for same structure, **17.8 to 34.9 (+17.1)** for partial, **29.2 to 35.4 (+6.2)** for different; Wan2.1 loses 3.6 in the different group. Source: arXiv 2608.19583.

## 32. How common is denoising self-correction?

VGI-Bench decodes steps **1,2,3,4,10,20,40** for four open models. Humans label six adjacent intervals for **117 examples: 702 pairs**.

Only **two wrong-to-correct transitions** occur, one in 1→2 and one in 3→4, each **.9% of 117**. None occur after step four. Of **102 changes**, **95** are wrong-to-different-wrong, **five** correct-to-wrong, and **two** wrong-to-correct. About nine tenths of late predictions do not change.

Both studies see early commitment. Paper 14's correction examples can be real but rare; this frequency audit uses realistic tasks where baseline success is low, and does not establish rates on abstract tasks.

## 33. Paper 24: VBVR-Pro deepens tasks and uses rules

Retain/rewrite 150 old tasks, add 150 new tasks, and hold out 50. Multistep-task incidence rises **10/150 (6.7%) to 70/150 (46.7%)**; median connected components rises **12 to 80**. In 150 paired depth judgments, new tasks are deeper in **113**, old in **20**, with **17** inconsistent order-swapped judgments.

Base/VBVR/Pro transfer scores: V-ReasonBench **10.21/18.05/38.22**; MME-CoF-Pro **24.76/34.13/48.39**; VideoThinkBench-mini **25.71/30.72/52.86**. All seven external benchmarks improve over VBVR, but RISE-Video only by .24; a successful-looking 15×15 maze still crosses walls.

Repeated zero-temperature VLM scoring changes **54.6/69.5/80.8/92.8%** of examples for GLM/Gemma/Qwen/Gemini, versus zero for rules. From **.470**, further SFT gives **.503**, VLM-reward RL **.508**, rule-reward RL **.548**. Source: arXiv 2608.26105.

## 34. Paper 25: WROP's 3D continuation tests

**150 Blender generators**, six task families, test object permanence and solidity by giving **2.5 seconds** and requesting another **2.5 seconds**. Twenty humans blindly compare 14 models; VLM scoring is avoided due its own permanence limits.

Elo values in paper order are **Wan3.0 Prime 1723.6; MiniMax H3 1723.6; author-tuned PWM-WROP 1679.5; Seedance2.5 1649.6; Runway Aleph2 1518.3; Wan-VACE14B 1506.7; OmniFlash1.1 1492.5; Kling O3Pro 1471.3; Grok continuation 1457.0; LTX2.3 Extend 1453.4; Cosmos3 Super 1409.2; LTX2.3 Dev 1398.9; HY-OmniWeaving 1268.5; MAGI1-24B 1248.0**; the original chart supplies 95% intervals.

The top two redraw using reference rather than strict continuation. Six of seven editing methods rank 5–12. Cosmos3-Nano is tuned with **1.5 million videos**, but the untuned model is not evaluated, limiting data attribution. Source: arXiv 2609.28654.

## 35. Paper 26: Rubik scaling and delayed accuracy gains

From a solved **2×2×2 cube**, an instruction supplies nine turns; a fixed camera sees three faces. Seven video DiTs from **20M to 1B parameters** train from scratch on up to **eight million videos**, each used once, and generate 80 frames.

Validation flow MSE uses 256 held-out teacher-forced videos and smoothly approaches about **10^-3**. Frame accuracy instead requires all 12 visible stickers correct over **100 problems × nine settled states** and rises late/abruptly. At **.1 PF-days**, 70M gives **44.6%**, 1B **.3%**; 1B reaches **83.7% at 3.14 PF-days**. With 1.5M videos, lower-MSE 1B scores **3.67% versus 70M's 41.00%**.

Full-trajectory accuracy requires nine correct states: bidirectional checkpoints score zero, best AR roughly 36%. Extrapolated 98%-success compute varies by 12 orders with fit segment (**248.9 versus 1.425×10^14 PF-days**); authors label it illustrative. Source: arXiv 2609.36599.

## 36. Why hidden stickers make a useful test

Moves uniquely permute 24 stickers; only 12 are visible. After turns, previously hidden colors must be remembered. There are **18×15^8 ≈4.6×10^10** nine-move sequences, versus at most **8×10^6** training videos and 100 unseen tests. Programmatic color reading counts a frame wrong if one sticker is wrong; VAE-reconstructed truth reads at 100%.

For 270M, three-face versus full-visibility AR accuracy is **34.67/93.44% averaged over nine states**, **1/88% at move nine**. Bidirectional is **27.89/42.89% average**, **0/0% final**.

Correct geometry appears at **.034 PF-days**, all colors at **.57**, about 17× later. At move nine, a flow-based action probe gives **80.6%** correct turns (truth ceiling **92.1%**), while all-sticker accuracy is **.3%**. Motion, appearance, and state are different achievements.

## 37. Symbolic state and state-guided video

A **2.8M** Transformer using a 12×6 visible-color table and **100,000 training problems** achieves 20-step full-trajectory accuracy **92.81% AR / 99.85% bidirectional**, at **.008/.0004 PF-days**. Largest video training uses **3.14 PF-days**, about 400× the symbolic AR cost, for a shorter task.

A **20M** video model predicts all 24 sticker colors with simulator-state supervision, then conditions rendering on them. With **three million videos**, average frame accuracy rises **31.1% to 67.3%** at **.0445 PF-days**, near 550M video-only **67.1% at 1.33 PF-days**: roughly 30× less compute.

This tests executing supplied turns and preserving state, not choosing a solution plan. Only one environment is studied; handcrafted sticker state may not generalize. The suggestion that 2×2 cubes lack fixed centers and offer larger stickers is the presenter's inference, not the authors' stated selection reason.

## 38. Answers to the four opening questions

**Who reasons?** Many gains involve language: rewrite effects **78.4 to zero** when disabled, CollabVR **.671 to .757**, and teacher-reward gain **+.115**. The report says reviewed work does not establish whether video-plus-language beats language alone.

**What is correct?** Endpoint rates exceed process rates by **2.0–4.3×**; VLM rescoring can vary **54.6–92.8%**. Strict best zero-shot figures in cited settings include **5.6%,23.3%,14%**.

**Where?** Evidence favors early denoising commitment; ChEaP gives about **93%** route agreement by step five; VGI finds **two corrections in 702 pairs**.

**Can it be taught?** Synthetic data helps but saturates and transfers less to distant tasks. Realistic inputs help; visual fidelity is learned earlier than state correctness. These conclusions retain each study's setting rather than asserting a universal score.

## 39. Appendix: task coverage across the 26 papers

The original appendix distinguishes abstract versus realistic appearance and task families: physics (gravity/collision/fluids), embodied manipulation/navigation, rule puzzles (maze/Sudoku/chess), spatial rotation/viewpoint/puzzles, abstract rules (ARC/analogy/symmetry), math (arithmetic/geometry), and other perception/editing tasks.

Across 26 papers, counts are **abstract 24, realistic 21; physics 20, embodied 17, rule puzzles 23, spatial 16, abstract rules 14, math 17, other 17**. A check means a task is directly evaluated/analyzed; a circle means it appears only through an external benchmark aggregate. Hover details and the full per-paper matrix remain in the original appendix.

The 26 rows are Veo3-ZS, VChain, MME-CoF, ThinkingWithVideo, TiViBench, Gen-ViRe, VR-Bench, V-ReasonBench, RULER-Bench, VMEvalKit, MMGR, VIPER, VBVR, Demystifying, MME-CoF-Pro, ChEaP, CLVG-Bench, CollabVR, VLM-as-Teacher, OpenCoF, HDR, VIPE, VGI-Bench, VBVR-Pro, WROP, and Rubik-Scaling. This appendix is for questions rather than the spoken presentation.
