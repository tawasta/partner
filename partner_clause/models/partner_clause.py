from odoo import fields, models


class PartnerClause(models.Model):
    _name = "partner.clause"

    name = fields.Char()
    clause = fields.Text(help="This is added to text-field.")
    used_for = fields.Selection(
        [("sale", "Sale"), ("purchase", "Purchase"), ("invoice", "Invoice")],
        default=False,
        copy=False,
        help=("Select where this clause is being used."),
    )
