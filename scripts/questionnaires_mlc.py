"""Institute-wide medico-legal case (MLC) registration form, following Indian MLC-register practice.

No "owner" key, so it loads facility-wide. Imported by questionnaires.py. Labels are our own wording.
The examining doctor is the signed-in user who saves the form, so no name field is captured.
"""

from questionnaires import _q, choice, group
from questionnaires_neurosurgery import GRID2, when


def display(s, link_id, text):
    return _q(s, link_id, text, "display")


def mlc_registration():
    s = "inst-mlc-registration"
    done = lambda lid, text, qtype="string", **kw: _q(  # noqa: E731
        s, lid, text, qtype, enable_when=when("police_intimated", True), **kw)
    return {
        "slug": s,
        "title": "Medico-legal case registration",
        "description": "MLC registration, police intimation, injury list, evidence and medical opinion.",
        "subject_type": "encounter",
        "questions": [
            display(s, "signature_note",
                    "The examining doctor is the signer. Sign by step-up SSO; the record is locked after signing."),
            _q(s, "mlc_number", "MLC number", "string", required=True),
            _q(s, "registered_at", "Date and time of registration", "dateTime", required=True),
            choice(s, "category", "Category of case", [
                "Road traffic accident", "Assault", "Burns", "Poisoning", "Fall from height",
                "Sexual offence", "Firearm injury", "Suicide attempt", "Dog or animal bite",
                "Industrial or occupational", "Brought dead", "Unknown injury", "Other"]),
            _q(s, "police_intimated", "Police intimation done", "boolean"),
            done("intimation_at", "Date and time of intimation", "dateTime"),
            done("police_station", "Police station"),
            choice(s, "consent", "Consent for examination", ["Yes", "No", "Not obtainable"]),
            _q(s, "alleged_history", "Alleged history in the informant's words", "text", required=True),
            group(s, "injuries", "Injury", [
                choice(s, "injury_type", "Type", ["Abrasion", "Contusion", "Laceration", "Incised wound",
                                                  "Stab wound", "Firearm wound", "Burn",
                                                  "Fracture (clinical)", "Other"]),
                _q(s, "injury_site", "Site and size", "string"),
                choice(s, "injury_grade", "Simple, grievous or opinion reserved",
                       ["Simple", "Grievous", "Opinion reserved"]),
            ], repeats=True, styling_metadata=GRID2),
            choice(s, "samples", "Samples preserved", ["Blood", "Urine", "Gastric lavage", "Clothes",
                                                      "Swabs", "Other"], repeats=True),
            choice(s, "nature_of_injuries", "Nature of injuries", [
                "Simple", "Grievous", "Dangerous to life", "Opinion reserved pending investigation"]),
            _q(s, "other_details", "Other details (brought by, handover of samples, remarks)", "text"),
        ],
    }


ALL = [mlc_registration]
