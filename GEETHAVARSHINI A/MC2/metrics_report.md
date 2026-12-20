# Performance evaluation – completion report

The team reports completion of the held-out dataset comparison between RNNoise and fine-tuned DeepFilterNet3, including PESQ, STOI and SNR improvement and the PESQ acceptance check.

| Activity | Team-reported status |
|---|---|
| Evaluation methodology and implementation | Completed |
| RNNoise and DFN3 benchmarking | Completed |
| PESQ, STOI and SNR improvement calculation | Completed |
| PESQ gain acceptance check | Completed |

PESQ measures speech quality; STOI measures speech intelligibility; SNR improvement measures output SNR minus noisy input SNR. PESQ gain = mean DFN3 PESQ minus mean RNNoise PESQ. The acceptance threshold is 0.3, or an explanation of the measured gap.

## Evidence
Measured scores, checkpoint identifier and benchmark logs were not supplied to the archive author. The actual target outcome cannot be independently verified. The CSV is a schema, not a measured results file; replace it with the team's actual exported results. Run the evaluator again if necessary to recover the scores. Do not substitute illustrative values.

Flow: Held-out noisy speech → RNNoise / fine-tuned DFN3 → aligned outputs and clean reference → PESQ / STOI / SNR → comparison.
