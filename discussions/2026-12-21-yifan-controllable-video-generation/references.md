# Selected references

These papers and arXiv identifiers come from Yifan Shen’s December 21 [presentation](presentation.html). The slide links open the corresponding examples in English.

## 1. Video-As-Prompt

[arXiv 2510.20888](https://arxiv.org/abs/2510.20888) · [Slide 5](presentation-en.html#5)

A demonstration clip specifies an effect and a separate image supplies the new subject. Can the model transfer an effect from an ordinary recording as reliably as it does from a synthetic template?

## 2. Tri-Prompting

[arXiv 2603.15614](https://arxiv.org/abs/2603.15614) · [Slide 9](presentation-en.html#9)

Coarse foreground pixels guide movement while multiview references supply the subject’s appearance. A turning subject may hide its tracked points. Look at how the coarse motion video preserves pose through the turn.

## 3. Behind Video Generation

[arXiv 2611.04916](https://arxiv.org/abs/2611.04916) · [Slide 14](presentation-en.html#14)

The Kling report traces where a visual instruction can disappear between captioning and evaluation. When a model reverses two actions, check whether the encoder still distinguishes their order.

## 4. GRAN-TED

[arXiv 2512.15560](https://arxiv.org/abs/2512.15560) · [Slide 16](presentation-en.html#16)

TED-6K compares a caption with near matches that differ in a small visual detail. The readout tests what the encoder retains. A separate test must show whether the generator uses that detail.

## 5. Semantic Routing

[arXiv 2602.03510](https://arxiv.org/abs/2602.03510) · [Slide 21](presentation-en.html#21)

Each DiT block can learn its own mixture of text encoder layers. The comparison in the talk uses images. A video test would need to include temporal order and motion.

## 6. UniVideo

[arXiv 2510.08377](https://arxiv.org/abs/2510.08377) · [Slide 25](presentation-en.html#25)

A multimodal model interprets the instruction while visual latents pass fine details to the generator. The visual-path ablation helps separate correct interpretation from successful identity preservation.

## 7. Aura

[arXiv 2607.04311](https://arxiv.org/abs/2607.04311) · [Slide 30](presentation-en.html#30)

Category embeddings and position offsets distinguish references, and a vision-language model maps names to images. What separates two people when both share a category and wear similar clothing?

## 8. RefAlign

[arXiv 2603.25743](https://arxiv.org/abs/2603.25743) · [Slide 34](presentation-en.html#34)

A frozen teacher supervises reference features during training and separates different subjects. The phone example tests both person identity and action. A good facial match alone cannot establish success.

## 9. PE-Field 4D

[arXiv 2607.15667](https://arxiv.org/abs/2607.15667) · [Slide 39](presentation-en.html#39)

Projected token positions connect a reference view to a target camera path. Watch for depth errors where surfaces overlap and for gaps where the source view offers no evidence.

## 10. Go-with-the-Track

[arXiv 2606.20891](https://arxiv.org/abs/2606.20891) · [Slide 42](presentation-en.html#42)

A point track links a location in a reference image to its intended path through the output. Changing just the reference image tests whether the model can keep the path while changing appearance.

## 11. TriMotion

[arXiv 2606.20774](https://arxiv.org/abs/2606.20774) · [Slide 45](presentation-en.html#45)

A video, sentence or pose sequence can describe a camera move in a common embedding space. A useful check is whether timing and speed survive a switch from precise poses to text.
