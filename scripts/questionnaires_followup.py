"""Follow-up task block for clinical notes, read by the vg_care_task backend plug.

On save, the plug turns each row of the `vg_followup` group into a follow-up task on the
worklist. link_ids and their meaning are fixed: the plug looks them up by name, and reloads
update in place by id (uuid5(slug:link_id)), so never rename them. Imported by questionnaires.py.
"""

from questionnaires import _q, group


def followup_block(s):
    """Repeating group of follow-up tasks: what to do (required), by when (required), a note.

    s: slug of the questionnaire it goes into. Rows missing a task or a date are skipped by the plug.
    """
    return group(s, "vg_followup", "Follow-up tasks", [
        _q(s, "followup_task", "Task", "text", required=True),
        _q(s, "followup_due", "Due date", "date", required=True),
        _q(s, "followup_note", "Note", "text"),
    ], repeats=True)
