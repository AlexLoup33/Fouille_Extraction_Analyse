import requests

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATA_ROOT = Path(__file__).parent.parent / "data/readsb/"

INSTALL_DATA_PREFIX_URL = "https://samples.adsbexchange.com/readsb-hist/"

YEAR = [i for i in range(2017, 2027, 1)]
MONTH = [i for i in range(1, 13, 1)]
DAY = 1


def get_suffix(year: int, month: int, day: int) -> str:
    return f"{year}/{month:02d}/{day:02d}"

def _download_month(year: int, month: int) -> None:
    output_dir = DATA_ROOT / get_suffix(year, month, DAY)
    output_dir.mkdir(parents=True, exist_ok=True)

    for sec in range(0, 235956, 5):
        url = INSTALL_DATA_PREFIX_URL + get_suffix(year, month, DAY) + f"/{sec:06d}Z.json.gz"
        print(f"Getting data from {url}")

        try:
            response = requests.get(url, headers={'Accept-Encoding': 'identity'})
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Failed to download data for {year}-{month:02d}-{DAY:02d}: {e}")
            continue

        output_file = output_dir / f"{sec:06d}Z.json.gz"
        with open(output_file, "wb") as f:
            f.write(response.content)


def download_set():
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [
            executor.submit(_download_month, year, month)
            for year in YEAR
            for month in MONTH
        ]
        for future in futures:
            future.result()

if __name__ == "__main__":
    download_set()

