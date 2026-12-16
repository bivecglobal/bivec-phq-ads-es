"""
Descargador reproducible y verificador SHA-256 de microdatos abiertos nativos en español
para el Manual Técnico #2 de BIVEC Open Lab:
PHQ-9, GAD-7 y PHQ-ADS en Español (Depresión y Ansiedad).

Todas las fuentes son CC BY 4.0 o Dominio Público oficial (CDC NCHS).
Usa curl.exe de Windows como respaldo para ftp.cdc.gov (certificados Schannel).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

SOURCES = [
    {
        "id": "co_cali_2022",
        "filename": "co_cali_2022_raw.xls",
        "url": "https://data.mendeley.com/public-files/datasets/h4kk7nr2cs/files/0b1ebf1d-81f6-4afa-a05d-2d61825427fd/file_downloaded",
        "doi": "10.17632/h4kk7nr2cs.1",
        "license": "CC BY 4.0",
        "scales": ["PHQ-9", "GAD-7", "PSS-10"],
        "citation": "Martínez, L., Zafra, M., Trofimoff, V., & Mosquera, N. (2024). Subjective well-being and mental health: Dataset from a population survey (Cali, Colombia). Mendeley Data, V1.",
    },
    {
        "id": "co_students_2022",
        "filename": "co_students_2022_raw.xlsx",
        "url": "https://data.mendeley.com/public-files/datasets/bytb22nf7m/files/d4e335a8-3565-49f4-bc07-84b16eb73175/file_downloaded",
        "doi": "10.17632/bytb22nf7m.1",
        "license": "CC BY 4.0",
        "scales": ["PHQ-9", "GAD-7", "PSS-10"],
        "citation": "Martínez, L., Robles, E., Trofimoff, V., Vidal, N., Espada, A. D., Mosquera, N., Franco, B., & Sarmiento, V. (2022). Self-reported subjective well-being and mental health of college students - 2022. Mendeley Data, V1.",
    },
    {
        "id": "mx_med_students",
        "filename": "mx_med_students_raw.csv",
        "url": "https://ndownloader.figshare.com/files/12990629",
        "doi": "10.6084/m9.figshare.1305817",
        "license": "CC BY 4.0",
        "scales": ["PHQ-9", "GAD-7", "Epworth"],
        "citation": "Figshare Open Dataset (10.6084/m9.figshare.1305817). Mexican medical students mental health dataset (PHQ-9, GAD-7, Epworth).",
    },
    {
        "id": "nhis_2019_adult",
        "filename": "adult19csv.zip",
        "url": "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHIS/2019/adult19csv.zip",
        "doi": "CDC-NHIS-2019-ADULT",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["PHQ-8", "GAD-7"],
        "use_curl": True,
        "citation": "National Center for Health Statistics (CDC). (2020). National Health Interview Survey (NHIS) 2019 Sample Adult Public Use File.",
    },
    {
        "id": "nhis_2019_paradata",
        "filename": "paradata19csv.zip",
        "url": "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHIS/2019/paradata19csv.zip",
        "doi": "CDC-NHIS-2019-PARADATA",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["Paradata-Language"],
        "use_curl": True,
        "citation": "National Center for Health Statistics (CDC). (2020). National Health Interview Survey (NHIS) 2019 Paradata Public Use File.",
    },
    {
        "id": "nhis_2022_adult",
        "filename": "adult22csv.zip",
        "url": "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHIS/2022/adult22csv.zip",
        "doi": "CDC-NHIS-2022-ADULT",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["PHQ-8", "GAD-7"],
        "use_curl": True,
        "citation": "National Center for Health Statistics (CDC). (2023). National Health Interview Survey (NHIS) 2022 Sample Adult Public Use File.",
    },
    {
        "id": "nhis_2022_paradata",
        "filename": "paradata22csv.zip",
        "url": "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Datasets/NHIS/2022/paradata22csv.zip",
        "doi": "CDC-NHIS-2022-PARADATA",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["Paradata-Language"],
        "use_curl": True,
        "citation": "National Center for Health Statistics (CDC). (2023). National Health Interview Survey (NHIS) 2022 Paradata Public Use File.",
    },
    {
        "id": "nhanes_2013_demo",
        "filename": "DEMO_H.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DEMO_H.xpt",
        "doi": "CDC-NHANES-2013-2014",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["Demo-SIALANG"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2013-2014 DEMO_H.",
    },
    {
        "id": "nhanes_2013_dpq",
        "filename": "DPQ_H.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/DPQ_H.xpt",
        "doi": "CDC-NHANES-2013-2014",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["PHQ-9", "DPQ100"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2013-2014 DPQ_H.",
    },
    {
        "id": "nhanes_2015_demo",
        "filename": "DEMO_I.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/DEMO_I.xpt",
        "doi": "CDC-NHANES-2015-2016",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["Demo-SIALANG"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2015-2016 DEMO_I.",
    },
    {
        "id": "nhanes_2015_dpq",
        "filename": "DPQ_I.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/DPQ_I.xpt",
        "doi": "CDC-NHANES-2015-2016",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["PHQ-9", "DPQ100"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2015-2016 DPQ_I.",
    },
    {
        "id": "nhanes_2017_demo",
        "filename": "DEMO_J.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DEMO_J.xpt",
        "doi": "CDC-NHANES-2017-2018",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["Demo-SIALANG"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2017-2018 DEMO_J.",
    },
    {
        "id": "nhanes_2017_dpq",
        "filename": "DPQ_J.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DPQ_J.xpt",
        "doi": "CDC-NHANES-2017-2018",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["PHQ-9", "DPQ100"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2017-2018 DPQ_J.",
    },
    {
        "id": "nhanes_2021_demo",
        "filename": "DEMO_L.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DEMO_L.xpt",
        "doi": "CDC-NHANES-2021-2023",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["Demo-SIALANG"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2021-2023 DEMO_L.",
    },
    {
        "id": "nhanes_2021_dpq",
        "filename": "DPQ_L.xpt",
        "url": "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2021/DataFiles/DPQ_L.xpt",
        "doi": "CDC-NHANES-2021-2023",
        "license": "Public Domain (U.S. Gov / CDC NCHS)",
        "scales": ["PHQ-9", "DPQ100"],
        "citation": "National Center for Health Statistics (CDC). NHANES 2021-2023 DPQ_L.",
    },
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dst: Path, use_curl: bool = False) -> None:
    if use_curl:
        res = subprocess.run(
            ["curl.exe", "-fSL", "--retry", "3", "-A", "BIVEC-OpenLab/2.0", "-o", str(dst), url],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"curl failed ({res.returncode}): {res.stderr.strip()}")
        return
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "BIVEC-OpenLab/2.0"})
        with urllib.request.urlopen(req, timeout=90) as r:
            dst.write_bytes(r.read())
    except Exception:
        res = subprocess.run(
            ["curl.exe", "-fSL", "--retry", "3", "-A", "BIVEC-OpenLab/2.0", "-o", str(dst), url],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"Both urllib and curl failed for {url}: {res.stderr.strip()}")


def main() -> None:
    manifest = []
    for src in SOURCES:
        dst = RAW_DIR / src["filename"]
        if not dst.exists() or dst.stat().st_size == 0:
            print(f"Downloading {src['id']} -> {dst.name}...")
            download_file(src["url"], dst, use_curl=bool(src.get("use_curl")))
        digest = sha256_file(dst)
        size = dst.stat().st_size
        print(f"  OK {dst.name:28s} {size:>10,d} B  SHA256={digest[:16]}...")
        item = {k: v for k, v in src.items() if k != "use_curl"}
        manifest.append({**item, "bytes": size, "sha256": digest})
    mpath = RAW_DIR / "RAW_DATA_MANIFEST.json"
    mpath.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved manifest ({len(manifest)} files): {mpath}")


if __name__ == "__main__":
    main()
