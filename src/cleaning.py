import numpy as np
import pandas as pd


def load_raw_data(filepath: str) -> pd.DataFrame:
    """Memuat dataset mentah dari file CSV."""
    return pd.read_csv(filepath)


def treat_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """C1. Mengisi missing values pada kolom teks wajib dengan 'Unknown'."""
    out = df.copy()
    text_cols = ["track_name", "track_artist", "track_album_name"]
    out[text_cols] = out[text_cols].fillna("Unknown")
    return out


def deduplicate_tracks(df: pd.DataFrame) -> pd.DataFrame:
    """C2. Menghasilkan dataset lagu unik berdasarkan track_id."""
    return (
        df.sort_values(["track_id", "playlist_genre", "playlist_subgenre", "playlist_id"])
        .drop_duplicates(subset=["track_id"], keep="first")
        .reset_index(drop=True)
        .copy()
    )


def parse_release_year(df: pd.DataFrame, col: str = "track_album_release_date") -> pd.DataFrame:
    """C2. Mengekstrak release_year dari format YYYY-MM-DD, YYYY-MM, dan YYYY."""
    out = df.copy()
    raw = out[col].astype("string").str.strip()

    # 1. Format tanggal lengkap (YYYY-MM-DD)
    year_ymd = pd.to_datetime(raw, format="%Y-%m-%d", errors="coerce").dt.year

    # 2. Format tahun-bulan (YYYY-MM) -> ambil 4 digit awalnya
    is_ym = raw.str.fullmatch(r"\d{4}-\d{2}", na=False)
    year_ym = pd.to_numeric(raw.where(is_ym).str[:4], errors="coerce")

    # 3. Format tahun saja (YYYY)
    is_y = raw.str.fullmatch(r"\d{4}", na=False)
    year_y = pd.to_numeric(raw.where(is_y), errors="coerce")

    out["release_year"] = (
        year_ymd
        .combine_first(year_ym)
        .combine_first(year_y)
        .astype("Int64")
    )
    return out


def treat_invalid_tempo(df: pd.DataFrame) -> pd.DataFrame:
    """C2. Mengubah nilai tempo <= 0 menjadi NaN."""
    out = df.copy()
    out.loc[out["tempo"] <= 0, "tempo"] = np.nan
    return out


def run_cleaning(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Menjalankan seluruh tahapan cleaning dan mengembalikan (df_main, df_unique_tracks)."""
    df_main = treat_missing_values(df_raw)
    df_unique_tracks = deduplicate_tracks(df_main)

    df_main = parse_release_year(df_main)
    df_unique_tracks = parse_release_year(df_unique_tracks)

    df_main = treat_invalid_tempo(df_main)
    df_unique_tracks = treat_invalid_tempo(df_unique_tracks)

    return df_main, df_unique_tracks


if __name__ == "__main__":
    raw_df = load_raw_data("data/spotify_songs.csv")
    main_df, unique_df = run_cleaning(raw_df)
    print(f"df_main shape: {main_df.shape}")
    print(f"df_unique_tracks shape: {unique_df.shape}")
