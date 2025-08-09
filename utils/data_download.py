# utils/ensure_data.py
import os, gzip, shutil
from pathlib import Path
import requests

ENSEMBL_RELEASE = "114"
SPECIES = "homo_sapiens"

FA_NAME_GZ = "Homo_sapiens.GRCh38.cdna.all.fa.gz"
GTF_NAME_GZ = f"Homo_sapiens.GRCh38.{ENSEMBL_RELEASE}.gtf.gz"
FA_NAME = FA_NAME_GZ[:-3]
GTF_NAME = GTF_NAME_GZ[:-3]

FA_URL = f"https://ftp.ensembl.org/pub/release-{ENSEMBL_RELEASE}/fasta/{SPECIES}/cdna/{FA_NAME_GZ}"
GTF_URL = f"https://ftp.ensembl.org/pub/release-{ENSEMBL_RELEASE}/gtf/{SPECIES}/{GTF_NAME_GZ}"

def get_data_dir() -> Path: 
    return Path(Path(__file__).parent.parent/"data").resolve()

def _download(url: str, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                if chunk:
                    f.write(chunk)

def _gunzip(src_gz: Path, dest: Path):
    if dest.exists():
        return
    with gzip.open(src_gz, "rb") as f_in, open(dest, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)

def download_data(data_dir: str | Path | None = None) -> dict:
    d = Path(data_dir).resolve() if data_dir else Path(get_data_dir())
    fa_gz, gtf_gz = d / FA_NAME_GZ, d / GTF_NAME_GZ
    fa, gtf = d / FA_NAME, d / GTF_NAME

    if not fa.exists():
        if not fa_gz.exists():
            print(f"Downloading {FA_URL} -> {fa_gz}")
            _download(FA_URL, fa_gz)
        print(f"Decompressing {fa_gz} -> {fa}")
        _gunzip(fa_gz, fa)

    if not gtf.exists():
        if not gtf_gz.exists():
            print(f"Downloading {GTF_URL} -> {gtf_gz}")
            _download(GTF_URL, gtf_gz)
        print(f"Decompressing {gtf_gz} -> {gtf}")
        _gunzip(gtf_gz, gtf)

    return {"fa": str(fa), "gtf": str(gtf)}
