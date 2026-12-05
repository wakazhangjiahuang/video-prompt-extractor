---
name: video-prompt-extractor
description: Multi-genre video reverse-engineering engine (v3.0). Analyzes any uploaded reference video via objective telemetry and 5-Domain orthogonal decomposition (Composition, Typography, Visual Overlay, Motion & Look, Audio & Pacing), compiling a standalone dual-state prompt.md (natural language + precise Design Tokens) ready for any traditional editing skill without locking timestamps or card counts. Use when the user uploads a sample video to extract reusable editing prompts, style specs, or modular motion-graphics templates.
allowed-tools: execute_bash view_file write_to_file
---
# video-prompt-extractor

Reverse-engineer any reference video into a reusable, cross-platform, 5-Domain orthogonal `prompt.md` specification (natural language plus precise Design Tokens) with zero Phase B renderer coupling.

## Workflow

1. **Gate 1 (Objective Telemetry)**: Run `scripts/extract_telemetry.py <video.mp4>` to extract measured resolution, FPS, loudness, scene cuts, and dense keyframes (`+/- 0.3s` around cuts). Detect video genre and aspect ratio (`9:16`, `16:9`, `3:4`, `1:1`) and normalize pixel specs to `ref_short_edge = 1080px` plus percentage coordinates.
2. **5-Domain Orthogonal Decomposition**: Activate only the domains and sub-types present in the video across:
   - Domain 1: Composition / Frame (explicitly tag Alpha foreground cutout prerequisites and pure-overlay fallbacks)
   - Domain 2: Typography (subtitles, inline highlights, depth-layered text behind subject)
   - Domain 3: Visual Overlay (cards, counters, chat UI, waveforms, 3D exploded layers)
   - Domain 4: Motion & Look (relative stagger offsets, easing curves, transitions, color grade)
   - Domain 5: Audio & Pacing (keyword anchors, BGM ducking, SFX mapping, target LUFS)
3. **Compile Dual-State `prompt.md`**: Follow the 5-section structure (Global Baseline & 5-Layer Z-Index -> 5-Domain Atomic Library with Measured vs. Approximated labels -> Cross-Track Recipes -> Semantic Routing Table -> Pitfalls).
4. **Gate 2 (Static Audit)**: Run `scripts/audit_prompt_md.py <output_prompt.md>` to verify zero hardcoded absolute timestamps, complete Z-Index protocol, Measured vs. Approximated distinction, and cutout fallbacks.
5. **Gate 3 (Cold-Start Cross-Mix Check)**: Confirm a fresh session with no chat history could combine two modules that never appeared together in the original video with zero Z-index or safe-zone collision.
