"""Reconcile architecture status from authoritative catalogue, retaining all WPK IDs.

Does not regenerate source extraction, classify new ideas, or claim independent acceptance.
"""
import csv,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EK=ROOT/"engineering-knowledge/universal"
COMPLETED_FIELDS=["prototype_disposition","artifact_or_app_url","evidence_note"]
def read(path):
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        rows=list(reader)
        if any(None in row or None in row.values() for row in rows):
            raise ValueError(f"{path.name}: row width does not match header")
        return list(reader.fieldnames),rows
def write(path,fields,rows):
    with path.open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def reconcile(root=ROOT):
    ek=root/"engineering-knowledge/universal"
    _,build=read(root/"registry/built-products.csv");registry={r["Item ID"]:r for r in build}
    fields,opportunities=read(ek/"product-opportunities.csv")
    wpfields,work=read(ek/"work-packages.csv")
    archived_path=ek/"completed-work-packages.csv"
    archived_fields=wpfields+COMPLETED_FIELDS
    archived=read(archived_path)[1] if archived_path.exists() else []
    assert len({r["work_package_id"] for r in work+archived})==len(work)+len(archived)
    assert len({r["opportunity_id"] for r in work+archived})==len(work)+len(archived)
    assert set(registry)=={r["opportunity_id"] for r in opportunities}, "Run full ingestion for changed scope"
    by_id={r["opportunity_id"]:r for r in work}
    archive_by_id={r["opportunity_id"]:r for r in archived}
    identifiers = {rec["opportunity_id"]: rec["work_package_id"] for rec in opportunities}
    for row in work + archived:
        oid = row["opportunity_id"]
        if (identifiers.get(oid) != row["work_package_id"] or
                row["target_repository"] != "jayprophit/passive-incomes" or
                row["target_files"] != f"products/{oid}" or
                any(not row[k].strip() for k in wpfields)):
            raise ValueError(f"Missing or misaligned work package for {oid}")
    for rec in opportunities:
        oid=rec["opportunity_id"];r=registry[oid];old=rec["existing_build_status"];stage=r["Build status"]
        if old==stage:continue
        if stage!="prototype" or old not in {"idea","spec"}:
            raise ValueError(f"Unsupported automatic status transition: {oid} {old}->{stage}")
        wp=by_id.pop(oid);assert wp["work_package_id"]==rec["work_package_id"]
        assert oid not in archive_by_id and r["Artifact or app URL"],oid
        archive={**wp,"prototype_disposition":"PROTOTYPE_RECORDED_NOT_INDEPENDENTLY_ACCEPTED","artifact_or_app_url":r["Artifact or app URL"],"evidence_note":"See product README, manifest and applicable qualification register; not a complete or commercially accepted product."}
        archived.append(archive)
        rec.update(existing_build_status="prototype",build_route="MAINTAIN_AND_QUALIFY",classification_status="EXISTING_PROTOTYPE")
    write(ek/"product-opportunities.csv",fields,opportunities)
    write(ek/"work-packages.csv",wpfields,[w for w in work if w["opportunity_id"] in by_id])
    write(archived_path,archived_fields,archived)
    # These source records describe the exact refreshed live catalogue and registry; all other source IDs remain fixed.
    sf,sources=read(ek/"source-registry.csv")
    for source in sources:
        if source["location"] in ("data/passive-incomes-catalog.csv","registry/built-products.csv"):
            data=(root/source["location"]).read_bytes();source.update(bytes=str(len(data)),sha256=hashlib.sha256(data).hexdigest())
    write(ek/"source-registry.csv",sf,sources)
    covp=ek/"coverage-report.json";cov=json.loads(covp.read_text())
    prototypes=sum(r["Build status"]=="prototype" for r in build);specs=sum(r["Build status"]=="spec" for r in build);ideas=sum(r["Build status"]=="idea" for r in build)
    cov.update(existing_prototypes=prototypes,existing_specs=specs,unbuilt_work_packages=len(by_id))
    cov["coverage_metrics"]["prototype_implementation"].update(numerator=prototypes,denominator=len(build))
    cov["coverage_metrics"]["independent_verification"]["denominator"]=prototypes
    covp.write_text(json.dumps(cov,indent=2)+"\n")
    readme=ek/"README.md";s=readme.read_text()
    s=re.sub(r"(\| `work-packages.csv` \| )\d+",rf"\g<1>{len(by_id)}",s)
    s=re.sub(r"Existing prototypes: \*\*\d+/\d+\*\*",f"Existing prototypes: **{prototypes}/{len(build)}**",s)
    s=re.sub(r"Existing specs: \*\*\d+\*\*; (?:unbuilt ideas/work packages: \*\*\d+\*\*|unbuilt ideas: \*\*\d+\*\*; open work packages \(including specs\): \*\*\d+\*\*)",f"Existing specs: **{specs}**; unbuilt ideas: **{ideas}**; open work packages (including specs): **{len(by_id)}**",s)
    s=re.sub(r"Independent verification: \*\*0/\d+\*\*",f"Independent verification: **0/{prototypes}**",s)
    line="\nCompleted prototype work packages (not independent acceptance) retain their original IDs in [completed-work-packages.csv](completed-work-packages.csv).\n"
    if line not in s:s+=line
    readme.write_text(s)
    print(f"{prototypes}/{len(build)} prototypes; {len(by_id)} open proposed work packages; {len(archived)} archived IDs")
if __name__=="__main__":reconcile()
