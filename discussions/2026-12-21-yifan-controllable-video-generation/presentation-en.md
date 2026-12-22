# Controllable Video Generation with DiTs

## 1. How a diffusion transformer reads conditions

A video generator trained on text may also need to follow a camera path, borrow an effect from a clip and preserve a person from a photograph. Yifan Shen asks how to give each input a precise role.

## 2. Four questions

How does a condition enter the model? What meaning survives encoding? Which subject does it describe? Where should that subject appear over time? The choice of representation runs through all four questions.

## 3. From branches to shared context

Training a separate control branch for depth, pose or edges makes composition difficult. A shared attention sequence can combine them, but it costs more and can blur the roles of the inputs. Multimodal encoders introduce a further question about how to pass meaning to the generator.

## 4. Injecting several conditions

A DiT can read reference tokens in context, share attention with a trained expert or route each input through a different representation. The choice depends on what the input specifies and what the pretrained model already knows.

## 5. Video-As-Prompt

A clip can demonstrate a visual effect without sharing pixel locations with the target. Video-As-Prompt learns the demonstration through a separate expert while the video generator stays frozen.

## 6. Where the two streams meet

The expert reads the demonstration and its caption. The backbone reads the target and its caption. At each layer the two streams share attention. A time offset distinguishes the demonstration from the output, and only the target contributes to the flow-matching loss.

## 7. Pairing clips by effect

VAP-Data uses templates to create clips from about 2,000 real images. More than 100,000 pairs span four groups of effects. Pairing different images by a common template is the presenter’s interpretation of the data procedure. Template artifacts could become shortcuts.

## 8. Separating an effect from its subject

Follow the balloon example across the columns. The left clip demonstrates inflation, the middle image supplies a new subject and the right clip shows the result. The effect should transfer without bringing the original person or animal along.

## 9. Tri-Prompting

A single generation may need to satisfy a scene image, multiview subject references and a movement cue. Tri-Prompting assigns a different job to each input so motion guidance leaves room for appearance detail.

## 10. Controlling foreground and background

The first frame and subject images enter the attention sequence. A separate motion clip combines background tracks with a low-resolution foreground. Training first adapts the generator with LoRA, then trains the motion branch.

## 11. A turn inside a moving shot

In one example a person turns as the camera moves forward. In another, a bison turns while the camera travels left. Compare the coarse pose blocks with the fine details recovered from the subject views.

## 12. Three designs for shared conditioning

VACE standardizes text, frames and masks. FullDiT2 reduces redundant computation by selecting and caching context. OminiControl shows how an image DiT can share attention with condition tokens using few new parameters.

## 13. Understanding visual requests

A multimodal large language model (MLLM) can interpret images and text together. A second path can carry visual detail or preserve how an existing generator reads instructions. The next examples examine what each path contributes.

## 14. The Kling report

A missed instruction could originate in a caption, encoder, reward or evaluator. The report traces these possibilities through an industrial video system. Section 6 examines what happens between the written prompt and the DiT.

## 15. The cup and the order of events

A prompt specifies the lettering on a cup and asks someone to sit before raising it. The generator sees token vectors. If the vectors lose capitalization or order, both instructions become difficult to follow. Encoder choice, perceptual adaptation and layer selection each affect this interface.

## 16. Testing fine distinctions with TED-6K

One of four statements matches the caption. The alternatives change a detail such as a single letter in VANILLA. A trained readout compares the encoded sequences. The talk reports strong correlations with downstream quality on eight image encoders and five video encoders.

## 17. How the readout works

A two-layer Transformer pools information into a learned context token. It trains on caption pairs describing the same visual content. At evaluation time each option and the caption are encoded independently, and cosine similarity selects an answer.

## 18. Choosing a base encoder

With normalized layer averaging, Qwen3-VL-8B scores 56.81 on TED-6K, compared with 55.77 for its text-only counterpart and 51.41 for UMT5-XXL. The larger multimodal model reaches 57.24. The authors use the 8B version.

## 19. Perceptual adaptation

Questions about fine visual details tune the encoder toward appearance, actions and timing. The total score with uniform layer averaging rises from 56.81 to 57.22. Time and action improve, while adjective and adverb scores decline.

## 20. What a single layer misses

Early encoder layers often retain lexical information. Other layers may capture relations and more abstract features. These tendencies overlap. A single layer for every DiT block assumes that all blocks need the same information.

## 21. Routing features by block

Semantic Routing normalizes each encoder layer before learning a weighted mixture for each DiT block. In the image experiment, per-block weighting scores 79.07 against 76.82 for uniform averaging. Different blocks emphasize different layers.

## 22. When the timestep is misleading

Guidance can make an inference sample cleaner than the training schedule predicts. The authors suggest this could make a time-dependent gate select features too early in the schedule. Shifting the gate improves scores only slightly, so the explanation remains tentative.

## 23. Stabilizing the mixture

GRAN-TED observes that layer weights keep drifting while the DiT trains. Freezing them after an initial learning phase stabilizes the conditioning signal. In the video experiment this happens after 12,000 of 20,000 steps.

## 24. Putting the three decisions together

Screen encoders on fine distinctions, adapt the selected model to visual detail, then learn and freeze a layer mixture. The Kling human comparisons in the talk show larger gains in aesthetics and overall quality than in instruction following.

## 25. UniVideo

UniVideo handles generation and editing through a shared model. The multimodal stream interprets instructions, while the generator also receives the visual inputs as latents. This gives image editing examples a way to inform video editing.

## 26. Two paths for each image

A frozen Qwen2.5-VL-7B supplies semantic features through a learned projection. A visual autoencoder provides latents for the same images or videos. Training first aligns the projection, then adapts the generator and adds multiple tasks.

## 27. Generating and editing without a mask

The upper examples combine people and props in a new scene. The lower examples change details such as a hat or hairstyle in an existing video. Removing the direct visual path weakens identity preservation even when the MLLM still receives the reference.

## 28. Alternative interfaces

Any2Caption turns controls into structured text. Bernini connects planning and rendering through visual embeddings. Kling-Omni interprets multimodal requests through a shared interface. The designs differ in what reaches the generator.

## 29. Binding references to the right subject

A person on the left wears red while a dog on the right runs. The generator needs to connect each phrase to the right reference and preserve that connection as the subjects move.

## 30. Aura

A T5-based generator already understands many motion instructions. Aura adds a vision-language model (VLM) to link names to images and uses T5 to align its features. The talk distinguishes the concern about replacing T5 from what the reported ablations actually test.

## 31. Appearance and identity in Aura

Up to six references enter self-attention as visual tokens. A second path reads the same images alongside the prompt and connects an identifier such as PERSON_1 to the intended image.

## 32. Organizing reference tokens

Six slots keep sequence length predictable. Clean references receive a zero noise timestep. Category embeddings mark people, objects and scenes, and position shifts reduce collisions. Appearance remains important for distinguishing two members of the same category.

## 33. Reusing cross-attention

Learned queries collect VLM features. Sentence alignment and token matching bring them into the space expected by T5-trained attention. The two paths reuse the same projections. The final stage mixes in text-only examples to preserve existing skills.

## 34. RefAlign

RefAlign supervises the features extracted from clean reference images. A frozen vision model provides targets during training, and a separation term discourages features of different subjects from overlapping.

## 35. A teacher for the reference branch

A small network projects features from the first nine DiT layers toward DINOv3 features. Training combines this alignment objective with the original generation loss. The teacher and projection are removed at inference.

## 36. Who holds the phone?

The prompt specifies the person in white on the left. Compare facial motion, the phone and its owner across the examples. The loss pairs corresponding patches and separates features from different people. The separation term is zero for a single subject.

## 37. Other routes to identity consistency

BindWeave uses semantic matching, Phantom pairs subjects across clips and SA-V2V uses attention during inference. Each intervenes at a different point in the process of identifying and preserving a subject.

## 38. Geometry as a condition

A camera path specifies changes in viewpoint. A point track specifies a series of locations. Both can tell attention where reference content belongs in the output.

## 39. PE-Field 4D

PE-Field 4D reconstructs geometry and projects source content into a new camera view. Reference positions carry the projected coordinates. Depth helps distinguish points that land in the same place.

## 40. Generating from incomplete views

ViPE estimates camera parameters and depth. A point cloud projected along the target path leaves gaps where the original view lacked information. A video DiT uses these partial views as context to synthesize the new shot.

## 41. Framewise attention

Each target frame reads the keys and values of its associated context. Reference tokens use projected spatial coordinates and a depth-dependent time offset. Repeating source frames before encoding helps preserve correspondence under temporal compression.

## 42. Go-with-the-Track

Anchoring tracks in multiple references tells the generator both which appearance to use and how it should move. Changing the reference while retaining the tracks tests whether those two controls can vary independently.

## 43. Representing a track

A track’s coordinate history gives it a 156-dimensional representation. Pooling maps the features to latent tokens. Reference frames join the video along the time axis, while track features join along the channel axis.

## 44. Following points across frames

Start with points A through D on the three reference images. The colored lines connect these anchors to positions in generated frames. The reference frames leave the sequence after denoising.

## 45. TriMotion

A clip, a sentence and a camera pose sequence can all describe one camera move. TriMotion trains these descriptions to share a motion space. This allows controls to be exchanged or combined.

## 46. Aligning motion embeddings

Each encoder produces a global token and 21 temporal tokens. Cross-modal alignment and pose regression tie them to a common path. A predictor checks motion in latent space, avoiding the cost of decoding every frame during training.

## 47. Switching between camera inputs

Compare a downward tilt with a forward push. For each move, the examples show guidance from video, text and poses, followed by a combination. The talk interprets the individual rows from the figure and refers to the paper for interpolation and sequencing.

## 48. Further camera controls

BulletTime separates scene time from camera motion. FlexTraj unifies point tracks. Seed-Your-Motion changes initial noise, while GimbalDiffusion uses gravity as a reference. A geometric reward offers a way to train against relative pose error.

## 49. Five lessons

Positions can encode both input roles and geometry. A separate expert can protect an existing generator. Semantic interpretation and visual detail can reach it by different paths. A shared representation can make controls interchangeable. Finally, training can supervise the reference features or the resulting camera path directly.
