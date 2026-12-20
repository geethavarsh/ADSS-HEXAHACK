# AI Defence Sound Shield (ADSS)

**HEXAHACK · HWA26-M76K · HackWithAditya 2026**

Real-time speech enhancement, secure communication and offline multilingual transcription prototype.

## Member contributions

| Member | MC1 | MC2 | MC3 | MC4 |
|---|---|---|---|---|
| HARPITHA G | [MC1](HARPITHA_G/MC1/) | [MC2](HARPITHA_G/MC2/) | [MC3](HARPITHA_G/MC3/) | [MC4](HARPITHA_G/MC4/) |
| GANESH A | [MC1](GANESH_A/MC1/) | [MC2](GANESH_A/MC2/) | [MC3](GANESH_A/MC3/) | [MC4](GANESH_A/MC4/) |
| GAYATHRI K | [MC1](GAYATHRI_K/MC1/) | [MC2](GAYATHRI_K/MC2/) | [MC3](GAYATHRI_K/MC3/) | [MC4](GAYATHRI_K/MC4/) |
| AKSHEYAKUMARAN D L | [MC1](AKSHEYAKUMARAN_D_L/MC1/) | [MC2](AKSHEYAKUMARAN_D_L/MC2/) | [MC3](AKSHEYAKUMARAN_D_L/MC3/) | [MC4](AKSHEYAKUMARAN_D_L/MC4/) |
| GEETHAVARSHINI A | [MC1](GEETHAVARSHINI_A/MC1/) | [MC2](GEETHAVARSHINI_A/MC2/) | [MC3](GEETHAVARSHINI_A/MC3/) | [MC4](GEETHAVARSHINI_A/MC4/) |
| JAYASRIVARUNI J | [MC1](JAYASRIVARUNI_J/MC1/) | [MC2](JAYASRIVARUNI_J/MC2/) | [MC3](JAYASRIVARUNI_J/MC3/) | [MC4](JAYASRIVARUNI_J/MC4/) |

## Final requirements

See [R1–R5 and NFR](Final_Requirements/), [architecture](Final_Requirements/installation/docs/ARCHITECTURE.md), and [verification record](Final_Requirements/installation/docs/VERIFICATION.md).

## Installation and run

The installation package is under [Final_Requirements/installation](Final_Requirements/installation/). Copy its contents into the existing ADSS_FINAL runtime root (not the reorganized evidence tree). With the runtime source, models and compatible Ubuntu/WSL dependencies present:

```bash
bash setup.sh
bash start.sh
```

Choose option 1 for the secure dashboard at http://127.0.0.1:8000; option 2 runs tests. See the installation README for environment variables, prerequisites and test commands. The supplied repository does not contain the complete integrated runtime or model weights; a fresh clone alone is not a verified runnable deployment.

## Repository notes

Member numbering follows the names in the supplied MC4 READMEs. Earlier work is grouped by its existing member number and subject; MC1 folders without source material contain navigation notes only. Original evidence and source are retained, not independently certified. See [file mapping](docs/file_mapping.csv). Existing historical links or commands inside preserved documents may refer to their original runtime paths.

Commit this reorganization on top of the existing Git history. A ZIP does not include that history or create a Git tag. Create `phase2-final` after final review. Demo video was not included in the supplied snapshot.
