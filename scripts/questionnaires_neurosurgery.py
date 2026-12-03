"""Neurosurgery clinical-note questionnaires, plus the institute-wide anaesthesia and recovery records.

ns-* specs carry "owner": "neurosurgery" (resolved from --org neurosurgery=<uuid>); gen-* specs have no
owner and stay facility-wide because every surgical department uses them. Imported by questionnaires.py.
Drugs given and orders are recorded in the HMIS, not here.
"""

from questionnaires import (_q, choice, group, obs, scored, snippets, structured, vitals,
                            past_history, with_details)

GRID2 = {"containerClasses": "grid sm:grid-cols-2"}
GRID4 = {"containerClasses": "grid sm:grid-cols-4"}
NA = ["Normal", "Abnormal"]
SIDES = [("r", "Right"), ("l", "Left")]


def when(question, answer, operator="equals"):
    return [{"question": question, "operator": operator, "answer": answer}]


def gcs_block(s, prefix=""):
    p = prefix
    return group(s, f"{p}gcs", "Glasgow Coma Scale", [
        scored(s, f"{p}gcs_eye", "Eye opening", [(4, "Spontaneous"), (3, "To sound"), (2, "To pressure"), (1, "None")]),
        scored(s, f"{p}gcs_verbal", "Verbal response", [(5, "Oriented"), (4, "Confused"), (3, "Words"), (2, "Sounds"), (1, "None")]),
        scored(s, f"{p}gcs_motor", "Motor response", [(6, "Obeys commands"), (5, "Localising"), (4, "Normal flexion"),
                                                       (3, "Abnormal flexion"), (2, "Extension"), (1, "None")]),
        obs(s, f"{p}gcs_total", "GCS total", "9269-2", "Glasgow coma score total", None, "integer",
            read_only=True, formula=f"{p}gcs_eye + {p}gcs_verbal + {p}gcs_motor"),
    ], styling_metadata=GRID4)


def pupils_block(s, prefix=""):
    p = prefix
    qs = []
    for k, name in SIDES:
        qs += [
            _q(s, f"{p}pupil_{k}_size", f"{name} pupil size (mm)", "decimal"),
            *with_details(s, choice(s, f"{p}pupil_{k}_react", f"{name} pupil reaction", ["Brisk", "Sluggish", "Fixed"]),
                          ["Sluggish", "Fixed"]),
        ]
    return group(s, f"{p}pupils", "Pupils", qs, styling_metadata=GRID2)


def ns_admission_note():
    s = "ns-admission-note"
    yes_no_detail = lambda lid, text: [  # noqa: E731
        _q(s, lid, text, "boolean"),
        _q(s, f"{lid}_detail", f"{text} - details", "string", enable_when=when(lid, True)),
    ]
    return {
        "slug": s, "owner": "neurosurgery",
        "title": "Neurosurgery admission note",
        "description": "Neurosurgery admission clerking: history, GCS, pupils, vitals, provisional diagnosis and plan.",
        "subject_type": "encounter",
        "questions": [
            _q(s, "presenting_complaint", "Presenting complaint", "text", required=True),
            choice(s, "admission_mode", "Mode of admission", ["OPD", "Emergency", "Referral", "Transfer"], required=True),
            group(s, "history", "History", [
                *yes_no_detail("headache", "Headache"),
                _q(s, "seizures", "Seizures", "boolean"),
                choice(s, "seizure_type", "Seizure type", ["Focal", "Generalised tonic-clonic", "Absence", "Other"],
                       enable_when=when("seizures", True)),
                _q(s, "seizure_last", "Last seizure episode", "dateTime", enable_when=when("seizures", True)),
                *yes_no_detail("vomiting", "Vomiting"),
                *yes_no_detail("visual_disturbance", "Visual disturbance"),
                *yes_no_detail("weakness", "Weakness"),
                _q(s, "trauma", "History of trauma", "boolean"),
                _q(s, "trauma_mechanism", "Mechanism of injury", "string", enable_when=when("trauma", True)),
                _q(s, "trauma_time", "Time of injury", "dateTime", enable_when=when("trauma", True)),
                _q(s, "trauma_loc", "Loss of consciousness duration (minutes)", "integer", enable_when=when("trauma", True)),
                _q(s, "hpi", "History of present illness", "text"),
            ]),
            past_history(s),
            structured(s, "allergies", "Allergies", "allergy_intolerance"),
            structured(s, "current_meds", "Current medications", "medication_statement"),
            vitals(s),
            gcs_block(s),
            pupils_block(s),
            structured(s, "diagnosis", "Provisional diagnosis", "diagnosis"),
            _q(s, "plan", "Plan", "text"),
        ],
    }


def ns_neuro_examination():
    s = "ns-neuro-examination"
    cn = ["I Olfactory", "II Optic", "III Oculomotor", "IV Trochlear", "V Trigeminal", "VI Abducens",
          "VII Facial", "VIII Vestibulocochlear", "IX Glossopharyngeal", "X Vagus", "XI Accessory", "XII Hypoglossal"]
    cranial = []
    for i, name in enumerate(cn, 1):
        cranial.append(group(s, f"cn{i}", name, [
            choice(s, f"cn{i}_status", "Finding", NA),
            _q(s, f"cn{i}_notes", "Notes", "string", enable_when=when(f"cn{i}_status", "Abnormal")),
        ], styling_metadata=GRID2))
    limbs = [(f"{sd}{lb}", f"{sn} {ln}") for sd, sn in SIDES for lb, ln in (("u", "upper limb"), ("l", "lower limb"))]
    mrc = [(5, "5 Normal"), (4, "4 Active against resistance"), (3, "3 Against gravity"),
           (2, "2 Gravity eliminated"), (1, "1 Flicker"), (0, "0 No contraction")]
    grades = ["0", "1+", "2+", "3+", "4+"]
    reflexes = []
    for r in ("biceps", "triceps", "knee", "ankle"):
        for k, name in SIDES:
            reflexes.append(choice(s, f"reflex_{r}_{k}", f"{name} {r}", grades))
    plantar = [q for k, name in SIDES
               for q in with_details(s, choice(s, f"plantar_{k}", f"{name} plantar", ["Flexor", "Extensor", "Equivocal"]),
                                     ["Extensor", "Equivocal"])]
    return {
        "slug": s, "owner": "neurosurgery",
        "title": "Neurological examination",
        "description": "Detailed bedside neurological examination: mental status, cranial nerves, motor, reflexes, sensory, cerebellar, gait, spine and meningeal signs.",
        "subject_type": "encounter",
        "questions": [
            group(s, "higher_functions", "Higher mental functions", [
                *with_details(s, choice(s, "orientation", "Orientation", ["Oriented to time, place and person", "Disoriented"], required=True), ["Disoriented"]),
                *with_details(s, choice(s, "memory", "Memory", NA), ["Abnormal"]),
                *with_details(s, choice(s, "attention", "Attention and concentration", NA), ["Abnormal"]),
                _q(s, "hmf_notes", "Notes", "text",
                   templates=snippets(("Normal", "Conscious, alert, oriented to time, place and person. Memory and attention intact."))),
            ], styling_metadata=GRID2),
            group(s, "speech", "Speech", [
                choice(s, "speech_type", "Speech", ["Normal", "Dysarthria", "Expressive aphasia", "Receptive aphasia", "Global aphasia", "Mute"]),
                _q(s, "speech_notes", "Notes", "string"),
            ], styling_metadata=GRID2),
            group(s, "cranial_nerves", "Cranial nerves", cranial,
                  styling_metadata={"containerClasses": "grid sm:grid-cols-3"}),
            group(s, "motor", "Motor system", [
                *with_details(s, choice(s, "tone", "Tone", ["Normal", "Hypotonia", "Spasticity", "Rigidity", "Mixed"]), ["Hypotonia", "Spasticity", "Rigidity", "Mixed"]),
                group(s, "power", "Power (MRC grade)", [scored(s, f"power_{k}", n, mrc) for k, n in limbs], styling_metadata=GRID2),
                _q(s, "motor_notes", "Bulk, fasciculations, notes", "text"),
            ]),
            group(s, "reflexes", "Reflexes (0 to 4+)", reflexes + plantar, styling_metadata=GRID2),
            group(s, "sensory", "Sensory system", [
                _q(s, "sensory_findings", "Findings (pain, touch, vibration, joint position, sensory level)", "text",
                   templates=snippets(("Normal", "All modalities intact. No sensory level."))),
            ]),
            group(s, "cerebellar", "Cerebellar signs", [
                choice(s, "cerebellar_signs", "Findings", ["Finger-nose ataxia", "Dysdiadochokinesia", "Heel-shin ataxia", "Nystagmus", "Intention tremor", "None"], repeats=True),
                _q(s, "cerebellar_notes", "Notes", "string"),
            ]),
            *with_details(s, choice(s, "gait", "Gait", ["Normal", "Spastic", "Ataxic", "Hemiparetic", "Antalgic", "Unable to walk"]), ["Spastic", "Ataxic", "Hemiparetic", "Antalgic", "Unable to walk"]),
            group(s, "spine", "Spine examination", [
                choice(s, "spine_findings", "Findings", ["Tenderness", "Deformity", "Paraspinal spasm", "Restricted movement", "Straight leg raise positive", "None"], repeats=True),
                _q(s, "spine_notes", "Notes", "text",
                   templates=snippets(("Normal", "No spinal tenderness or deformity. Full range of movement."))),
            ]),
            group(s, "meningeal", "Meningeal signs", [
                *with_details(s, choice(s, "neck_stiffness", "Neck stiffness", ["Absent", "Present"]), ["Present"]),
                *with_details(s, choice(s, "kernig", "Kernig sign", ["Negative", "Positive"]), ["Positive"]),
            ], styling_metadata=GRID2),
        ],
    }


def ns_preop_assessment():
    s = "ns-preop-assessment"
    return {
        "slug": s, "owner": "neurosurgery",
        "title": "Neurosurgery pre-operative assessment",
        "description": "Surgical pre-op checklist: indication, planned procedure, laterality, consent, imaging, blood and fitness.",
        "subject_type": "encounter",
        "questions": [
            _q(s, "indication", "Indication for surgery", "text", required=True),
            _q(s, "planned_procedure", "Planned procedure", "text", required=True),
            choice(s, "laterality", "Side", ["Left", "Right", "Bilateral", "Midline"]),
            _q(s, "spinal_level", "Spinal level", "string"),
            _q(s, "consent", "Informed consent obtained", "boolean", required=True),
            _q(s, "site_marked", "Surgical site marked", "boolean"),
            _q(s, "imaging_reviewed", "Imaging reviewed", "text",
               templates=snippets(("Reviewed", "CT/MRI films reviewed and correlated with clinical findings."))),
            group(s, "blood", "Blood", [
                _q(s, "blood_arranged", "Blood arranged", "boolean"),
                _q(s, "blood_units", "Units arranged", "integer", enable_when=when("blood_arranged", True)),
            ], styling_metadata=GRID2),
            *with_details(s, choice(s, "fitness", "Fitness for surgery", ["Fit", "Fit with risk", "Optimisation needed", "Unfit"], required=True), ["Fit with risk", "Optimisation needed", "Unfit"]),
            choice(s, "asa", "ASA class", ["I", "II", "III", "IV", "V", "VI"]),
            _q(s, "notes", "Notes", "text"),
        ],
    }


def gen_pre_anaesthetic_checkup():
    s = "gen-pre-anaesthetic-checkup"
    return {
        "slug": s,
        "title": "Pre-anaesthetic check-up (PAC)",
        "description": "Institute-wide pre-anaesthetic assessment for any surgical department.",
        "subject_type": "encounter",
        "questions": [
            group(s, "asa_group", "ASA physical status", [
                choice(s, "asa", "ASA class", ["I", "II", "III", "IV", "V", "VI"], required=True),
                _q(s, "asa_emergency", "Emergency (E)", "boolean"),
            ], styling_metadata=GRID2),
            group(s, "airway", "Airway", [
                *with_details(s, choice(s, "mallampati", "Mallampati class", ["I", "II", "III", "IV"], required=True), ["III", "IV"]),
                _q(s, "mouth_opening", "Mouth opening (cm)", "decimal"),
                *with_details(s, choice(s, "neck_movement", "Neck movement", ["Full", "Restricted"]), ["Restricted"]),
                *with_details(s, choice(s, "dentition", "Dentition", ["Normal", "Loose teeth", "Dentures", "Missing teeth", "Prominent incisors"], repeats=True),
                              ["Loose teeth", "Dentures", "Missing teeth", "Prominent incisors"]),
            ], styling_metadata=GRID2),
            past_history(s),
            _q(s, "fasting", "Fasting status", "string", templates=snippets(("NPO", "Nil by mouth for 6 hours for solids, 2 hours for clear fluids."))),
            _q(s, "investigations", "Investigations reviewed", "text"),
            choice(s, "plan", "Anaesthesia plan", ["General anaesthesia", "Regional", "Monitored anaesthesia care", "Local"], required=True),
            _q(s, "risk_notes", "Risk notes", "text"),
            *with_details(s, choice(s, "fitness", "Fit for surgery", ["Fit", "Fit with risk", "Optimisation needed", "Unfit"], required=True), ["Fit with risk", "Optimisation needed", "Unfit"]),
        ],
    }


def gen_anaesthesia_record():
    s = "gen-anaesthesia-record"
    return {
        "slug": s,
        "title": "Anaesthesia record (intra-operative)",
        "description": "Institute-wide intra-operative record. Drugs given are recorded on the HMIS/anaesthesia chart, not here (MAR out of scope).",
        "subject_type": "encounter",
        "questions": [
            choice(s, "anaesthesia_type", "Anaesthesia type", ["General", "Spinal", "Epidural", "Regional block", "MAC", "Local"], required=True),
            group(s, "airway", "Airway", [
                choice(s, "airway_device", "Airway device", ["Endotracheal tube", "Laryngeal mask airway", "Face mask", "Tracheostomy", "None"]),
                _q(s, "ett_size", "ETT size (mm)", "decimal", enable_when=when("airway_device", "Endotracheal tube")),
            ], styling_metadata=GRID2),
            group(s, "times", "Times", [
                _q(s, "induction_time", "Induction", "dateTime"),
                _q(s, "incision_time", "Incision", "dateTime"),
                _q(s, "end_surgery_time", "End of surgery", "dateTime"),
                _q(s, "extubation_time", "Extubation", "dateTime"),
            ], styling_metadata=GRID2),
            choice(s, "positioning", "Positioning", ["Supine", "Prone", "Lateral", "Park bench", "Sitting", "Lithotomy"]),
            choice(s, "monitoring", "Monitoring", ["ECG", "NIBP", "Invasive arterial BP", "SpO2", "EtCO2", "Temperature", "Central venous pressure", "Neuromuscular", "BIS", "Urine output"], repeats=True),
            group(s, "vitals_snapshot", "Intra-operative vitals snapshot", [
                obs(s, "pulse", "Pulse", "8867-4", "Heart rate", "/min", "integer"),
                obs(s, "sbp", "Systolic BP", "8480-6", "Systolic blood pressure", "mm[Hg]", "integer"),
                obs(s, "dbp", "Diastolic BP", "8462-4", "Diastolic blood pressure", "mm[Hg]", "integer"),
                obs(s, "spo2", "SpO2", "59408-5", "Oxygen saturation by pulse oximetry", "%", "integer"),
                _q(s, "etco2", "EtCO2 (mm Hg)", "integer"),
            ], styling_metadata=GRID4),
            group(s, "balance", "Fluids and losses", [
                _q(s, "fluids_in", "Fluids in (mL)", "integer"),
                _q(s, "blood_loss", "Blood loss (mL)", "integer"),
                obs(s, "urine_output", "Urine output (mL)", "9187-6", "Urine output", "mL", "integer"),
            ], styling_metadata=GRID4),
            _q(s, "blood_products", "Blood products", "text"),
            _q(s, "events", "Events and complications", "text",
               templates=snippets(("Uneventful", "Uneventful anaesthetic course. No haemodynamic instability."))),
            group(s, "emergence", "Reversal and extubation", [
                *with_details(s, choice(s, "reversal", "Reversal", ["Given", "Not required", "Not given"]), ["Not given"]),
                *with_details(s, choice(s, "extubation_status", "Extubation status", ["Extubated on table", "Kept intubated", "Not applicable"]), ["Kept intubated"]),
            ], styling_metadata=GRID2),
        ],
    }


IMPLANT_NOTE = "Record each implant with serial/lot in the Implant record form and add the patient alert tag."


def items_used_group(s):
    """Repeating "Items used" list (one row per item). Also used by the eye operation note."""
    return [
        group(s, "items_used", "Items used", [
            _q(s, "item_name", "Item / description", "string", required=True),
            _q(s, "item_qty", "Quantity", "integer"),
            _q(s, "item_size", "Size / specification", "string"),
            _q(s, "item_maker", "Manufacturer / brand", "string"),
            _q(s, "item_lot", "Lot / batch no.", "string"),
            _q(s, "item_serial", "Serial no.", "string"),
            _q(s, "item_implanted", "Implanted?", "boolean"),
        ], repeats=True, styling_metadata=GRID2),
        _q(s, "items_implant_note", IMPLANT_NOTE, "display"),
    ]



def ns_operation_note():
    s = "ns-operation-note"
    return {
        "slug": s, "owner": "neurosurgery",
        "title": "Neurosurgery operation note",
        "description": "Operative note. Anaesthesia drugs are on the anaesthesia chart; orders are in the HMIS.",
        "subject_type": "encounter",
        "questions": [
            structured(s, "procedure", "Procedure performed", "procedure"),
            _q(s, "preop_dx", "Pre-operative diagnosis", "text"),
            structured(s, "postop_dx", "Post-operative diagnosis", "diagnosis"),
            group(s, "team", "Team", [
                _q(s, "surgeon", "Surgeon", "string", required=True),
                _q(s, "assistant", "Assistant", "string"),
                _q(s, "anaesthetist", "Anaesthetist", "string"),
                choice(s, "anaesthesia_type", "Anaesthesia type", ["General", "Spinal", "Epidural", "Regional block", "MAC", "Local"]),
            ], styling_metadata=GRID2),
            choice(s, "position", "Position", ["Supine", "Prone", "Lateral", "Park bench", "Sitting"]),
            _q(s, "approach", "Approach and incision", "text"),
            _q(s, "findings", "Findings", "text", templates=snippets(
                ("Dura tense", "Dura tense and non-pulsatile."),
                ("Dura lax", "Dura lax and pulsatile."),
                ("Brain relaxed", "Brain relaxed after CSF release."))),
            _q(s, "details", "Procedure details", "text"),
            _q(s, "implants", "Implants (type, size, lot)", "text"),
            *items_used_group(s),
            _q(s, "counts_correct", "Swab, patty/cottonoid, needle and instrument counts correct", "boolean", required=True),
            _q(s, "counts_actions", "Counts \u2013 actions taken", "text", enable_when=when("counts_correct", False)),
            _q(s, "haemostasis", "Haemostasis", "text", templates=snippets(("Secured", "Meticulous haemostasis secured."))),
            _q(s, "drain", "Drain placed", "boolean"),
            _q(s, "drain_details", "Drain details", "string", enable_when=when("drain", True)),
            _q(s, "closure", "Closure", "text", templates=snippets(("Layered", "Closed in layers. Skin closed with sutures."))),
            _q(s, "ebl", "Estimated blood loss (mL)", "integer"),
            _q(s, "specimen", "Specimens sent", "boolean"),
            _q(s, "specimen_details", "Specimen details", "text", enable_when=when("specimen", True)),
            choice(s, "complications", "Complications", ["None", "Yes"], required=True),
            _q(s, "complication_details", "Complication details", "text", enable_when=when("complications", "Yes")),
            _q(s, "postop_instructions", "Post-operative instructions", "text"),
            structured(s, "postop_rx", "Post-operative prescription", "medication_request"),
        ],
    }


def gen_recovery_pacu():
    s = "gen-recovery-pacu"
    items = [
        ("activity", "Activity", [(2, "Moves all four limbs"), (1, "Moves two limbs"), (0, "Unable to move")]),
        ("respiration", "Respiration", [(2, "Breathes deeply and coughs"), (1, "Dyspnoea or limited breathing"), (0, "Apnoeic")]),
        ("circulation", "Circulation", [(2, "BP within 20% of pre-anaesthetic"), (1, "BP 20-50% of pre-anaesthetic"), (0, "BP more than 50% off")]),
        ("consciousness", "Consciousness", [(2, "Fully awake"), (1, "Arousable on calling"), (0, "Not responding")]),
        ("spo2_score", "SpO2", [(2, "More than 92% on room air"), (1, "Needs oxygen to keep above 90%"), (0, "Below 90% with oxygen")]),
    ]
    ids = [f"aldrete_{k}" for k, _, _ in items]
    return {
        "slug": s,
        "title": "Recovery room (PACU) record",
        "description": "Institute-wide post-anaesthesia recovery record with modified Aldrete score. Drugs are charted in the HMIS.",
        "subject_type": "encounter",
        "questions": [
            _q(s, "arrival_time", "Arrival time", "dateTime", required=True),
            group(s, "aldrete", "Modified Aldrete score", [scored(s, f"aldrete_{k}", t, o) for k, t, o in items] + [
                _q(s, "aldrete_total", "Aldrete total (10 = ready)", "integer", read_only=True, formula="sum(" + ", ".join(ids) + ")"),
            ]),
            _q(s, "pain_score", "Pain score (0-10)", "integer"),
            *with_details(s, _q(s, "ponv", "Post-operative nausea or vomiting", "boolean"), [True]),
            group(s, "vitals_snapshot", "Vitals", [
                obs(s, "pulse", "Pulse", "8867-4", "Heart rate", "/min", "integer"),
                obs(s, "sbp", "Systolic BP", "8480-6", "Systolic blood pressure", "mm[Hg]", "integer"),
                obs(s, "dbp", "Diastolic BP", "8462-4", "Diastolic blood pressure", "mm[Hg]", "integer"),
                obs(s, "spo2", "SpO2", "59408-5", "Oxygen saturation by pulse oximetry", "%", "integer"),
            ], styling_metadata=GRID4),
            *with_details(s, _q(s, "discharge_criteria_met", "PACU discharge criteria met", "boolean", required=True), [False]),
            _q(s, "discharge_time", "Time discharged from PACU", "dateTime", enable_when=when("discharge_criteria_met", True)),
            choice(s, "handover_to", "Handover to", ["Ward", "ICU"]),
        ],
    }


def ns_postop_progress():
    from questionnaires_consult import on_call_block  # lazy: that module imports this one
    from questionnaires_followup import followup_block
    s = "ns-postop-progress"
    power = [(5, "5 Normal"), (4, "4"), (3, "3"), (2, "2"), (1, "1"), (0, "0 No contraction")]
    return {
        "slug": s, "owner": "neurosurgery",
        "title": "Neurosurgery post-operative progress note",
        "description": "Daily post-operative note: neurological status, wound, drain, complications and plan.",
        "subject_type": "encounter",
        "questions": [
            _q(s, "pod", "Post-operative day", "integer", required=True),
            on_call_block(s),
            gcs_block(s),
            pupils_block(s),
            group(s, "power", "Limb power summary (MRC)", [
                scored(s, f"power_{sd}{lb}", f"{sn} {ln}", power)
                for sd, sn in SIDES for lb, ln in (("u", "upper limb"), ("l", "lower limb"))
            ], styling_metadata=GRID2),
            *with_details(s, choice(s, "wound", "Wound", ["Clean and dry", "Soaked", "Discharge", "Gaping"], required=True), ["Soaked", "Discharge", "Gaping"]),
            _q(s, "drain_output", "Drain output (mL)", "integer"),
            *with_details(s, _q(s, "csf_leak", "CSF leak", "boolean"), [True]),
            *with_details(s, _q(s, "fever", "Fever", "boolean"), [True]),
            *with_details(s, _q(s, "seizures", "Seizures since last note", "boolean"), [True]),
            _q(s, "plan", "Plan", "text"),
            structured(s, "rx_changes", "Medication changes", "medication_request"),
            followup_block(s),
        ],
    }


def ns_discharge_note():
    s = "ns-discharge-note"
    gos = [(5, "5 Good recovery"), (4, "4 Moderate disability"), (3, "3 Severe disability"),
           (2, "2 Persistent vegetative state"), (1, "1 Dead")]
    mrs = [(0, "0 No symptoms"), (1, "1 No significant disability"), (2, "2 Slight disability"),
           (3, "3 Moderate disability"), (4, "4 Moderately severe disability"),
           (5, "5 Severe disability"), (6, "6 Dead")]
    return {
        "slug": s, "owner": "neurosurgery",
        "title": "Neurosurgery discharge note",
        "description": "Neurosurgery discharge: diagnosis, procedures, outcome scales, medications and advice.",
        "subject_type": "encounter",
        "questions": [
            structured(s, "final_diagnosis", "Final diagnosis", "diagnosis"),
            structured(s, "procedures", "Procedures done", "procedure"),
            _q(s, "course", "Course in hospital", "text", required=True),
            *with_details(s, choice(s, "condition", "Condition at discharge", ["Improved", "Same", "Worse", "Left against medical advice", "Referred"], required=True), ["Worse", "Left against medical advice", "Referred"]),
            obs(s, "gcs_discharge", "GCS at discharge", "9269-2", "Glasgow coma score total", None, "integer"),
            scored(s, "gos", "Glasgow Outcome Scale", gos),
            scored(s, "mrs", "Modified Rankin Scale", mrs),
            _q(s, "suture_removal_date", "Wound / suture removal date", "date"),
            structured(s, "discharge_rx", "Discharge medications", "medication_request"),
            _q(s, "advice", "Advice on discharge", "text", templates=snippets(
                ("Seizure precautions", "Take antiepileptics regularly. No driving, swimming or working at heights until cleared."),
                ("Wound care", "Keep the wound clean and dry. Do not apply anything on the wound."),
                ("Red flags", "Return immediately for fever, wound discharge, severe headache, repeated vomiting, seizure, drowsiness or new weakness."))),
            _q(s, "follow_up_date", "Follow-up date", "date"),
        ],
    }


ALL = [ns_admission_note, ns_neuro_examination, ns_preop_assessment, gen_pre_anaesthetic_checkup,
       gen_anaesthesia_record, ns_operation_note, gen_recovery_pacu, ns_postop_progress, ns_discharge_note]
