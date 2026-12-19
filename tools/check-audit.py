import json
import sys

with open(sys.argv[1], encoding="utf-8") as source:
    card = json.load(source)["result"]

packages = {package["id"]: package for package in card["packages"]}
members = ("bitpack", "cbor", "dotenv", "fasta", "ids", "ini", "json_value", "jsonl", "plist", "schema_codegen", "xml")
if packages.keys() != {f"hirsel.ai/{name}@1" for name in members}:
    raise SystemExit(f"unexpected audited packages: {sorted(packages)}")
for package_id, entry in packages.items():
    package = entry["card"]
    if package["verdict"] != "pure":
        raise SystemExit(f"{package_id} authority changed: {package['verdict']}")
    for export, reach in package["reached"].items():
        if reach["kinds"] or reach["unresolved"] is not None or reach["contained"] or reach["provided"]:
            raise SystemExit(f"unexpected authority in {package_id} {export}: {reach}")
