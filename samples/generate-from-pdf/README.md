# Generate from PDF: sample blank form

`dry-eye-blank-form.pdf` is a **blank, synthetic** paper form (Eye Centre dry eye follow-up) for trying
`vg_care_ai`'s **Generate from PDF** on the facility Questionnaires page. It holds no patient data, so it is
safe to send to the AI provider.

- `dry-eye-blank-form.html` is its source. To rebuild the PDF:
  `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer --print-to-pdf=dry-eye-blank-form.pdf dry-eye-blank-form.html`
- The button shows only on the facility-wide Questionnaires page, for a user who can edit facility forms
  (for example the local `admin`), and only when `REACT_VG_AI_DRAFT=true`.
- Result on 4 Dec 2026 (Anthropic, `claude-opus-5-5`, about 20 s): a draft "Eye Centre - Dry Eye Clinic
  Follow-up" with date, eye examined, three groups (symptoms, per-eye examination, plan) and other details. It
  warned that it split the right/left table into per-eye questions, made the lubricant ticks single-choice, and
  dropped the unit on screen hours. Review and fix those in the builder before publishing.

Only ever upload blank forms: the PDF goes to an external service.
