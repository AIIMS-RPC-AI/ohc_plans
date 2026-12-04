"""Institute-wide patient-safety forms: suspected ADR (pharmacovigilance), safety incident report, and the
national adverse-event capture forms (MvPI device AE, HvPI transfusion reaction, AEFI CRF, clinical-trial SAE).

Facility-wide like the other gen-* / inst-* specs, except the clinical-trial SAE report, which the
`trials` investigators org owns (--org trials=<uuid>). Imported by questionnaires.py.
Kept short for busy clinicians: structured fields only where a national programme form, counting or safety needs
them; everything else goes in one free-text "other_details". Labels are our own.
Sources: PvPI ADR form v1.3 (ipc.gov.in; v1.4 was not reachable), MvPI MDAE form v1.2 (ipc.gov.in), NIB TRRF v2,
SAFE-VAC AEFI CRF, NDCT Rules 2019 Third Schedule Table 5 and the KEM Table 5 data-elements sheet.
All are internal capture only; the programme coordinator submits.
"""

from questionnaires import _q, choice, group, obs
from questionnaires_neurosurgery import GRID2, when


def display(s, link_id, text):
    return _q(s, link_id, text, "display")


def other(s):
    return _q(s, "other_details", "Other details", "text")


def yn(s, link_id, text, **extra):
    return _q(s, link_id, text, "boolean", **extra)


def inst_adr_report():
    s = "inst-adr-report"
    seriousness = ["Death", "Life-threatening", "Hospitalisation (initial or prolonged)", "Disability or incapacity",
                   "Congenital anomaly", "Other medically important event"]
    return {
        "slug": s,
        "title": "Suspected adverse drug reaction report (Pharmacovigilance)",
        "description": "Internal capture of a suspected adverse drug reaction (PvPI / WHO-UMC data elements).",
        "subject_type": "encounter",
        "questions": [
            display(s, "note", "Internal capture only; the AMC coordinator submits to PvPI. Patient identity comes from the CARE record."),
            obs(s, "weight", "Weight (kg)", "29463-7", "Body weight", "kg"),
            _q(s, "reaction_description", "Description of the reaction", "text", required=True),
            _q(s, "onset", "Onset date and time", "dateTime", required=True),
            _q(s, "serious", "Serious reaction?", "boolean", required=True),
            choice(s, "seriousness_criteria", "Seriousness criteria", seriousness, repeats=True,
                   enable_when=when("serious", True)),
            choice(s, "outcome", "Outcome", ["Recovered", "Recovering", "Not recovered", "Recovered with sequelae",
                                             "Fatal", "Unknown"], required=True),
            group(s, "suspected_medicines", "Suspected medicines", [
                _q(s, "sm_name", "Medicine name", "string", required=True),
                _q(s, "sm_batch", "Batch / lot number", "string"),
                _q(s, "sm_dose", "Dose, route and frequency", "string"),
                _q(s, "sm_start", "Started on", "date"),
                _q(s, "sm_stop", "Stopped on", "date"),
                choice(s, "sm_action", "Action taken", ["Drug withdrawn", "Dose increased", "Dose reduced", "Dose unchanged",
                                                         "Not applicable", "Unknown"]),
            ], repeats=True, required=True, styling_metadata=GRID2),
            choice(s, "causality", "Causality (WHO-UMC)",
                   ["Certain", "Probable / likely", "Possible", "Unlikely", "Conditional / unclassified",
                    "Unassessable / unclassifiable"]),
            _q(s, "reporter_name", "Reporter name", "string", required=True),
            _q(s, "other_details", "Other details (concomitant medicines, investigations, history, rechallenge, manufacturer, expiry, reporter contact)", "text"),
        ],
    }


def inst_patient_safety_incident():
    s = "inst-patient-safety-incident"
    types = ["Medication error", "Fall", "Pressure injury", "Wrong patient / site / procedure",
             "Healthcare-associated infection", "Transfusion", "Equipment / device", "Diagnostic / lab",
             "Documentation", "Behaviour / violence", "Other"]
    mcc = [("A", "A: circumstances that could cause error"), ("B", "B: error did not reach the patient"),
           ("C", "C: reached the patient, no harm"), ("D", "D: needed monitoring to confirm no harm"),
           ("E", "E: temporary harm, needed intervention"), ("F", "F: temporary harm, hospitalisation"),
           ("G", "G: permanent harm"), ("H", "H: needed life-sustaining intervention"), ("I", "I: death")]
    return {
        "slug": s,
        "title": "Patient safety incident report",
        "description": "Non-punitive incident capture for quality improvement (ICPS-style harm scale, NCC MERP for medication errors).",
        "subject_type": "encounter",
        "questions": [
            display(s, "note", "Non-punitive reporting for quality improvement. Do not enter this in the clinical note."),
            _q(s, "incident_time", "Incident date and time", "dateTime"),
            _q(s, "location", "Location / area", "string"),
            choice(s, "incident_type", "Incident type", types),
            _q(s, "near_miss", "Near miss?", "boolean"),
            _q(s, "description", "What happened", "text", required=True),
            choice(s, "harm", "Harm level", ["None", "Mild", "Moderate", "Severe", "Death"]),
            _q(s, "ncc_merp", "NCC MERP category", "choice",
               answer_option=[{"value": v, "display": d} for v, d in mcc],
               enable_when=when("incident_type", "Medication error")),
            _q(s, "immediate_action", "Immediate action taken", "text"),
            _q(s, "disclosure_done", "Disclosure to patient / family done?", "boolean"),
            _q(s, "sentinel", "Sentinel event?", "boolean"),
            other(s),
        ],
    }


def inst_mvpi_device_ae():
    s = "inst-mvpi-device-ae"
    serious = ["Death", "Life-threatening", "Disability or permanent damage", "Hospitalisation (initial or prolonged)",
               "Congenital anomaly", "Intervention needed to prevent permanent impairment or damage",
               "Other medically important event"]
    return {
        "slug": s,
        "title": "Medical device adverse event report (Materiovigilance)",
        "description": "Internal capture of a medical device adverse event (MvPI MDAE form v1.2). Manufacturer-only sections are not included.",
        "subject_type": "encounter",
        "questions": [
            display(s, "note", "Internal capture only; the MDMC coordinator submits to MvPI (IPC). Patient identity comes from the CARE record."),
            choice(s, "report_type", "Type of report", ["Initial", "Follow up", "Final", "Trend"], required=True),
            _q(s, "reporter_name", "Reporter name", "string", required=True),
            _q(s, "device_name", "Device name, brand and model", "string", required=True),
            _q(s, "manufacturer", "Manufacturer name", "string"),
            _q(s, "lot_no", "Lot / batch number", "string"),
            _q(s, "serial_no", "Serial number", "string"),
            _q(s, "event_date", "Date of event / near miss", "date", required=True),
            choice(s, "event_type", "Type of event", ["Adverse event", "Product problem (defect / malfunction)"],
                   required=True),
            yn(s, "serious", "Serious event?", required=True),
            choice(s, "seriousness_criteria", "Seriousness criteria", serious, repeats=True,
                   enable_when=when("serious", True)),
            _q(s, "description", "Description of the event", "text", required=True),
            choice(s, "outcome", "Patient outcome", ["Death", "Recovered", "Not yet recovered", "Stable", "Others"],
                   required=True),
            choice(s, "association", "Association between the device and the event",
                   ["Not related", "Possible", "Probable", "Related"]),
            other(s),
        ],
    }


def inst_hvpi_transfusion_reaction():
    s = "inst-hvpi-transfusion-reaction"
    abo = ["O+", "A+", "B+", "AB+", "O-", "A-", "B-", "AB-"]
    components = ["Saline washed red cells", "COVID-19 convalescent plasma", "Whole blood", "Packed red blood cells (PRBC)",
                  "Buffy coat depleted PRBC", "Leucofiltered PRBC", "Random donor platelets / pooled",
                  "Apheresis platelets", "Fresh frozen plasma", "Cryoprecipitate", "Any other"]
    reactions = ["FNHTR: 1 °C rise in temperature", "FNHTR: 2 °C rise in temperature",
                 "FNHTR: only chills and rigors", "Allergic reaction", "Anaphylaxis",
                 "Immunological haemolysis due to ABO incompatibility",
                 "Immunological haemolysis due to other allo-antibodies", "Non-immunological haemolysis",
                 "Hypotensive transfusion reaction", "TRALI: definite", "TRALI: possible",
                 "Transfusion associated dyspnoea (TAD)", "Transfusion associated circulatory overload (TACO)",
                 "Transfusion transmitted bacterial infection", "Transfusion transmitted parasitic infection (malaria)",
                 "Post transfusion purpura", "Transfusion associated graft versus host disease (TAGvHD)",
                 "Other reaction"]
    imputability = ["Definite (certain)", "Probable (likely)", "Possible", "Unlikely (doubtful)", "Excluded",
                    "Not assessable"]
    return {
        "slug": s,
        "title": "Transfusion reaction report (Haemovigilance)",
        "description": "Internal capture of a transfusion reaction (HvPI / NIB Transfusion Reaction Reporting Form, version 2). The monthly denominator return is a blood-bank report and is not included.",
        "subject_type": "encounter",
        "questions": [
            display(s, "note", "Internal capture only; the haemovigilance coordinator or blood centre submits to HvPI. Patient identity comes from the CARE record."),
            choice(s, "patient_blood_group", "Patient blood group", abo, required=True),
            _q(s, "diagnosis", "Primary diagnosis", "string", required=True),
            group(s, "components", "Transfusion products (blood components)", [
                choice(s, "component", "Component", components, required=True),
                _q(s, "bag_no", "Unit / bag number", "string", required=True),
                _q(s, "started_at", "Date and time transfusion started", "dateTime"),
            ], repeats=True, required=True, styling_metadata=GRID2),
            _q(s, "sx_other", "Description of the reaction (signs, symptoms, vitals, timing)", "text", required=True),
            group(s, "reactions", "Nature of adverse reactions and imputability", [
                choice(s, "reaction", "Reaction", reactions, required=True),
                _q(s, "reaction_onset", "Date and time of onset", "dateTime"),
                choice(s, "reaction_outcome", "Outcome", ["Death following the adverse reaction", "Recovered",
                                                          "Recovered with sequelae", "Unknown"], required=True),
                choice(s, "imputability", "Imputability", imputability, required=True),
            ], repeats=True, required=True, styling_metadata=GRID2),
            other(s),
        ],
    }


def inst_aefi_crf():
    s = "inst-aefi-crf"
    clinical = ["Severe local reaction", "Fever", "Seizures", "Injection site abscess", "Sepsis", "Encephalopathy",
                "Toxic shock syndrome", "Thrombocytopenia", "Allergic reaction", "Anaphylaxis", "Intussusception",
                "Lymphadenitis", "Acute flaccid paralysis", "Hypotonic hypo-responsive episode (HHE)",
                "Unexplained death", "Anxiety reaction"]
    return {
        "slug": s,
        "title": "AEFI case reporting form (serious / severe)",
        "description": "Internal capture of a serious or severe adverse event following immunisation (AEFI Case Reporting Form, SAFE-VAC). The District Immunization Officer section is not included.",
        "subject_type": "encounter",
        "questions": [
            display(s, "note", "Internal capture only; the doctor's form goes to the DIO within 24 hours, who enters it in SAFE-VAC."),
            _q(s, "reporter_name", "Reporting doctor (name, designation, posting, phone, email)", "string", required=True),
            _q(s, "vaccinated_at", "Date and time of vaccination", "dateTime", required=True),
            group(s, "vaccines", "Vaccines and diluents given to the case in this session", [
                _q(s, "vaccine_name", "Vaccine or diluent", "string", required=True),
                choice(s, "dose_no", "Dose number", ["Birth / zero", "1st", "2nd", "3rd", "Booster 1", "Booster 2", "Campaign"],
                       required=True),
                _q(s, "vaccine_manufacturer", "Manufacturer / brand name", "string", required=True),
                _q(s, "vaccine_batch", "Batch / lot number", "string", required=True),
            ], repeats=True, required=True, styling_metadata=GRID2),
            choice(s, "event_type", "Type of adverse event", ["Serious", "Severe"], required=True),
            choice(s, "serious_criteria", "If serious, specify",
                   ["Death", "Hospitalization", "Cluster", "Persistent or significant disability",
                    "Congenital anomaly or birth defect", "Media, community or parental concern"], repeats=True,
                   enable_when=when("event_type", "Serious")),
            choice(s, "cluster", "Part of a cluster?", ["Yes", "No", "Unknown"], required=True),
            choice(s, "clinical_events", "Clinical adverse events", clinical, repeats=True, required=True),
            _q(s, "onset_at", "Date and time of first symptom", "dateTime", required=True),
            _q(s, "description", "Description of the AEFI (sequence of events, signs and symptoms after vaccination)", "text",
               required=True),
            yn(s, "hospitalised", "Hospitalised (in-patient admission)?", required=True),
            choice(s, "current_status", "Current status of the patient",
                   ["Recovered completely", "Recovered with sequelae", "Still under treatment", "Death", "Unknown"],
                   required=True),
            other(s),
        ],
    }


def inst_ct_sae_report():
    s = "inst-ct-sae-report"
    return {
        "slug": s,
        "title": "Clinical trial serious adverse event report (CDSCO)",
        # Investigators only (review finding 7): owned by a top-level investigators org, so
        # only its members can see or submit it. Load with --org trials=<uuid>.
        "owner": "trials",
        "description": "INVESTIGATOR USE ONLY. Internal capture of a serious adverse event in a clinical trial or BA/BE study (NDCT Rules 2019, Third Schedule, Table 5; initial or follow-up report).",
        "subject_type": "encounter",
        "questions": [
            display(s, "note", "Investigator use only. The investigator or sponsor submits to CDSCO (SUGAM) and the ethics committee within 24 hours (NDCT Rules 2019, Rule 42)."),
            choice(s, "report_type", "Report type", ["Initial", "Follow-up"], required=True),
            _q(s, "trial_id", "Trial / protocol ID", "string", required=True),
            _q(s, "ctri_no", "CTRI registration number", "string", required=True),
            choice(s, "sae_class", "SAE of death or other than death", ["Death", "Other than death"], required=True),
            group(s, "suspect_drugs", "Suspected drug(s)", [
                _q(s, "sd_name", "Generic name", "string", required=True),
                _q(s, "sd_dose", "Daily dose and regimen (with units)", "string"),
                _q(s, "sd_start", "Start date and time", "dateTime"),
            ], repeats=True, required=True, styling_metadata=GRID2),
            _q(s, "description", "Description of the event (body site, severity, signs and symptoms; diagnosis where possible)",
               "text", required=True),
            choice(s, "sae_criteria", "SAE criteria", ["Death", "Life-threatening", "Hospitalisation (initial or prolonged)",
                                                        "Persistent or significant disability / incapacity",
                                                        "Congenital anomaly / birth defect",
                                                        "Other medically important event"],
                   repeats=True, required=True),
            _q(s, "onset", "Onset date and time", "dateTime", required=True),
            choice(s, "pi_causality", "Principal investigator's causality", ["Related", "Not related"], required=True),
            choice(s, "expectedness", "Expectedness against the investigator's brochure / protocol",
                   ["Expected", "Unexpected"]),
            choice(s, "outcome", "Outcome", ["Recovered", "Recovering", "Not recovered", "Recovered with sequelae",
                                             "Fatal", "Unknown"], required=True),
            _q(s, "inv_name", "Investigator name", "string", required=True),
            _q(s, "other_details", "Other details (trial site, subject code, ethics committee number, other treatments, dechallenge, rechallenge, history, reporting dates)", "text"),
        ],
    }


ALL = [inst_adr_report, inst_patient_safety_incident, inst_mvpi_device_ae, inst_hvpi_transfusion_reaction,
       inst_aefi_crf, inst_ct_sae_report]
