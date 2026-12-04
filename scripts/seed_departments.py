"""Seed a local CARE facility's departments from the vg_sso department master.

Reads the `/Departments` groups (name + `dept_id`) from a vg_sso Keycloak realm export and creates one
`facility_organization` of type `dept` per department, with `metadata.hmis_dept_id`. Skips names that already
exist, so re-running is safe. Local development only: it logs in with the fixture superuser.

    python3 -I ohc_plans/scripts/seed_departments.py \
        --realm ../vg_sso/backups/pre_upgrade_20260225_184853/realm-exports/aiims-new-delhi-realm.json \
        --facility "AIIMS New Delhi, Main campus"

Reads only the realm file's groups, never the users export.
"""

import argparse
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:9000"


def call(method, path, body=None, token=None):
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, method=method, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:300]


def departments(realm_path):
    realm = json.load(open(realm_path))
    root = next(g for g in realm["groups"] if g["name"] == "Departments")
    for g in root.get("subGroups") or []:
        dept_id = (g.get("attributes") or {}).get("dept_id", [""])[0]
        yield " ".join(g["name"].split()), dept_id  # collapse stray double spaces


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--realm", required=True)
    ap.add_argument("--facility", default="AIIMS New Delhi, Main campus")
    ap.add_argument("--username", default="admin")
    ap.add_argument("--password", default="admin")
    a = ap.parse_args()

    _, auth = call("POST", "/api/v1/auth/login/", {"username": a.username, "password": a.password})
    tok = auth["access"]
    _, facs = call("GET", "/api/v1/facility/?limit=100", token=tok)
    fid = next(f["id"] for f in facs["results"] if f["name"] == a.facility)
    _, orgs = call("GET", f"/api/v1/facility/{fid}/organizations/?limit=500", token=tok)
    existing = {o["name"] for o in orgs["results"]}

    made = skipped = 0
    for name, dept_id in departments(a.realm):
        if name in existing:
            skipped += 1
            continue
        s, r = call(
            "POST",
            f"/api/v1/facility/{fid}/organizations/",
            {"name": name, "org_type": "dept", "active": True,
             "description": f"HMIS dept_id {dept_id}", "metadata": {"hmis_dept_id": dept_id}},
            tok,
        )
        if s >= 300:
            print("FAILED", name, s, r)
        else:
            made += 1
    print(f"created {made}, skipped {skipped} existing")


if __name__ == "__main__":
    main()
