# Idea Map

Based on Jinyuan Hu's November 30 presentation.

```mermaid
graph TD
    A[Video generator alignment] --> B[Reward sources]
    A --> C[Optimization families]
    A --> D[Credit assignment]
    B --> B1[Human preferences and video critics]
    B --> B2[Latent critics]
    B --> B3[Physics and geometry rules]
    C --> C1[Reward gradients]
    C --> C2[Preference optimization]
    C --> C3[Online policy gradients]
    C --> C4[Reward-weighted regression]
    D --> D1[Denoising steps]
    D --> D2[Video segments and blocks]
    D --> D3[Spatial regions and 3D]
    B1 --> E[Distribution shift and reward hacking]
    B2 --> E
    E --> F[Adaptive critics and independent tests]
    C --> G[Few-step and streaming generation]
    D2 --> G
    B3 --> H[Physics and interactive world models]
    G --> I[Long-horizon and multi-shot evaluation]
    F --> I
    H --> I
```
