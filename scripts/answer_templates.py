"""Draft whole-note answer templates (CARE QuestionnaireResponseTemplate) for four neurosurgical conditions.

Synthetic, consultant-style DRAFT defaults only: typical text and normal/default choices, never patient-specific
facts (dates, measured values, vitals, GCS). Answers are stored exactly as the fill screen writes them
(`{question_id, answer: {values: [{value: "<string>"}], note?}, meta: {}}`, see fill/responseTemplate.ts and
fill/submit/serializeValues.ts): text/choice -> the string, boolean -> "true"/"false", integer -> "3".
Question ids come from questionnaires.py (uuid5 of slug:link_id); every link_id and choice value is validated
against the question definitions at build time. Idempotent: an existing template of the same name is updated.

    python3 scripts/answer_templates.py --dry-run
    python3 scripts/answer_templates.py --load --token "$TOKEN" [--api http://127.0.0.1:9000]
"""

import argparse
import json
import sys
import urllib.parse

import questionnaires as Q

FACILITY = "746076c4-9b7b-4cab-87d0-3637946fe129"
NEUROSURGERY_ORG = "d816ed2b-64ed-482c-bd62-ba0f2b0f4a0e"
DRAFT_DESC = "Draft – review before clinical use"
EYE_ORG = "821a1a49-0a9d-4b23-a66c-120524ce8676"
EYE_CATARACT = "eye-cataract-surgery-note"
ADM, OP, POST, DC = "ns-admission-note", "ns-operation-note", "ns-postop-progress", "ns-discharge-note"


def _questions():
    """slug -> {link_id: plain question}; groups are flattened, structured/read-only/formula are excluded.
    A repeating group is kept whole (its rows are written by `template(rows=...)`)."""
    out = {}
    for make in Q.ALL:
        spec = make()

        def walk(qs, acc):
            for q in qs:
                if q["type"] == "group" and q.get("repeats"):
                    acc[q["link_id"]] = q
                elif q["type"] == "group":
                    walk(q.get("questions", []), acc)
                elif q["type"] not in ("structured", "display") and not q.get("read_only") and not q.get("formula"):
                    acc[q["link_id"]] = q

        out[spec["slug"]] = acc = {}
        walk(spec["questions"], acc)
    return out


QUESTIONS = _questions()


def _entries(question, value):
    """Stored values for one answer, validated against the question definition."""
    kind = question["type"]
    items = value if isinstance(value, list) else [value]
    if kind == "boolean":
        assert all(isinstance(v, bool) for v in items), question["link_id"]
        return [{"value": str(v).lower()} for v in items]
    if kind == "integer":
        assert all(isinstance(v, int) for v in items), question["link_id"]
        return [{"value": str(v)} for v in items]
    assert kind in ("string", "text", "choice") and all(isinstance(v, str) for v in items), question["link_id"]
    if kind == "choice":
        allowed = {o["value"] for o in question["answer_option"]}
        bad = [v for v in items if v not in allowed]
        assert not bad, f"{question['link_id']}: {bad} not in {sorted(allowed)}"
        assert len(items) == 1 or question.get("repeats"), question["link_id"]
    return [{"value": v} for v in items]


def _group_rows(slug, link_id, items):
    """`answer.sub_results` for a repeating group: one list of child answers per row, the shape the fill
    screen saves (fill/responseTemplate.ts). `items` are dicts of child link_id -> value; unset children omitted."""
    group = QUESTIONS[slug][link_id]
    assert group["type"] == "group" and group.get("repeats"), f"{slug}: {link_id} is not a repeating group"
    children = {c["link_id"]: c for c in group["questions"]}
    out = []
    for item in items:
        assert set(item) <= set(children), f"{link_id}: unknown row fields {set(item) - set(children)}"
        out.append([{"question_id": children[k]["id"], "values": _entries(children[k], v)} for k, v in item.items()])
    return {"values": [], "sub_results": out}


def template(slug, name, answers, optional=None, groups=None, org=NEUROSURGERY_ORG):
    """`optional` link_ids are filled only if the question exists (another agent may be adding them).
    `groups` maps a repeating group's link_id to its rows (see `_group_rows`)."""
    qs = QUESTIONS[slug]
    rows = [{"question_id": qs[k]["id"], "answer": _group_rows(slug, k, v), "meta": {}} for k, v in (groups or {}).items()]
    for link_id, value in {**answers, **{k: v for k, v in (optional or {}).items() if k in qs}}.items():
        assert link_id in qs, f"{slug}: unknown or non-template question {link_id}"
        rows.append({"question_id": qs[link_id]["id"], "answer": {"values": _entries(qs[link_id], value)}, "meta": {}})
    return {"slug": slug, "name": f"{name} (draft)", "description": DRAFT_DESC, "answers": rows, "org": org}


def build():
    t = []
    # ---- 1. Spina bifida (myelomeningocele) ----
    n = "Spina bifida (myelomeningocele)"
    t += [
        template(ADM, f"{n} - infant admission", {
            "presenting_complaint": "Infant with a midline lumbosacral swelling since birth.",
            "seizures": False, "vomiting": False, "visual_disturbance": False, "trauma": False,
            "weakness": True,
            "hpi": ("Neural tube defect noted at birth: lumbosacral myelomeningocele. Lesion level and sac status "
                    "(intact / ruptured, CSF leak): to be examined and recorded. Lower-limb movement, sensation, anal tone, "
                    "bladder dribbling and head circumference to be assessed. Antenatal folate and scan history: ask. "
                    "Screen for associated hydrocephalus (bulging fontanelle, sutural splaying, sunset sign) and Chiari II."),
            "plan": ("Keep prone or lateral, sac covered with sterile saline-moistened non-adherent dressing. Avoid pressure on the sac. "
                     "Cranial ultrasound / MRI brain and spine. Urology and orthopaedic assessment. "
                     "Plan early myelomeningocele repair (ideally within 48-72 hours); monitor head circumference daily."),
        }, {"weakness_detail": "Lower-limb power and sensation below the lesion level to be examined and recorded."}),
        template(OP, f"{n} - repair", {
            "preop_dx": "Lumbosacral myelomeningocele",
            "anaesthesia_type": "General", "position": "Prone",
            "approach": "Elliptical incision around the neural placode, kept clear of the placode margin.",
            "findings": "Open neural placode with arachnoid and dura laterally; CSF leak [present / absent].",
            "details": ("Neural placode circumferentially dissected at the placode-skin junction and freed from the "
                        "surrounding tissue with preservation of nerve roots; placode tubularised with fine absorbable "
                        "suture (pia to pia). Dura dissected laterally from the fascia and closed in a watertight fashion "
                        "over the placode. Lumbodorsal fascial flaps raised and closed in the midline. Skin closed with "
                        "relaxing incisions as needed."),
            "haemostasis": "Meticulous haemostasis secured.",
            "drain": False,
            "closure": "Layered closure: dura, lumbodorsal fascia, subcutaneous tissue and skin.",
            "specimen": False, "complications": "None",
            "postop_instructions": ("Nurse prone or lateral, avoid pressure on the wound. Daily head circumference and "
                                    "fontanelle check. Monitor for CSF leak, wound breakdown and hydrocephalus. Keep "
                                    "wound dry; monitor bladder."),
        }),
        template(POST, f"{n} - post-op", {
            "wound": "Clean and dry", "csf_leak": False, "fever": False, "seizures": False,
            "plan": ("Prone or lateral positioning, avoid pressure on the wound. Daily head circumference and fontanelle "
                     "tension; cranial ultrasound if increasing. Monitor wound for CSF leak or breakdown. "
                     "Bladder care: clean intermittent catheterisation / residual assessment as advised by urology."),
        }),
        template(DC, f"{n} - discharge", {
            "course": ("Underwent myelomeningocele repair. Post-operative course [uneventful]; wound healed [or: healing]. "
                       "Head circumference monitored; hydrocephalus [absent / treated with shunt]."),
            "condition": "Improved",
            "advice": ("Wound care: keep the wound clean and dry; no ointments. Avoid pressure on the wound; nurse prone or "
                       "on the side. Hydrocephalus signs: bulging fontanelle, rapidly increasing head size, vomiting, "
                       "irritability or sleepiness, downward-gaze (sunset sign) - return immediately. Bladder care: "
                       "as taught by the urology team (intermittent catheterisation); watch for fever or foul urine. "
                       "Foot and skin care for insensate areas. Follow up with neurosurgery, urology and orthopaedics; "
                       "head circumference check at each visit."),
        }),
    ]
    # ---- 2. Hydrocephalus ----
    n = "Hydrocephalus"
    t += [
        template(ADM, f"{n} - admission", {
            "presenting_complaint": "Features of raised intracranial pressure with suspected hydrocephalus.",
            "headache": True, "vomiting": True, "visual_disturbance": True, "seizures": False, "weakness": False, "trauma": False,
            "hpi": ("Progressive headache (worse on waking), vomiting, blurring of vision, drowsiness / irritability. "
                    "Infants: increasing head size, bulging fontanelle, sunset sign. Look for cause: congenital, post-infective, "
                    "post-haemorrhagic, tumour. Examine for papilloedema, 6th nerve palsy, gait disturbance and urinary "
                    "incontinence (NPH)."),
            "plan": ("MRI/CT brain to confirm ventriculomegaly and identify cause. Pre-operative workup and anaesthetic "
                     "evaluation. Plan CSF diversion: ventriculoperitoneal shunt or endoscopic third ventriculostomy "
                     "as suited. Neuro observations."),
        }, {"headache_detail": "Diffuse, worse in the morning, associated with vomiting.",
            "vomiting_detail": "Early-morning, projectile; relieved after vomiting.",
            "visual_disturbance_detail": "Blurring / diplopia; fundoscopy for papilloedema."}),
        template(OP, f"{n} - VP shunt", {
            "preop_dx": "Hydrocephalus",
            "anaesthesia_type": "General", "position": "Supine",
            "approach": ("Head turned to the left with a shoulder roll. Right Kocher's point (or parieto-occipital point) "
                         "burr hole with a curved scalp incision; separate right upper abdominal (paramedian) mini-laparotomy "
                         "incision; subcutaneous tunnel between the two."),
            "findings": "Dura tense and non-pulsatile. CSF under raised pressure; character [clear / xanthochromic / turbid].",
            "details": ("Ventricular catheter passed through the burr hole into the frontal horn of the right lateral "
                        "ventricle with free flow of CSF. Valve connected and primed; tunnelled to the abdomen with a "
                        "shunt passer. Peritoneal catheter placed into the peritoneal cavity through a mini-laparotomy "
                        "with free CSF flow confirmed."),
            "implants": "VP shunt: valve type [programmable / fixed pressure], setting [__], manufacturer / lot [__].",
            "haemostasis": "Meticulous haemostasis secured.",
            "drain": False,
            "closure": "Closed in layers: galea and skin at the cranial site, peritoneum, fascia and skin at the abdomen.",
            "specimen": True, "specimen_details": "CSF sample sent for cell count, protein, glucose and culture.",
            "complications": "None",
            "postop_instructions": ("Head-end elevation as ordered; nurse with the shunt side up. Neuro observations, "
                                    "wound check, abdominal distension and vomiting watch. Post-operative CT head and shunt "
                                    "series as indicated."),
        }),
        template(OP, f"{n} - ETV", {
            "preop_dx": "Obstructive hydrocephalus",
            "anaesthesia_type": "General", "position": "Supine",
            "approach": "Right frontal burr hole at or just anterior to the coronal suture, about 3 cm from the midline.",
            "findings": ("Ventricles dilated; floor of the third ventricle thin and bluish with visible basilar artery "
                         "pulsations [confirm]."),
            "details": ("Rigid / flexible neuroendoscope passed through the foramen of Monro. Floor of the third "
                        "ventricle perforated anterior to the mammillary bodies and dilated with a balloon catheter. "
                        "Prepontine cistern visualised; stoma patent with CSF flow."),
            "haemostasis": "Meticulous haemostasis secured.",
            "drain": False,
            "closure": "Closed in layers; burr hole sealed.",
            "specimen": False, "complications": "None",
            "postop_instructions": ("Neuro observations; watch for CSF leak, fever and recurrent symptoms. "
                                    "Post-operative MRI / flow study as indicated."),
        }),
        template(POST, f"{n} - post-op", {
            "wound": "Clean and dry", "csf_leak": False, "fever": False, "seizures": False,
            "plan": ("Neuro observations; head-end elevation as ordered. Watch for abdominal pain, distension, vomiting and "
                     "wound problems. Post-operative CT head to confirm catheter position and ventricular size."),
        }),
        template(DC, f"{n} - discharge", {
            "course": ("Underwent ventriculoperitoneal shunt insertion [or ETV]. Post-operative course [uneventful]; "
                       "symptoms improved; wounds healing."),
            "condition": "Improved",
            "advice": ("Shunt malfunction signs: headache, repeated vomiting, drowsiness, irritability, bulging fontanelle, "
                       "swelling or redness along the shunt track, seizure, blurred vision - report immediately. "
                       "Shunt infection signs: fever, redness or discharge at the wound, abdominal pain or distension - "
                       "report immediately. Keep wounds clean and dry. Carry the shunt card. Follow up with neurosurgery "
                       "and ophthalmology."),
        }),
    ]
    # ---- 3. Benign tumour (convexity meningioma) ----
    n = "Convexity meningioma"
    t += [
        template(ADM, f"{n} - admission", {
            "presenting_complaint": "Headache / seizures with an extra-axial convexity lesion on imaging.",
            "headache": True, "seizures": True, "seizure_type": "Focal", "vomiting": False, "weakness": False,
            "visual_disturbance": False, "trauma": False,
            "hpi": ("Gradual headache and/or focal seizures. MRI brain with contrast: dural-based extra-axial enhancing mass "
                    "with dural tail, probable meningioma. Assess for focal deficits and raised ICP features."),
            "plan": ("Plan craniotomy and excision with Simpson grade intent. Pre-operative MRI with contrast; "
                     "antiepileptic cover as appropriate; baseline blood investigations, anaesthetic assessment and "
                     "consent."),
        }),
        template(OP, f"{n} - craniotomy and excision", {
            "preop_dx": "Convexity meningioma",
            "anaesthesia_type": "General", "position": "Supine",
            "approach": ("Head fixed in a pin-head holder, positioned for the lesion. Scalp incision over the lesion, "
                         "craniotomy centred on the tumour with a margin around the dural attachment."),
            "findings": ("Dural-based, firm, vascular tumour with a plane to the brain. Dura infiltration [present / absent]; "
                         "bone involvement [present / absent]."),
            "details": ("Dural attachment devascularised first. Tumour debulked internally and the capsule dissected from "
                        "the cortex along the arachnoid plane. Involved dura excised and the bone flap checked. "
                        "Extent of resection (Simpson grade): [__]. Dural defect repaired with pericranium / artificial "
                        "dural graft."),
            "implants": "Dural substitute [type]; titanium plates and screws for the bone flap.",
            "haemostasis": "Meticulous haemostasis secured.",
            "drain": True, "drain_details": "Subgaleal drain [to be recorded].",
            "closure": "Bone flap replaced and fixed with plates and screws. Closed in layers.",
            "specimen": True, "specimen_details": "Tumour tissue sent for histopathology (WHO grade).",
            "complications": "None",
            "postop_instructions": ("Neuro observations hourly initially. Head-end elevation 30 degrees. "
                                    "Antiepileptic prophylaxis per plan. Post-operative CT / MRI as per protocol."),
        }),
        template(POST, f"{n} - post-op", {
            "wound": "Clean and dry", "csf_leak": False, "fever": False, "seizures": False,
            "plan": ("Neuro observations; mobilise as tolerated. Antiepileptic cover per plan. Review histopathology "
                     "and post-operative imaging. Drain removal as per output."),
        }),
        template(DC, f"{n} - discharge", {
            "course": ("Underwent craniotomy and excision of a convexity meningioma. Post-operative course [uneventful]; "
                       "wound healing well. Histopathology [to be recorded]."),
            "condition": "Improved",
            "advice": ("Seizure prophylaxis advice: take antiepileptics regularly and do not stop without review. "
                       "No driving, swimming or working at heights until cleared. Keep the wound clean and dry; suture "
                       "removal on [day 10-14]. Imaging follow-up: MRI brain with contrast at 3-6 months, then as advised. "
                       "Return immediately for fever, wound discharge, severe headache, repeated vomiting, seizure, "
                       "drowsiness or new weakness."),
        }),
    ]
    # ---- 4. Malignant glioma (high grade) ----
    n = "High-grade glioma"
    t += [
        template(ADM, f"{n} - admission", {
            "presenting_complaint": "Progressive headache with focal neurological deficit / seizures; enhancing intracranial lesion.",
            "headache": True, "seizures": True, "seizure_type": "Focal", "vomiting": False, "weakness": True,
            "visual_disturbance": False, "trauma": False,
            "hpi": ("Rapid progression over weeks: headache, focal deficit (weakness, speech or visual field disturbance, "
                    "personality change) and/or seizures. MRI brain with contrast: ring-enhancing infiltrative lesion "
                    "with perilesional oedema and mass effect, suspected high-grade glioma."),
            "plan": ("Dexamethasone for oedema per consultant, gastro-protection; antiepileptic cover as appropriate. "
                     "MRI with perfusion / spectroscopy and tractography as planned; consider neuronavigation. "
                     "Plan craniotomy and maximal safe resection. Counsel regarding diagnosis, prognosis and "
                     "post-operative oncology treatment."),
        }, {"weakness_detail": "Focal deficit to be examined and recorded."}),
        template(OP, f"{n} - craniotomy and maximal safe resection", {
            "preop_dx": "High-grade glioma",
            "anaesthesia_type": "General", "position": "Supine",
            "approach": ("Head in a pin-head holder, positioned for the lesion; neuronavigation registered. "
                         "Scalp incision and craniotomy over the lesion."),
            "findings": "Infiltrative tumour with variable vascularity and necrosis [confirm]; margins indistinct.",
            "details": ("Neuronavigation used to localise the lesion; adjuncts [5-ALA fluorescence / intra-operative "
                        "ultrasound / neuromonitoring / awake mapping] as used. Maximal safe resection achieved, "
                        "preserving eloquent cortex and white-matter tracts. Extent of resection: [gross total / subtotal]. "
                        "Cavity irrigated and lined with haemostatic agent."),
            "haemostasis": "Meticulous haemostasis secured.",
            "drain": False,
            "closure": "Dura closed, bone flap replaced and fixed, closed in layers.",
            "specimen": True,
            "specimen_details": "Tumour tissue sent for histopathology with IDH / MGMT / molecular studies.",
            "complications": "None",
            "postop_instructions": ("Neuro observations hourly initially. Head-end elevation. Early post-operative MRI "
                                    "within 48-72 hours to assess extent of resection. Steroid and antiepileptic plan "
                                    "per consultant."),
        }),
        template(POST, f"{n} - post-op", {
            "wound": "Clean and dry", "csf_leak": False, "fever": False, "seizures": False,
            "plan": ("Neuro observations. Early post-operative MRI to assess extent of resection. Steroid taper "
                     "to be planned per consultant (plan only; doses are prescribed in the HMIS). "
                     "Antiepileptic cover per plan. Await histopathology and molecular results; refer to oncology."),
        }),
        template(DC, f"{n} - discharge", {
            "course": ("Underwent craniotomy and maximal safe resection of a high-grade glioma. Post-operative course "
                       "[uneventful]; wound healing. Histopathology and molecular results [to be recorded]."),
            "condition": "Improved",
            "advice": ("Referred to oncology for radiotherapy and chemotherapy; attend the appointment. "
                       "Seizure precautions: take antiepileptics regularly; no driving, swimming or working at heights. "
                       "Steroid taper advice: follow the written taper schedule; do not stop abruptly; report new weakness, "
                       "drowsiness or headache during the taper. Keep the wound clean and dry; suture removal on "
                       "[day 10-14]. Return immediately for seizure, severe headache, repeated vomiting, drowsiness, "
                       "new weakness, speech or vision change, fever or wound discharge."),
        }),
    ]
    # ---- 5. Standard item packages (repeating "Items used" rows) ----
    def item(name, implanted=None):
        return {"item_name": name, "item_qty": 1, **({} if implanted is None else {"item_implanted": implanted})}

    t += [
        template(OP, "VP shunt \u2013 standard items", {}, groups={"items_used": [
            item("Programmable VP shunt system", True),
            item("Ventricular catheter", True),
            item("Peritoneal catheter", True),
            item("Shunt passer", False),
            item("Burr-hole cover", True),
        ]}),
        template(EYE_CATARACT, "Phaco \u2013 standard items", {}, groups={"items_used": [
            item("Foldable hydrophobic acrylic IOL (power to be filled)", True),
            item("Dispersive OVD"),
            item("Cohesive OVD"),
            item("Trypan blue"),
            item("Intracameral antibiotic"),
        ]}, org=EYE_ORG),
    ]
    return t


def api(base, token, method, path, body=None):
    import urllib.error
    import urllib.request
    req = urllib.request.Request(
        base.rstrip("/") + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:  # noqa: S310 - local CARE API
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def load(args, tmpl, existing):
    body = {"name": tmpl["name"], "description": tmpl["description"], "users": [],
            "facility_organizations": [tmpl["org"]],
            "template_data": {"questionnaire": tmpl["answers"]}}
    found = [r for r in existing.get(tmpl["slug"], []) if r["name"] == tmpl["name"]]
    if found:
        status, out = api(args.api, args.token, "PUT", f"/api/v1/questionnaire_response_template/{found[0]['id']}/", body)
        verb = "updated"
    else:
        status, out = api(args.api, args.token, "POST", "/api/v1/questionnaire_response_template/",
                          {**body, "facility": FACILITY, "questionnaire": tmpl["slug"]})
        verb = "created"
    ok = status in (200, 201)
    print(f"{'OK ' if ok else 'ERR'} {status} {verb if ok else ''} {tmpl['slug']} / {tmpl['name']} ({len(tmpl['answers'])} answers)"
          + ("" if ok else f"\n    {json.dumps(out)[:800]}"))
    return ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--load", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--api", default="http://127.0.0.1:9000")
    p.add_argument("--token")
    args = p.parse_args()
    templates = build()
    if args.dry_run or not args.load:
        for t in templates:
            print(f"{t['slug']:20} {len(t['answers']):3} answers  {t['name']}")
        return
    existing = {}
    for slug in {t["slug"] for t in templates}:
        _, out = api(args.api, args.token, "GET",
                     "/api/v1/questionnaire_response_template/?" + urllib.parse.urlencode(
                         {"questionnaire": slug, "key_filter": "questionnaire", "facility": FACILITY, "limit": 100}))
        existing[slug] = out.get("results", [])
    sys.exit(0 if all([load(args, t, existing) for t in templates]) else 1)


if __name__ == "__main__":
    main()
