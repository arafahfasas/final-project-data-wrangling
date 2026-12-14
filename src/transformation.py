import pandas as pd


def make_decade(year_series: pd.Series) -> pd.Series:
    """Mengonversi release_year menjadi dekade rilis (Int64)."""
    return ((year_series // 10) * 10).astype("Int64")


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Membuat fitur turunan dekade, durasi (menit), dan selisih fitur audio."""
    out = df.copy()
    out["release_decade"] = make_decade(out["release_year"])
    out["duration_min"] = (out["duration_ms"] / 60000).round(2)
    out["energy_minus_valence"] = (out["energy"] - out["valence"]).round(4)
    out["instrumental_minus_speech"] = (
        out["instrumentalness"] - out["speechiness"]
    ).round(4)
    return out


def iqr(series: pd.Series) -> float:
    """Menghitung Interquartile Range (Q3 - Q1)."""
    return float(series.quantile(0.75) - series.quantile(0.25))


def create_aggregations(
    df_main: pd.DataFrame, df_unique_tracks: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Menghasilkan ringkasan statistik per genre dan per dekade."""
    agg_cols = [
        "track_popularity",
        "duration_min",
        "energy_minus_valence",
        "instrumental_minus_speech",
    ]

    genre_agg = df_main.groupby("playlist_genre", observed=True)[agg_cols].agg(
        ["count", "median", iqr]
    )

    decade_agg = (
        df_unique_tracks.dropna(subset=["release_decade"])
        .groupby("release_decade", observed=True)[agg_cols]
        .agg(["count", "median", iqr])
        .sort_index()
    )

    return genre_agg, decade_agg


def create_pivots(df_main: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Menghasilkan pivot table median per (playlist_genre x release_decade)."""
    df_pivot_base = df_main.dropna(subset=["release_decade"])

    return {
        "energy_minus_valence": df_pivot_base.pivot_table(
            index="playlist_genre",
            columns="release_decade",
            values="energy_minus_valence",
            aggfunc="median",
            observed=True,
        ),
        "instrumental_minus_speech": df_pivot_base.pivot_table(
            index="playlist_genre",
            columns="release_decade",
            values="instrumental_minus_speech",
            aggfunc="median",
            observed=True,
        ),
        "duration_min": df_pivot_base.pivot_table(
            index="playlist_genre",
            columns="release_decade",
            values="duration_min",
            aggfunc="median",
            observed=True,
        ),
    }


def integrate_genre_trends(df_main: pd.DataFrame) -> pd.DataFrame:
    """C4. Mengintegrasikan baseline genre dengan tren per dekade (integrated_genre_trends)."""
    genre_baseline = (
        df_main.groupby("playlist_genre", observed=True)
        .agg(
            genre_total_tracks=("track_id", "count"),
            genre_med_popularity=("track_popularity", "median"),
            genre_med_duration=("duration_min", "median"),
            genre_med_ev=("energy_minus_valence", "median"),
            genre_med_is=("instrumental_minus_speech", "median"),
        )
        .reset_index()
    )

    df_valid_decade = df_main.dropna(subset=["release_decade"]).copy()
    genre_decade_stats = (
        df_valid_decade.groupby(["playlist_genre", "release_decade"], observed=True)
        .agg(
            decade_tracks=("track_id", "count"),
            med_popularity=("track_popularity", "median"),
            med_duration=("duration_min", "median"),
            med_ev=("energy_minus_valence", "median"),
            med_is=("instrumental_minus_speech", "median"),
        )
        .reset_index()
        .sort_values(["playlist_genre", "release_decade"])
    )

    integrated = pd.merge(
        genre_decade_stats,
        genre_baseline,
        on="playlist_genre",
        how="left",
        validate="many_to_one",
    )

    integrated["ev_shift_from_genre"] = (
        integrated["med_ev"] - integrated["genre_med_ev"]
    ).round(3)
    integrated["is_shift_from_genre"] = (
        integrated["med_is"] - integrated["genre_med_is"]
    ).round(3)
    integrated["duration_shift_from_genre"] = (
        integrated["med_duration"] - integrated["genre_med_duration"]
    ).round(3)
    integrated["pop_shift_from_genre"] = (
        integrated["med_popularity"] - integrated["genre_med_popularity"]
    ).round(2)

    return integrated


def run_transformation(
    df_main: pd.DataFrame, df_unique_tracks: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Menjalankan seluruh tahapan transformasi dan integrasi data."""
    df_main_trans = engineer_features(df_main)
    df_unique_trans = engineer_features(df_unique_tracks)
    integrated_genre_trends = integrate_genre_trends(df_main_trans)
    return df_main_trans, df_unique_trans, integrated_genre_trends


if __name__ == "__main__":
    from cleaning import load_raw_data, run_cleaning

    raw_df = load_raw_data("data/spotify_songs.csv")
    main_clean, unique_clean = run_cleaning(raw_df)
    main_final, unique_final, trends_final = run_transformation(main_clean, unique_clean)

    main_final.to_csv("processed_main.csv", index=False)
    unique_final.to_csv("processed_unique_tracks.csv", index=False)
    trends_final.to_csv("integrated_genre_trends.csv", index=False)
