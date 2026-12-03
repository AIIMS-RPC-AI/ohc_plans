"""Eye department operation-note questionnaires (owner "eye"). Imported by questionnaires.py."""

from questionnaires import LOINC, _q, choice, group, with_details
from questionnaires_neurosurgery import items_used_group

GRID2 = {"containerClasses": "grid sm:grid-cols-2"}


def eye_cataract_surgery_note():
    s = "eye-cataract-surgery-note"
    complications = ["None", "Posterior capsule rupture", "Vitreous loss", "Zonular dialysis",
                     "Dropped nucleus/fragment", "Iris prolapse/trauma", "Descemet detachment",
                     "Suprachoroidal haemorrhage", "Wound burn", "Other"]
    return {
        "slug": s, "owner": "eye",
        "title": "Cataract surgery operation note",
        "description": "Cataract operation note: eye, anaesthesia, procedure, steps, items used (IOL etc.), complications and post-op advice.",
        "subject_type": "encounter",
        "questions": [
            choice(s, "eye", "Eye", ["Right", "Left"], required=True),
            group(s, "team", "Team", [
                _q(s, "surgeon", "Surgeon", "string", required=True),
                _q(s, "assistant", "Assistant", "string"),
                _q(s, "duration_min", "Duration (minutes)", "integer"),
            ], styling_metadata=GRID2),
            choice(s, "anaesthesia", "Anaesthesia", ["Topical", "Intracameral", "Peribulbar", "Retrobulbar", "Sub-Tenon",
                                                     "General"], repeats=True),
            choice(s, "procedure", "Procedure", [
                "Phacoemulsification", "Manual SICS", "ECCE", "Femtosecond laser-assisted", "ICCE",
                "Lens aspiration (paediatric)"], repeats=True, required=True),
            _q(s, "incision", "Incision (site, size, side ports)", "string"),
            choice(s, "steps_used", "Steps", ["Trypan blue", "Hydrodissection", "Iris hooks or ring",
                                              "Capsular tension ring", "Anterior vitrectomy"], repeats=True),
            *items_used_group(s),
            *with_details(s, choice(s, "complications", "Intraoperative complications", complications, repeats=True,
                                    required=True),
                          [c for c in complications if c != "None"], label="Intraoperative complications", qtype="text"),
            choice(s, "iop_end", "IOP at end of surgery", ["Normal", "Soft", "High"]),
            _q(s, "postop_medication", "Post-operative medication advice", "text"),
        ],
    }


VA_GROUP = "vg_eye_va_fe.distance_va"
VA_NOTATIONS = ["Snellen (m)", "Snellen (ft)", "Decimal", "logMAR", "ETDRS letters", "CF", "HM", "PL", "NPL", "Not tested"]
VA_ROWS = [("unaided", "Unaided"), ("pinhole", "Pinhole"), ("habitual", "With glasses (habitual)"), ("bcva", "Best corrected")]
# LOINC "Visual acuity log MAR Eye - right/left", verified on the NLM Clinical Tables LOINC search
# (https://clinicaltables.nlm.nih.gov/api/loinc_items/v3/search?terms=6616-7 and ?terms=6617-5);
# loinc.org itself refused automated fetches (403). The names do not say "distance" or "corrected",
# so only the best-corrected child carries the code.
VA_LOINC = {"od": ("6616-7", "Visual acuity log MAR Eye - right"), "os": ("6617-5", "Visual acuity log MAR Eye - left")}


def eye_visual_acuity():
    """Paired OD/OS distance acuity: the vg_eye_va_fe registered group and its flattened children.

    Children mirror the plugin's schema (vg_eye_va_fe/src/va/schema.ts) under the group's
    `<group link_id>__` prefix, so readback and print work with the plugin disabled.
    """
    s = "eye-visual-acuity"
    g = "distance_va"

    def child(key, text, qtype, **extra):
        return _q(s, f"{g}__{key}", text, qtype, **extra)

    kids = [child("va_chart_distance", "Chart distance", "choice",
                  answer_option=[{"value": v} for v in ["6 m", "4 m", "3 m"]])]
    for eye in ("od", "os"):
        for row, label in VA_ROWS:
            base = f"va_{eye}_{row}"
            who = f"{eye.upper()} {label.lower()}"
            code = None
            if row == "bcva":
                loinc, display = VA_LOINC[eye]
                code = {"code": {"system": LOINC, "code": loinc, "display": display}, "is_observation": True}
            kids += [
                child(f"{base}_notation", f"{who} notation", "choice", answer_option=[{"value": n} for n in VA_NOTATIONS]),
                child(f"{base}_value", f"{who} value", "string"),
                child(f"{base}_logmar", f"{who} logMAR", "decimal", **(code or {})),
            ]
    kids += [child("va_who_category", "WHO category (better eye BCVA)", "string"),
             child("va_flags", "Advisory flags", "string")]
    return {
        "slug": s, "owner": "eye",
        "title": "Visual acuity (distance, OD / OS)",
        "description": "Distance visual acuity per eye and correction. Each value is kept as written (Snellen, ETDRS, logMAR, CF/HM/PL/NPL) with a normalised logMAR beside it.",
        "subject_type": "encounter",
        "questions": [_q(s, g, "Distance visual acuity", "group", structured_type=VA_GROUP, questions=kids,
                         styling_metadata={"rows": ["unaided", "pinhole", "bcva"]})],
    }


ALL = [eye_cataract_surgery_note, eye_visual_acuity]
