"""Institute-wide cross-consultation forms for CARE's Referral flow, plus the reusable on-call block.

Subject type is "referral" (the only type Referral accepts). No "owner" key, so both load facility-wide.
Imported by questionnaires.py. The Referral flow stores answers but does not turn structured questions
into clinical records, so the impression is text; the primary team prescribes, so medication advice is text.
"""

from questionnaires import _q, choice, group, snippets, with_details
from questionnaires_neurosurgery import GRID2, when


def on_call_block(s):
    """Group recording on-call capacity. Used in the consult reply and in IPD / post-op notes.

    s: slug of the questionnaire it goes into (ids are uuid5(slug:link_id), so link_ids can repeat
    across slugs). Never rename these link_ids once loaded; reloads update in place by id.
    """
    on = lambda lid, text, qtype="string", **kw: _q(  # noqa: E731
        s, lid, text, qtype, enable_when=when("on_call_seen", True), **kw)
    return group(s, "on_call", "On-call details", [
        _q(s, "on_call_seen", "Seen while on call?", "boolean"),
        on("on_call_role", "On-call role", "choice",
           answer_option=[{"value": v} for v in ("JR on call", "SR on call", "Consultant on call")]),
        on("on_call_consultant", "Consultant informed (name)"),
    ], styling_metadata=GRID2)


def consult_request():
    s = "inst-cross-consult-request"
    return {
        "slug": s,
        "title": "Cross-consultation request",
        "description": "Request for an opinion from another department on an admitted or OPD patient.",
        "subject_type": "referral",
        "questions": [
            choice(s, "urgency", "Urgency", ["Routine", "Urgent (within 24 hours)", "Emergency (now)"],
                   required=True),
            _q(s, "reason", "Reason for consultation or question for the consultant", "text", required=True),
            _q(s, "history_findings", "Relevant history and findings", "text"),
            _q(s, "medications", "Current medications (summary)", "text"),
            _q(s, "specific_question", "Specific question", "text"),
            group(s, "requester", "Requesting doctor", [
                _q(s, "designation", "Designation", "string"),
                _q(s, "unit", "Unit or department", "string"),
                _q(s, "contact", "Contact number or extension", "string"),
            ], styling_metadata=GRID2),
        ],
    }


def consult_reply():
    s = "inst-cross-consult-reply"
    return {
        "slug": s,
        "title": "Cross-consultation reply",
        "description": "Consultant's opinion on a cross-consultation, including on-call capacity.",
        "subject_type": "referral",
        "questions": [
            _q(s, "seen_at", "Date and time seen", "dateTime", required=True),
            on_call_block(s),
            _q(s, "history_exam", "History and examination", "text"),
            _q(s, "impression", "Impression or provisional diagnosis", "text"),
            _q(s, "recommendations", "Recommendations", "text",
               templates=snippets(
                   ("Review after investigations", "Advised the investigations below. Will review once reports are available."),
                   ("Continue current management", "Continue current management. No change advised from our side."),
                   ("Transfer of care", "Patient accepted under our care. Please arrange transfer."))),
            _q(s, "investigations", "Investigations advised", "text"),
            _q(s, "medication_advice", "Medication advice (the primary team prescribes)", "text"),
            choice(s, "follow_up", "Follow-up", ["Will review", "SOS (call if needed)",
                                                 "Transfer of care accepted", "Signed off"], required=True),
            group(s, "supervision", "Supervision", [
                _q(s, "replier_is_resident", "Replying doctor is a resident", "boolean"),
                _q(s, "consultant_informed", "Consultant informed", "boolean",
                   enable_when=when("replier_is_resident", True)),
                _q(s, "consultant_name", "Consultant's name", "string",
                   enable_when=when("replier_is_resident", True)),
            ], styling_metadata=GRID2),
        ],
    }


ALL = [consult_request, consult_reply]
