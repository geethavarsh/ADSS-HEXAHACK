# Member 4 - Model Training

## Scope
Dataset generation, mixing, model configuration and export scripts. Original configurations cover different SNR ranges: LOW_SNR_FINETUNE_DFN3 uses -5 to -1 dB; custom fine-tuning uses -10 to +10 dB in 2 dB steps. Do not claim exact -5 to +10 dB training or leakage-free splits without verification. Audio datasets and checkpoint weights are not included. Dataset path lists and historical summary dumps omitted.

## Source provenance
Original files copied unchanged from ADSS_ML_SOURCE_20261219_042138.zip. This is a source contribution package, not a standalone tested deployment. Original paths and dependencies may need setup. No runtime tests performed during packaging. Preserve upstream attribution.

## Files
- `DeepFilterNet3_Defence_Finetuned/config.ini`
- `LOW_SNR_FINETUNE_DFN3/config.ini`
- `SAFE_BACKUP_PRETRAINED_DFN3/config.ini`
- `TRAINING_CHECK.txt`
- `anc_v2/scripts/generate_combined_noise_pool.py`
- `anc_v2/scripts/repair_near_silent.py`
- `anc_v2/training_data/dataset_config.json`
- `anc_v2/training_data/dataset_config_testfix.json`
- `anc_v2/training_runs/dfn3_finetune_v1/config.ini`
- `anc_v2/training_runs/dfn3_finetune_v2/config.ini`
- `collect_chopper_noise.py`
- `copter_finetune/config.ini`
- `create_combined_noises.py`
- `create_impulsive_noise.py`
- `create_jet_noise.py`
- `dfnet3_custom_finetune/config.ini`
- `dfnet3_finetune_data/dataset.cfg`
- `export_finetuned_fixed.py`
- `export_finetuned_nojit.py`
- `final_finetuned_model/config.ini`
- `find_chopper_ids.py`
- `low_snr_finetune/config.ini`
- `low_snr_hdf5/dataset.cfg`
- `mix_at_snr.py`
- `mix_audio.py`
- `mix_copter.py`
- `mix_vehicle.py`
- `mix_vehicle_minus5.py`
- `mix_wind.py`
- `rescue_chopper_finetune/config.ini`
- `rescue_chopper_hdf5/dataset.cfg`
- `snr_dataset_test/generate_random_training_dataset.py`
- `split_clean_speech.py`

## GitHub
Extract this folder into the common repository. Review files, commit using `Add dataset preparation and DFN3 training configuration`, and push from your own account.
