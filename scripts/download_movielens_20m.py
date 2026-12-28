"""Download and prepare the official GroupLens MovieLens 20M CSV files for dbt seeds."""
from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
import hashlib

ROOT = Path(__file__).resolve().parents[1]
SEED_DIR = ROOT / "dbt_project" / "seeds"
ARCHIVE = ROOT / "data" / "ml-20m.zip"
URL = "https://files.grouplens.org/datasets/movielens/ml-20m.zip"
FILES = {
    "movies.csv": "movies.csv",
    "ratings.csv": "ratings.csv",
    "tags.csv": "tags.csv",
    "links.csv": "links.csv",
    "genome-scores.csv": "genome_scores.csv",
    "genome-tags.csv": "genome_tags.csv",
}


def main():
    ROOT.joinpath("data").mkdir(exist_ok=True)
    SEED_DIR.mkdir(parents=True, exist_ok=True)
    if not ARCHIVE.exists():
        print("Downloading official MovieLens 20M archive (~190 MB)...")
        urlretrieve(URL, ARCHIVE)
    else:
        print(f"Using existing archive: {ARCHIVE}")

    with ZipFile(ARCHIVE) as zf:
        bad = zf.testzip()
        if bad:
            raise RuntimeError(f"Archive integrity check failed at {bad}")
        for source_name, target_name in FILES.items():
            member = f"ml-20m/{source_name}"
            target = SEED_DIR / target_name
            print(f"Extracting {source_name} -> {target_name}")
            with zf.open(member) as src, target.open("wb") as dst:
                while True:
                    chunk = src.read(8 * 1024 * 1024)
                    if not chunk:
                        break
                    dst.write(chunk)
            print(f"  {target.stat().st_size / (1024 * 1024):,.1f} MB")

    print("\nMovieLens 20M files are ready in dbt_project/seeds/")
    print("Next: cd dbt_project && dbt seed")


if __name__ == "__main__":
    main()
