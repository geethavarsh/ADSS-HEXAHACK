# ADSS architecture

```mermaid
flowchart TD
 A[Microphone 48 kHz] --> B[PTT and bypass]
 B --> C[DeepFilterNet3 ONNX]
 B -->|Bypass| D[Audio output]
 C --> D
 C --> E[Whisper English ASR]
 E --> F[NLLB Hindi and Telugu translation]
 F --> G[Secure dashboard]
 G --> H[FastAPI role checks and CSRF]
 H --> I[SQLite users sessions audit]
 H -->|Authenticated loopback bridge| B
 C -. separate encrypted call .-> J[AES-GCM UDP peer]
```

The Raspberry Pi deployment and encrypted peer call are separate demonstrated paths. The dashboard integrates local audio control, authentication and translated transcripts. Full multilingual UI and voice cues remain pending.
