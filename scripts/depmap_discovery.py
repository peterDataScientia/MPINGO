"""Phase 1: catalog and CSV schema discovery, never dependency scoring."""
import csv
import hashlib
import io
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit

OUT = Path("results/discovery")
OUT.mkdir(parents=True, exist_ok=True)
CATALOG = "https://depmap.org/portal/api/no-captcha/download/files"
FILES = ("Model.csv", "InferredMolecularSubtype.csv", "CRISPRGeneEffect.csv",
         "CRISPRGeneDependency.csv", "CRISPRScreenMap.csv", "CRISPRInferredCommonEssentials.csv")
REQUIRED = set(FILES[:4])
report = {"timestamp_utc": datetime.now(timezone.utc).isoformat(), "catalog_url": CATALOG,
          "requested_release": os.environ.get("DEPMAP_RELEASE", "latest"),
          "files": {}, "metadata": {}, "production_analysis": False}
SMALL = {"Model.csv", "InferredMolecularSubtype.csv", "CRISPRScreenMap.csv", "CRISPRInferredCommonEssentials.csv"}
LIMIT = 20 * 1024 * 1024

def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")

def get(url, headers=None):
    if urlsplit(url).scheme != "https" or not urlsplit(url).hostname:
        raise ValueError("Expected HTTPS URL")
    return urlopen(Request(url, headers=headers or {}), timeout=90)

def parse_csv(raw):
    if raw.lstrip().startswith(b"<"):
        raise ValueError("HTML/verification instead of CSV; authorized manual download required")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    fields = reader.fieldnames or []
    return fields, list(reader)

def safe_url(url):
    p = urlsplit(url)
    return p._replace(query="", fragment="").geturl()

def clean_error(exc):
    return f"{type(exc).__name__}: {str(exc).split('?')[0][:250]}"

def inspect_file(name, row):
    # Signed query parameters are deliberately omitted from logs and artifacts.
    url = (row.get("url") or "").strip()
    info = {"catalog_metadata": {k:v for k,v in row.items() if not re.search("url|link|token", k, re.I)},
            "url_present": bool(url), "url_without_query": safe_url(url) if url else None}
    report["files"][name] = info
    if not url:
        info["status"] = "no_public_download_url_in_catalog"
        return
    try:
        with get(url, {"Range": "bytes=0-1048575", "Accept-Encoding": "identity"}) as response:
            info["http_status"] = response.status
            info["content_type"] = response.headers.get("Content-Type")
            info["content_range"] = response.headers.get("Content-Range")
            info["content_length_bytes"] = response.headers.get("Content-Length")
            if info["content_range"] and "/" in info["content_range"]:
                total = info["content_range"].rsplit("/", 1)[-1]
                if total.isdigit(): info["verified_total_bytes"] = int(total)
            elif response.status == 200 and str(info["content_length_bytes"]).isdigit():
                info["verified_total_bytes"] = int(info["content_length_bytes"])
            raw_header = response.readline(1048577)
            if not raw_header.endswith(b"\n") or raw_header.lstrip().startswith(b"<"):
                raise ValueError("No valid CSV header in bounded response")
            fields = next(csv.reader([raw_header.decode("utf-8-sig").rstrip("\r\n")]))
            info["column_count"] = len(fields)
            info["first_columns"] = fields[:12]
            info["last_columns"] = fields[-5:]
            if len(fields) < 2:
                raise ValueError("Unexpected CSV schema")
            write_json(name + ".columns.json", fields)
            info["status"] = "header_verified"
        if name in SMALL:
            with get(url) as response:
                raw = response.read(LIMIT + 1)
            if len(raw) > LIMIT:
                raise ValueError("Metadata exceeded 20 MiB discovery cap")
            fields, rows = parse_csv(raw)
            info["downloaded_bytes"] = len(raw)
            info["md5_observed"] = hashlib.md5(raw).hexdigest()
            expected = (row.get("md5_hash") or "").strip().lower()
            if expected and info["md5_observed"] != expected:
                raise ValueError("Metadata MD5 mismatch")
            info["md5_matches_catalog"] = bool(expected)
            info["row_count"] = len(rows)
            info["status"] = "metadata_verified"
            return fields, rows
    except Exception as exc:
        info["status"] = "blocked_or_failed"
        info["error"] = clean_error(exc)

def normalize(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())

def main():
    with get(CATALOG, {"Accept": "text/csv"}) as response:
        raw = response.read(20 * 1024 * 1024 + 1)
    if len(raw) > LIMIT:
        raise ValueError("Catalog exceeded size cap")
    fields, rows = parse_csv(raw)
    if not {"release", "release_date", "filename", "md5_hash"}.issubset(fields):
        raise ValueError("Unrecognized catalog schema")
    report["catalog_columns"] = fields
    report["catalog_rows"] = len(rows)
    releases = sorted({r["release"] for r in rows if re.search(r"\b\d{2}Q[1-4]\b", r["release"]) and "public" in r["release"].lower()},
                      key=lambda x: tuple(map(int,re.search(r"(\d{2})Q([1-4])",x).groups())), reverse=True)
    report["public_releases"] = releases
    request = report["requested_release"].strip()
    matches = releases[:1] if request.lower() == "latest" else [r for r in releases if r == request or request.upper() in r.upper()]
    if len(matches) != 1: raise ValueError("No unique matching public release")
    release = matches[0]
    report["selected_release"] = release
    selected = [r for r in rows if r["release"] == release]
    report["release_dates"] = sorted({r["release_date"] for r in selected})
    report["release_file_count"] = len(selected)
    report["release_files_without_url"] = sum(not (r.get("url") or "").strip() for r in selected)
    write_json("release_catalog_metadata.json", [{k:v for k,v in r.items() if not re.search("url|link|token", k, re.I)} for r in selected])
    datasets = {}
    for name in FILES:
        found = [r for r in selected if r["filename"] == name]
        if len(found) != 1:
            report["files"][name] = {"status": "missing_or_ambiguous", "matches":len(found)}
        else:
            data = inspect_file(name, found[0])
            if data: datasets[name] = data
    if "Model.csv" in datasets:
        fields, models = datasets["Model.csv"]
        if "ModelID" not in fields: raise ValueError("ModelID missing")
        breast = [r for r in models if any("breast" in str(r.get(k,"")).lower() for k in ("OncotreeLineage", "OncotreePrimaryDisease", "OncotreeSubtype", "Lineage", "PrimaryDisease"))]
        report["metadata"]["model_count"] = len(models)
        report["metadata"]["duplicate_model_ids"] = len(models) - len({r["ModelID"] for r in models})
        report["metadata"]["breast_model_count"] = len(breast)
        report["metadata"]["breast_subtypes"] = dict(Counter(r.get("OncotreeSubtype","") for r in breast))
        subtype_fields, subtype_rows = datasets.get("InferredMolecularSubtype.csv", ([], []))
        subtype_id = next((k for k in subtype_fields if normalize(k) in ("modelid", "depmapid", "")), None)
        annotations = {r[subtype_id]: r for r in subtype_rows} if subtype_id is not None else {}
        receptor_fields = [k for k in subtype_fields if re.search(r"breast|pam50|erbb2", k, re.I)]
        report["metadata"]["subtype_annotation_columns"] = receptor_fields
        cols = [k for k in fields if re.search(r"modelid|celllinename|strippedcellline|oncotree|lineage|subtype|primarydisease", k, re.I)]
        merged = [{**{k:r.get(k,"") for k in cols}, **{"annotation:"+k:annotations.get(r["ModelID"],{}).get(k,"") for k in receptor_fields}} for r in breast]
        with (OUT/"breast_model_metadata.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=cols+["annotation:"+k for k in receptor_fields])
            writer.writeheader()
            writer.writerows(merged)
        report["metadata"]["reference_tnbc_models"] = [r for r in merged if any(normalize(r.get(k,"")) in ("mdamb231","mdamb468") for k in cols if "name" in k.lower())]
        report["metadata"]["explicit_triple_negative_labels"] = [r["ModelID"] for r in breast if any("triplenegative" in normalize(v) or normalize(v)=="tnbc" for k,v in r.items() if re.search("subtype|disease",k,re.I))]
        report["metadata"]["note"] = "Receptor annotations are not clinical validation. Basal PAM50 is not equivalent to TNBC. No cohort classification or dependency analysis performed."
    report["discovery_status"]="complete" if all(report["files"][f]["status"] in ("header_verified","metadata_verified") for f in REQUIRED) and report["metadata"].get("breast_model_count",0)>0 else "partial"
    
try:
    main()
except Exception as exc:
    report["discovery_status"]="failed"
    report["error"]=clean_error(exc)
finally:
    write_json("discovery_report.json", report)
    summary = json.dumps(report, indent=2, ensure_ascii=False)
    print(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write("## DepMap discovery\n\n```json\n"+summary+"\n```\n")
sys.exit(1 if report["discovery_status"]=="failed" else 0)
