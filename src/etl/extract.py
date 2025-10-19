
from pathlib import Path
from typing import Union
import requests
from tqdm import tqdm

def download_file(url: str, dest: Union[str, Path], chunk_size: int = 1<<20) -> Path:
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        with open(dest, "wb") as f, tqdm(total=total, unit="B", unit_scale=True, desc=dest.name) as pbar:
            for chunk in r.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    pbar.update(len(chunk))
    return dest

def get_input_file(input_path_or_url: str, target_dir: Path) -> Path:
    """Accepts a local path or an http(s) URL. If URL, downloads it to target_dir."""
    if input_path_or_url.startswith(("http://", "https://")):
        filename = input_path_or_url.split("/")[-1]
        dest = target_dir / filename
        return download_file(input_path_or_url, dest)
    else:
        p = Path(input_path_or_url)
        if not p.exists():
            raise FileNotFoundError(f"Input file not found: {p}")
        return p
