from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools import email_normalize


class PortalWizard(models.TransientModel):
    _inherit = "portal.wizard"

    def action_grant_access_all(self):
        """Queue a portal access grant for every line that core would allow."""

        self.ensure_one()
        wizard_users = self.user_ids.filtered(
            lambda wizard_user: not wizard_user.is_portal
            and not wizard_user.is_internal
            and wizard_user.email_state == "ok"
        )

        if not wizard_users:
            raise UserError(
                _(
                    "None of the listed contacts can be granted portal access. "
                    "They already have access, or their email address is invalid "
                    "or used by another user."
                )
            )
        # Check for duplicates before sending anything
        self._check_duplicate_emails(wizard_users)

        self._queue_portal_access_grants(wizard_users)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "type": "success",
                "message": _(
                    "Contacts queued for portal access: %(count)s. "
                    "Each of them receives an invitation email.",
                    count=len(wizard_users),
                ),
                "next": {"type": "ir.actions.act_window_close"},
            },
        }

    def _queue_portal_access_grants(self, wizard_users):
        """Queue one job per contact with jobs"""
        for wizard_user in wizard_users:
            # The job builds a new wizard line from the partner, so emails edited in
            # the list must be saved to the partner first.
            wizard_user._update_partner_email()
            partner = wizard_user.partner_id
            partner.with_delay(
                description=_(
                    "Grant portal access: %(contact)s", contact=partner.display_name
                ),
                # One pending grant per contact, whatever the welcome message is.
                identity_key=f"portal_grant_access-res.partner-{partner.id}",
            )._grant_portal_access(self.welcome_message)

    def _check_duplicate_emails(self, wizard_users):
        """Block handling the batch when two lines share an email address.

        Core only compares the email with existing users, so the second contact would
        fail on the unique login constraint."""

        duplicate_groups = [
            group_users
            for group_users in wizard_users.grouped(
                lambda wizard_user: email_normalize(wizard_user.email)
            ).values()
            if len(group_users) > 1
        ]
        if not duplicate_groups:
            return
        contact_names = [
            ", ".join(group_users.partner_id.mapped("display_name"))
            for group_users in duplicate_groups
        ]
        raise UserError(
            _(
                "These contacts have the same email address: %(contacts)s. "
                "Give each contact its own email address before granting access.",
                contacts="; ".join(contact_names),
            )
        )
