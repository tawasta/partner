from odoo import _, models


class QueueJob(models.Model):
    _inherit = "queue.job"

    def write(self, vals):
        if vals.get("state") != "failed":
            return super().write(vals)
        # queue_job builds the failure message before the new exception message is
        # stored, so pass it on through the context.
        return super(
            QueueJob,
            self.with_context(failed_job_exc_message=vals.get("exc_message")),
        ).write(vals)

    def _message_failed_job(self):
        """Name the contact and the reason when a portal access grant fails.

        The job creator is notified, but usually cannot open queue jobs, so the
        default message pointing to the job's exception details is not enough.
        """
        reason = self.env.context.get("failed_job_exc_message")
        is_portal_grant = (
            self.model_name == "res.partner"
            and self.method_name == "_grant_portal_access"
        )
        # The contact may have been deleted after the job was queued. sudo: the job
        # creator's rights may be the cause of the failure, and an access error here
        # would prevent the failed state from being stored. The creator already read
        # this contact when queueing, and its name is in the job description.
        contact = self.records.sudo().exists() if is_portal_grant else False
        if not contact or not reason:
            return super()._message_failed_job()
        return _(
            "Portal access could not be granted to %(contact)s: %(reason)s",
            contact=contact.display_name,
            reason=reason,
        )
