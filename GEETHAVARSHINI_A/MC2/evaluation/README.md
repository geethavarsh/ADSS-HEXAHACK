# Member 5 - Evaluation

## Scope
Existing PESQ/STOI/SNR and comparison scripts. final_metrics.py compares spectral subtraction, not RNNoise. RNNoise implementation and measured RNNoise comparison are not in the archive. Simulated metrics script excluded. Existing comparison summary is historical and not proof of the required benchmark.

## Source provenance
Original files copied unchanged from ADSS_ML_SOURCE_20261219_042138.zip. This is a source contribution package, not a standalone tested deployment. Original paths and dependencies may need setup. No runtime tests performed during packaging. Preserve upstream attribution.

## Files
- `anc_v2/scripts/compare_v2_all_epochs.py`
- `anc_v2/scripts/create_fixed_benchmark_pairs.py`
- `anc_v2/scripts/pretrained_baseline.py`
- `anc_v2/scripts/pretrained_baseline_paired.py`
- `evaluate.py`
- `evaluate_copter.py`
- `evaluate_demo.py`
- `evaluate_demo_correct.py`
- `evaluate_finetuned.py`
- `evaluate_unseen.py`
- `evaluate_vehicle.py`
- `evaluate_vehicle_minus5.py`
- `evaluate_wind.py`
- `final_metrics.py`
- `final_model_comparison/comparison_summary.txt`
- `jet_metrics.py`
- `snr_dataset_test/compare_original_vs_finetuned.py`
- `snr_dataset_test/evaluate_one_case.py`
- `snr_dataset_test/evaluate_siren_5snr.py`
- `spectral_subtraction.py`

## GitHub
Extract this folder into the common repository. Review files, commit using `Add speech quality evaluation and baseline comparison source`, and push from your own account.
