import numpy as np
import pandas as pd


def validate_wrangled_data(
    df_main: pd.DataFrame,
    df_unique_tracks: pd.DataFrame,
    integrated_genre_trends: pd.DataFrame,
) -> pd.DataFrame:
    """
    Menjalankan 6 aturan validasi utama pada dataset hasil wrangling
    dan memastikan seluruh status bernilai PASS.
    """
    required_cols = [
        "track_id", "track_name", "track_artist", "track_popularity",
        "playlist_id", "playlist_genre", "playlist_subgenre",
        "danceability", "energy", "valence", "tempo", "duration_ms",
        "release_year", "release_decade", "duration_min",
        "energy_minus_valence", "instrumental_minus_speech",
    ]

    checks = [
        (
            "Required Columns Exist",
            set(required_cols).issubset(df_main.columns)
            and set(required_cols).issubset(df_unique_tracks.columns),
        ),
        (
            "Data Types Correct",
            pd.api.types.is_integer_dtype(df_main["release_year"])
            and pd.api.types.is_integer_dtype(df_main["release_decade"])
            and pd.api.types.is_float_dtype(df_main["duration_min"]),
        ),
        (
            "Domain Constraints Valid",
            df_main["track_popularity"].between(0, 100).all()
            and df_main["danceability"].between(0, 1).all()
            and df_main["energy"].between(0, 1).all()
            and (df_main["tempo"].dropna() > 0).all()
            and (df_main["duration_ms"] > 0).all(),
        ),
        (
            "Identifiers Unique",
            df_unique_tracks["track_id"].is_unique
            and len(df_main) == 32833
            and len(df_unique_tracks) == 28356
            and (df_main.duplicated(subset=["playlist_id", "track_id", "playlist_subgenre"]).sum() == 0),
        ),
        (
            "Derived Variables Consistent",
            np.allclose(df_main["duration_min"], (df_main["duration_ms"] / 60000).round(2))
            and np.allclose(df_main["energy_minus_valence"], (df_main["energy"] - df_main["valence"]).round(4))
            and np.allclose(df_main["instrumental_minus_speech"], (df_main["instrumentalness"] - df_main["speechiness"]).round(4)),
        ),
        (
            "Merge Structure Preserved",
            len(integrated_genre_trends) == len(df_main[["playlist_genre", "release_decade"]].drop_duplicates())
            and integrated_genre_trends.isna().sum().sum() == 0,
        ),
    ]

    validation_df = pd.DataFrame([
        {"Check": name, "Status": "PASS" if passed else "FAIL"}
        for name, passed in checks
    ])

    assert (validation_df["Status"] == "PASS").all(), "Terdapat aturan validasi yang FAIL!"
    return validation_df


def hitung_kualitas(data: pd.DataFrame, is_after: bool = False) -> tuple[float, float, float, float]:
    """Menghitung metrik Completeness, Uniqueness, Validity, dan Consistency."""
    completeness = 1 - (data.isna().sum().sum() / data.size)
    uniqueness = 1 - (data.duplicated(subset=["playlist_id", "track_id", "playlist_subgenre"]).sum() / len(data))
    validity = (
        data["track_popularity"].between(0, 100)
        & data["danceability"].between(0, 1)
        & data["energy"].between(0, 1)
        & (data["tempo"].isna() | (data["tempo"] > 0))
        & (data["duration_ms"] > 0)
    ).mean()

    if not is_after:
        consistency = (data["track_album_release_date"].astype(str).str.len() == 10).mean()
    else:
        consistency = data["release_year"].between(1900, 2026).mean()

    return completeness, uniqueness, validity, consistency


def generate_quality_comparison(df_raw: pd.DataFrame, df_main: pd.DataFrame) -> pd.DataFrame:
    """Membuat tabel perbandingan skor kualitas data sebelum dan sesudah wrangling."""
    before_scores = hitung_kualitas(df_raw, is_after=False)
    after_scores = hitung_kualitas(df_main, is_after=True)

    quality_comparison = pd.DataFrame({
        "Indikator": ["Completeness", "Uniqueness (Key)", "Validity", "Consistency (Tanggal/Tahun)"],
        "Before (%)": [round(x * 100, 4) for x in before_scores],
        "After (%)": [round(x * 100, 4) for x in after_scores],
    })
    quality_comparison["Perubahan (%)"] = (
        quality_comparison["After (%)"] - quality_comparison["Before (%)"]
    ).round(4)

    return quality_comparison


if __name__ == "__main__":
    from cleaning import load_raw_data, run_cleaning
    from transformation import run_transformation

    raw_df = load_raw_data("data/raw/spotify_songs.csv")
    main_clean, unique_clean = run_cleaning(raw_df)
    main_final, unique_final, trends_final = run_transformation(main_clean, unique_clean)

    val_df = validate_wrangled_data(main_final, unique_final, trends_final)
    comp_df = generate_quality_comparison(raw_df, main_final)

    val_df.to_csv("reports/validation_results.csv", index=False)
    comp_df.to_csv("reports/quality_comparison.csv", index=False)

    print("=== VALIDATION RESULTS ===")
    print(val_df.to_string(index=False))
    print("\n=== QUALITY COMPARISON ===")
    print(comp_df.to_string(index=False))
