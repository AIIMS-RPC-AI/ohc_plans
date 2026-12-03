"""Institute-wide care level / precautions and implant record forms.

No "owner" key, so they load facility-wide. Imported by questionnaires.py. Labels are our own wording.
"""

from questionnaires import _q, choice, group, structured, with_details
from questionnaires_neurosurgery import GRID2, when

LIFE_SUPPORT = ["Invasive ventilation", "NIV", "HFNC", "Inotropes/vasopressors", "ECMO", "CRRT"]


def display(s, link_id, text):
    return _q(s, link_id, text, "display")


def care_level_precautions():
    s = "inst-care-level-precautions"
    iso = lambda lid, text, qtype="string", **kw: _q(  # noqa: E731
        s, lid, text, qtype, enable_when=when("isolation_required", True), **kw)
    return {
        "slug": s,
        "title": "Care level & precautions",
        "description": "Current care level, isolation, life support and limitation-of-treatment decisions.",
        "subject_type": "encounter",
        "questions": [
            display(s, "tag_note", "Update the encounter tags to match this form."),
            choice(s, "care_level", "Care level", ["Ward", "Monitoring", "HDU", "ICU"], required=True),
            _q(s, "care_level_start", "Care level start time", "dateTime"),
            _q(s, "isolation_required", "Isolation required", "boolean"),
            iso("isolation_type", "Type of isolation", "choice",
                answer_option=[{"value": v} for v in ["Airborne", "Droplet", "Contact", "Protective"]],
                repeats=True),
            iso("organism", "Organism"),
            iso("isolation_start", "Isolation start time", "dateTime"),
            choice(s, "life_support", "Life support in use", LIFE_SUPPORT, repeats=True),
            *with_details(s, _q(s, "lot_decision", "Limitation of treatment or DNR decision in place", "boolean"),
                          [True], label="Decision", qtype="text"),
            _q(s, "other_details", "Other details (organism status, isolation reason and end, life-support times, who decided, family discussion)", "text"),
        ],
    }


def implant_record():
    s = "inst-implant-record"
    return {
        "slug": s,
        "title": "Implant record",
        "description": "Implanted devices: identity, site, MRI safety status and explant status.",
        "subject_type": "encounter",
        "questions": [
            display(s, "tag_note", "Add the matching patient alert tag (e.g. MRI conditional implant)."),
            structured(s, "sticker_photos", "Implant sticker photos", "files"),
            group(s, "implants", "Implant", [
                choice(s, "implant_type", "Type", [
                    "Pacemaker", "ICD", "CRT", "Coronary stent", "Heart valve", "IOL", "Joint prosthesis",
                    "Spinal implant", "VP shunt", "Cochlear implant", "DBS", "Breast implant", "Mesh",
                    "Plates/screws/nails", "Dental implant", "Other"], required=True),
                _q(s, "manufacturer", "Manufacturer and model", "string"),
                _q(s, "serial_number", "Serial or lot number", "string"),
                _q(s, "site", "Site and side", "string"),
                _q(s, "implanted_on", "Date implanted", "date"),
                choice(s, "mri_status", "MRI status", ["MR safe", "MR conditional", "MR unsafe", "Unknown"]),
                choice(s, "implant_status", "Status", ["In situ", "Explanted"]),
            ], repeats=True, styling_metadata=GRID2),
        ],
    }


ALL = [care_level_precautions, implant_record]
