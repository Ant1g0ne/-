import pickle

import numpy as np

from ml.deap_loader import build_feature_table, extract_trial_features, load_deap_subject


def test_load_deap_subject_supports_preprocessed_python_shape(tmp_path):
    file_path = tmp_path / "s01.dat"
    data = np.ones((2, 40, 128), dtype=float)
    labels = np.array([[6.0, 4.0, 5.0, 7.0], [3.0, 7.0, 5.0, 4.0]])

    with open(file_path, "wb") as file:
        pickle.dump({"data": data, "labels": labels}, file)

    loaded_data, loaded_labels = load_deap_subject(file_path)

    assert loaded_data.shape == (2, 40, 128)
    assert loaded_labels.shape == (2, 4)


def test_extract_trial_features_returns_expected_baseline_columns():
    trial_signal = np.ones((40, 128), dtype=float)

    features = extract_trial_features(trial_signal, sample_rate=128)

    assert features["ch01_mean"] == 1.0
    assert features["ch01_std"] == 0.0
    assert features["ch32_rms"] == 1.0
    assert "band_alpha_ratio" in features
    assert "band_beta_ratio" in features


def test_build_feature_table_creates_binary_deap_rows(tmp_path):
    data_dir = tmp_path / "deap"
    data_dir.mkdir()
    file_path = data_dir / "s01.dat"
    rng = np.random.default_rng(42)
    data = rng.normal(size=(2, 40, 128))
    labels = np.array([[6.0, 4.0, 5.0, 7.0], [3.0, 7.0, 5.0, 4.0]])

    with open(file_path, "wb") as file:
        pickle.dump({"data": data, "labels": labels}, file)

    feature_table = build_feature_table(data_dir, target="valence", threshold=5.0)

    assert feature_table.shape[0] == 2
    assert feature_table["subject"].tolist() == ["s01", "s01"]
    assert feature_table["label"].tolist() == [1, 0]
    assert "ch01_mean" in feature_table.columns
    assert "band_alpha_ratio" in feature_table.columns
