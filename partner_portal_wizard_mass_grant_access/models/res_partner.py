from odoo import Command, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    def _grant_portal_access(self, welcome_message=False):
        """Queue job: grant portal access to one contact with the core wizard logic.

        A new one-line wizard is created here because the wizard lines of the
        request are transient and may be vacuumed before the job runs.
        """
        self.ensure_one()
        wizard = self.env["portal.wizard"].create(
            {
                "partner_ids": [Command.set(self.ids)],
                "welcome_message": welcome_message,
            }
        )
        wizard_user = wizard.user_ids
        # Access may have been granted after the job was queued: rerunning is a no-op.
        if wizard_user.is_portal or wizard_user.is_internal:
            return
        wizard_user.action_grant_access()
