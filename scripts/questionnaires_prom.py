"""Patient-reported outcome measures (PROMs) filled in clinic on a tablet under staff login.

Facility-wide (no "owner" key), slug `prom-<name>`. Imported by questionnaires.py. Only instruments whose
owner states they may be reproduced and used without fee, licence or permission are here; the licence URL
and summary for each is in plans/care-contribution-plan.md section 6.4. Item text and option scores are
verbatim from the owner's published form, so do not "tidy" wording: a PROM is only valid as published.
Scores are computed by the client from `formula`; the API caller must send the total itself. link_ids are
referenced by formulas, so they use only letters, digits and `_`. Never rename a link_id once loaded.
"""

from questionnaires import LOINC, _q, choice, group, scored, with_details


def prom_header(s):
    """Common header: who completed the form and in which language (staff-recorded, not scored)."""
    return group(s, "prom_header", "Administration", [
        choice(s, "prom_completed_by", "Completed by", [
            "Patient (self)",
            "Caregiver or proxy",
            "Staff read aloud and recorded the patient's answers",
        ], required=True),
        *with_details(s, choice(s, "prom_language", "Language administered", ["English", "Hindi", "Other"],
                                required=True), ["Other"], label="Language administered"),
    ])


def _stem(s, link_id, text):
    return _q(s, link_id, text, "display")


def _score(s, link_id, text, formula, qtype="integer", loinc=None, display=None):
    """Calculated read-only score. Observation (and the LOINC code CARE needs to store one) only when
    a verified LOINC code is given; the unit stays empty because CARE rejects UCUM {score}."""
    extra = {}
    if loinc:
        extra = {"code": {"system": LOINC, "code": loinc, "display": display}, "is_observation": True}
    return _q(s, link_id, text, qtype, read_only=True, formula=formula, **extra)


def _sum(prefix, ids):
    return "sum(" + ", ".join(f"{prefix}{i}" for i in ids) + ")"


FREQ_2WK = [(0, "Not at all"), (1, "Several days"), (2, "More than half the days"), (3, "Nearly every day")]
PHQ_STEM = "Over the last 2 weeks, how often have you been bothered by any of the following problems?"
PHQ_CREDIT = ("Developed by Drs. Robert L. Spitzer, Janet B.W. Williams, Kurt Kroenke and colleagues, with an "
              "educational grant from Pfizer Inc. No permission required to reproduce, translate, display or distribute.")


def phq2():
    s = "prom-phq-2"
    qs = [
        scored(s, "phq2_1", "Little interest or pleasure in doing things", FREQ_2WK),
        scored(s, "phq2_2", "Feeling down, depressed, or hopeless", FREQ_2WK),
    ]
    return {
        "slug": s,
        "title": "PHQ-2 (depression screen)",
        "description": "First two items of the PHQ-9 (PHQ instruction manual). Total 0-6; 3 or more is a positive "
                       "screen: complete the PHQ-9. " + PHQ_CREDIT,
        "subject_type": "encounter",
        "questions": [
            prom_header(s), _stem(s, "phq2_stem", PHQ_STEM), *qs,
            _score(s, "phq2_total", "PHQ-2 total score", _sum("phq2_", (1, 2)), loinc="55758-7",
                   display="Patient Health Questionnaire 2 item (PHQ-2) total score [Reported]"),
        ],
    }


def phq15():
    s = "prom-phq-15"
    opts = [(0, "Not bothered at all"), (1, "Bothered a little"), (2, "Bothered a lot")]
    items = [
        ("a", "Stomach pain"), ("b", "Back pain"),
        ("c", "Pain in your arms, legs, or joints (knees, hips, etc.)"),
        ("d", "Menstrual cramps or other problems with your periods"),
        ("e", "Headaches"), ("f", "Chest pain"), ("g", "Dizziness"), ("h", "Fainting spells"),
        ("i", "Feeling your heart pound or race"), ("j", "Shortness of breath"),
        ("k", "Pain or problems during sexual intercourse"),
        ("l", "Constipation, loose bowels, or diarrhea"), ("m", "Nausea, gas, or indigestion"),
        ("n", "Feeling tired or having low energy"), ("o", "Trouble sleeping"),
    ]
    qs = []
    for k, text in items:
        q = scored(s, f"phq15_{k}", text, opts)
        if k == "d":  # published as "WOMEN ONLY", so it cannot be required
            q["required"] = False
            q["description"] = "WOMEN ONLY"
        qs.append(q)
    return {
        "slug": s,
        "title": "PHQ-15 (somatic symptoms)",
        "description": "Total 0-30; 5, 10 and 15 are the cut-points for low, medium and high somatic symptom "
                       "severity. The total is not calculated here: item d is for women only and the formula "
                       "engine cannot score with an unanswered item, so score it by hand. " + PHQ_CREDIT,
        "subject_type": "encounter",
        "questions": [
            prom_header(s),
            _stem(s, "phq15_stem",
                  "During the past 4 weeks, how much have you been bothered by any of the following problems?"),
            *qs,
        ],
    }


def audit():
    s = "prom-audit"
    never_freq = ["Never", "Less than monthly", "Monthly", "Weekly", "Daily or almost daily"]
    no_yes = [(0, "No"), (2, "Yes, but not in the last year"), (4, "Yes, during the last year")]
    def q(i, text, opts):
        return scored(s, f"audit_{i}", text, opts if isinstance(opts[0], tuple) else list(enumerate(opts)))

    qs = [
        q(1, "How often do you have a drink containing alcohol?",
          ["Never", "Monthly or less", "2-4 times a month", "2-3 times a week", "4 or more times a week"]),
        q(2, "How many drinks containing alcohol do you have on a typical day when you are drinking?",
          ["1 or 2", "3 or 4", "5 or 6", "7 to 9", "10 or more"]),
        q(3, "How often do you have six or more drinks on one occasion?", never_freq),
        q(4, "How often during the last year have you found that you were not able to stop drinking once you had started?", never_freq),
        q(5, "How often during the last year have you failed to do what was normally expected of you because of drinking?", never_freq),
        q(6, "How often during the last year have you needed a first drink in the morning to get yourself going after a heavy drinking session?", never_freq),
        q(7, "How often during the last year have you had a feeling of guilt or remorse after drinking?", never_freq),
        q(8, "How often during the last year have you been unable to remember what happened the night before because of your drinking?", never_freq),
        q(9, "Have you or someone else been injured because of your drinking?", no_yes),
        q(10, "Has a relative, friend, doctor, or other health care worker been concerned about your drinking or suggested you cut down?", no_yes),
    ]
    return {
        "slug": s,
        "title": "AUDIT (alcohol use) with AUDIT-C",
        "description": "WHO Alcohol Use Disorders Identification Test, self-report version (2nd ed., 2001). Total 0-40; "
                       "8 or more indicates hazardous and harmful alcohol use. AUDIT-C is items 1-3 (0-12). "
                       "(c) World Health Organization 2001: may be freely reproduced and translated, not for sale or "
                       "commercial purposes.",
        "subject_type": "encounter",
        "questions": [
            prom_header(s),
            _stem(s, "audit_stem",
                  "PATIENT: Because alcohol use can affect your health and can interfere with certain medications and "
                  "treatments, it is important that we ask some questions about your use of alcohol. Your answers will "
                  "remain confidential so please be honest. Place an X in one box that best describes your answer to "
                  "each question."),
            *qs,
            _score(s, "audit_total", "AUDIT total score", _sum("audit_", range(1, 11)), loinc="75624-7",
                   display="Total score [AUDIT]"),
            _score(s, "audit_c_total", "AUDIT-C total score (items 1-3)", _sum("audit_", (1, 2, 3)), loinc="75626-2",
                   display="Total score [AUDIT-C]"),
        ],
    }


# RAND 36-Item Health Survey 1.0: (item, text, option labels). Option values are the printed precoded 1..n.
_AGREE = ["Definitely true", "Mostly true", "Don't know", "Mostly false", "Definitely false"]
_LIMIT = ["Yes, limited a lot", "Yes, limited a little", "No, not limited at all"]
_YN = ["Yes", "No"]
_TIME6 = ["All of the time", "Most of the time", "A good bit of the time", "Some of the time",
          "A little of the time", "None of the time"]
_R36 = [
    (1, "In general, would you say your health is:", ["Excellent", "Very good", "Good", "Fair", "Poor"]),
    (2, "Compared to one year ago, how would you rate your health in general now?",
     ["Much better now than one year ago", "Somewhat better now than one year ago", "About the same",
      "Somewhat worse now than one year ago", "Much worse now than one year ago"]),
    (3, "Vigorous activities, such as running, lifting heavy objects, participating in strenuous sports", _LIMIT),
    (4, "Moderate activities, such as moving a table, pushing a vacuum cleaner, bowling, or playing golf", _LIMIT),
    (5, "Lifting or carrying groceries", _LIMIT),
    (6, "Climbing several flights of stairs", _LIMIT),
    (7, "Climbing one flight of stairs", _LIMIT),
    (8, "Bending, kneeling, or stooping", _LIMIT),
    (9, "Walking more than a mile", _LIMIT),
    (10, "Walking several blocks", _LIMIT),
    (11, "Walking one block", _LIMIT),
    (12, "Bathing or dressing yourself", _LIMIT),
    (13, "Cut down the amount of time you spent on work or other activities", _YN),
    (14, "Accomplished less than you would like", _YN),
    (15, "Were limited in the kind of work or other activities", _YN),
    (16, "Had difficulty performing the work or other activities (for example, it took extra effort)", _YN),
    (17, "Cut down the amount of time you spent on work or other activities", _YN),
    (18, "Accomplished less than you would like", _YN),
    (19, "Didn't do work or other activities as carefully as usual", _YN),
    (20, "During the past 4 weeks, to what extent has your physical health or emotional problems interfered with "
         "your normal social activities with family, friends, neighbors, or groups?",
     ["Not at all", "Slightly", "Moderately", "Quite a bit", "Extremely"]),
    (21, "How much bodily pain have you had during the past 4 weeks?",
     ["None", "Very mild", "Mild", "Moderate", "Severe", "Very severe"]),
    (22, "During the past 4 weeks, how much did pain interfere with your normal work (including both work outside "
         "the home and housework)?", ["Not at all", "A little bit", "Moderately", "Quite a bit", "Extremely"]),
    (23, "Did you feel full of pep?", _TIME6),
    (24, "Have you been a very nervous person?", _TIME6),
    (25, "Have you felt so down in the dumps that nothing could cheer you up?", _TIME6),
    (26, "Have you felt calm and peaceful?", _TIME6),
    (27, "Did you have a lot of energy?", _TIME6),
    (28, "Have you felt downhearted and blue?", _TIME6),
    (29, "Did you feel worn out?", _TIME6),
    (30, "Have you been a happy person?", _TIME6),
    (31, "Did you feel tired?", _TIME6),
    (32, "During the past 4 weeks, how much of the time has your physical health or emotional problems interfered "
         "with your social activities (like visiting with friends, relatives, etc.)?",
     ["All of the time", "Most of the time", "Some of the time", "A little of the time", "None of the time"]),
    (33, "I seem to get sick a little easier than other people", _AGREE),
    (34, "I am as healthy as anybody I know", _AGREE),
    (35, "I expect my health to get worse", _AGREE),
    (36, "My health is excellent", _AGREE),
]
# Stems shown above the first item of each block, keyed by that item number.
_R36_STEMS = {
    3: "The following items are about activities you might do during a typical day. Does your health now limit you "
       "in these activities? If so, how much?",
    13: "During the past 4 weeks, have you had any of the following problems with your work or other regular daily "
        "activities as a result of your physical health?",
    17: "During the past 4 weeks, have you had any of the following problems with your work or other regular daily "
        "activities as a result of any emotional problems (such as feeling depressed or anxious)?",
    23: "These questions are about how you feel and how things have been with you during the past 4 weeks. For each "
        "question, please give the one answer that comes closest to the way you have been feeling. How much of the "
        "time during the past 4 weeks...",
    33: "How TRUE or FALSE is each of the following statements for you.",
}
# Per scale: items averaged after the owner's 0-100 recoding (RAND scoring Tables 1 and 2).
_R36_SCALES = [
    ("pf", "Physical functioning", range(3, 13)),
    ("rp", "Role limitations due to physical health", range(13, 17)),
    ("re", "Role limitations due to emotional problems", range(17, 20)),
    ("ef", "Energy/fatigue", (23, 27, 29, 31)),
    ("ew", "Emotional well-being", (24, 25, 26, 28, 30)),
    ("sf", "Social functioning", (20, 32)),
    ("pain", "Pain", (21, 22)),
    ("gh", "General health", (1, 33, 34, 35, 36)),
]
# Items printed so that a higher precoded value is a worse state: the owner recodes them in descending order.
_R36_DESC = {1, 2, 20, 21, 22, 23, 26, 27, 30, 34, 36}


def _r36_term(i, n):
    """(constant, coefficient) of the item's 0-100 recoded value as a linear function of its precoded value v."""
    step = 100 / (n - 1)
    return (100 + step, -step) if i in _R36_DESC else (-step, step)


def rand36():
    s = "prom-rand-36"
    n_opts = {i: len(o) for i, _, o in _R36}
    qs = []
    for i, text, labels in _R36:
        if i in _R36_STEMS:
            qs.append(_stem(s, f"rand36_stem_{i}", _R36_STEMS[i]))
        qs.append(scored(s, f"rand36_{i}", text, list(enumerate(labels, 1))))
    scores = []
    for key, name, ids in _R36_SCALES:
        const, terms = 0.0, []
        for i in ids:
            c, b = _r36_term(i, n_opts[i])
            const += c
            terms.append(f"{'- ' if b < 0 else '+ '}{abs(b):g} * rand36_{i}")
        body = f"{const:g} " + " ".join(terms)
        scores.append(_score(s, f"rand36_{key}", f"{name} (0-100)", f"round(({body}) / {len(list(ids))} * 10) / 10",
                             qtype="decimal"))
    return {
        "slug": s,
        "title": "RAND 36-Item Health Survey 1.0",
        "description": "Eight scales, 0-100, higher is better health. Scored by the owner's rules (items recoded to "
                       "0-100, then averaged), which differ from the licensed SF-36: cite as RAND 36-Item Health Survey "
                       "1.0. All items must be answered to score a scale. Item 2 (change in health) is not scored. "
                       "Developed at RAND as part of the Medical Outcomes Study.",
        "subject_type": "encounter",
        "questions": [prom_header(s), *qs, *scores],
    }



# IND-VFQ-33: item text, options and scoring from the field-testing paper, Gupta SK et al., Br J Ophthalmol
# 2005;89:621-7, Table 6 and Methods (https://pmc.ncbi.nlm.nih.gov/articles/PMC1772618/). Used with the
# authors' permission (AIIMS). Each subscale is a simple sum (1-4, general functioning 1-5); the paper says not to
# sum raw scores across subscales, so there is no total. Item 24 is printed "do you ashamed"; shown here as
# "are you ashamed" (corrected; owner's decision, 4 Dec 2026).
_IND_VFQ_4 = [(1, "Not at all"), (2, "A little"), (3, "Quite a bit"), (4, "A lot")]
_IND_VFQ_GF_OPTS = _IND_VFQ_4 + [(5, "Cannot do this because of my sight")]
_IND_VFQ_GF = [
    "climbing stairs?", "making out the bumps and holes in the road when walking?",
    "seeing if there are animals or vehicles when walking?", "finding your way in new places?",
    "going to social functions such as weddings?", "going out at night?", "finding your way indoors?",
    "seeing the steps of the bus when climbing in or out?", "recognising people from a distance?",
    "recognising the face of a person standing near you?", "locking or unlocking the door?",
    "doing your usual work either in the house or outside?", "doing your work up to your usual standard?",
    "searching for things at home?", "seeing outside in bright sunlight",
    "seeing when coming into the house after being in the sunlight?", "seeing differences in colours?",
    "making out differences in coins or notes?", "going to the toilet?",
    "seeing objects that may have fallen in the food?", "seeing the level in the container when pouring?",
]
_IND_VFQ_PS = [
    "feel frightened to go out at night?", "enjoy social functions less?",
    None,  # item 24, see note above
    "feel you have become a burden on others?", "feel frightened that you may lose your remaining vision?",
]
_IND_VFQ_VS = [
    "Do you have reduced vision?", "Are you dazzled in bright light?", "Is your vision blurred in sunlight?",
    "Does bright light hurt your eyes?", "Do you close your eyes because of light from vehicles?",
    "Does light seem like stars?", "Do you have blurred vision?",
]


def ind_vfq33():
    s = "prom-ind-vfq-33"
    gf = [scored(s, f"indvfq_{i}", f"Because of your vision how much problem do you have in {t}", _IND_VFQ_GF_OPTS)
          for i, t in enumerate(_IND_VFQ_GF, 1)]
    ps = [scored(s, f"indvfq_{i}", "Because of your eye problem are you ashamed that you can't see?" if t is None
                 else f"Because of your eye problem do you {t}", _IND_VFQ_4)
          for i, t in enumerate(_IND_VFQ_PS, 22)]
    vs = [scored(s, f"indvfq_{i}", t, _IND_VFQ_4) for i, t in enumerate(_IND_VFQ_VS, 27)]
    return {
        "slug": s,
        "title": "IND-VFQ-33 (Indian Vision Function Questionnaire)",
        "description": "Gupta SK et al., Br J Ophthalmol 2005;89:621-7. Interviewer-administered. Three subscale "
                       "sums; higher scores mean poorer vision-related quality of life: general functioning 21-105, "
                       "psychosocial impact 5-20, visual symptoms 7-28. Subscales are not added together. "
                       "Used with the authors' permission.",
        "subject_type": "encounter",
        "questions": [
            prom_header(s),
            group(s, "indvfq_gf", "General functioning", [
                _stem(s, "indvfq_gf_stem", "If you cannot do, or don't do this activity because of vision, or other "
                      "reasons, please tell me."), *gf]),
            group(s, "indvfq_ps", "Psychosocial impact", ps),
            group(s, "indvfq_vs", "Visual symptoms", [
                _stem(s, "indvfq_vs_stem", "In the next section, I am going to ask you to what extent do you have "
                      "the following eye problems."), *vs]),
            _score(s, "indvfq_gf_total", "General functioning score (21-105)", _sum("indvfq_", range(1, 22))),
            _score(s, "indvfq_ps_total", "Psychosocial impact score (5-20)", _sum("indvfq_", range(22, 27))),
            _score(s, "indvfq_vs_total", "Visual symptoms score (7-28)", _sum("indvfq_", range(27, 34))),
        ],
    }

ALL = [phq2, phq15, audit, rand36, ind_vfq33]
