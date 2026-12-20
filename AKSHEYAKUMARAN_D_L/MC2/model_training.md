# DeepFilterNet3 training plan and progress

## Method
Clean speech + scaled noise → 48 kHz training audio → pretrained DFN3 → fine-tuning → validation → best checkpoint → held-out evaluation.

Noise is scaled using signal and noise mean-square power: gain = sqrt(Pspeech / (Pnoise × 10^(SNR/10))). The same scale is applied to clean, noise and mixture to prevent clipping without changing SNR.

## Dataset sources (suggested, not confirmed collected)
- Clean speech: https://www.openslr.org/12/ (LibriSpeech)
- Recorded noise: https://freesound.org/ (check individual licenses and category suitability)
- Model and official training instructions: https://github.com/Rikorose/DeepFilterNet

## Fine-tuning procedure
1. Record the installed repository version and original pretrained checkpoint.
2. Prepare the native HDF5 datasets and dataset configuration using the official repository instructions. Use clean/noise sources from training and validation splits only; configure the native mixer for the required SNR range. Do not treat already mixed noisy files as clean speech.
3. Translate the proposed experiment settings in training_config.ini to the actual native configuration; confirm supported options with the installed version. Start from pretrained weights, monitor validation loss and speech preservation, and save checkpoints.
4. Select the best checkpoint using validation only. Export the model for Member 1's runtime and verify compatibility.
5. Supply identical held-out clean/noisy pairs and transcripts (where available) to Members 5 and 6. Do not tune using test results.

## Evidence to record
- Dataset counts and source licenses: pending verification
- Actual training command and configuration: pending verification
- Checkpoint path, epoch and validation loss: pending verification
- Model export and handoff: pending verification

No measured training gains are claimed by this package.
