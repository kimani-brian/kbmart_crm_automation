from datetime import timedelta
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    last_interaction_date = fields.Date(
        string='Last Activity Date',
        readonly=True,
        copy=False,
        help='Date when an activity was last scheduled or completed.'
    )
    
    days_idle = fields.Integer(
        string='Days Idle',
        compute='_compute_days_idle',
        store=True,
        help='Number of days since the last interaction on this deal.'
    )

    @api.depends('last_interaction_date', 'create_date')
    def _compute_days_idle(self):
        today = fields.Date.today()
        for lead in self:
            ref_date = lead.last_interaction_date or (lead.create_date.date() if lead.create_date else today)
            lead.days_idle = (today - ref_date).days

    def write(self, vals):
        # Capture old stage names before saving
        old_stages = {lead.id: lead.stage_id.name for lead in self} if 'stage_id' in vals else {}
        res = super(CrmLead, self).write(vals)

        if 'stage_id' in vals:
            for lead in self:
                new_stage = (lead.stage_id.name or '').lower()
                old_stage = (old_stages.get(lead.id) or '').lower()

                # Rule 1: Prevent marking as 'Won' if there are overdue activities
                if new_stage == 'won':
                    overdue = lead.activity_ids.filtered(lambda a: a.date_deadline < fields.Date.today())
                    if overdue:
                        raise UserError(_(
                            "Cannot mark deal as Won! You have %s overdue activity/activities. "
                            "Please complete or reschedule them first.", len(overdue)
                        ))

                # Rule 2: Auto-create activity when entering 'Wholesale Quote Sent' or 'Quotation'
                if ('quote' in new_stage or 'quotation' in new_stage) and not ('quote' in old_stage or 'quotation' in old_stage):
                    lead._auto_create_activity(
                        'kbmart_crm_automation.mail_act_bulk_quote_followup', 
                        days=2, 
                        note=_("Follow up on the sent wholesale quote and discuss volume discounts.")
                    )

                # Rule 3: Auto-create activity when entering 'Negotiation'
                elif 'negotiation' in new_stage and 'negotiation' not in old_stage:
                    lead._auto_create_activity(
                        'kbmart_crm_automation.mail_act_credit_terms_review', 
                        days=1, 
                        note=_("Negotiate credit terms, payment schedules, and minimum order quantities.")
                    )

        return res

    def _auto_create_activity(self, xml_id, days=1, note=''):
        """Helper method to generate an activity without duplicates."""
        self.ensure_one()
        act_type = self.env.ref(xml_id, raise_if_not_found=False)
        if act_type:
            existing = self.activity_ids.filtered(lambda a: a.activity_type_id == act_type and a.date_deadline >= fields.Date.today())
            if not existing:
                self.env['mail.activity'].create({
                    'res_model_id': self.env['ir.model']._get('crm.lead').id,
                    'res_id': self.id,
                    'activity_type_id': act_type.id,
                    'summary': act_type.name,
                    'note': note,
                    'date_deadline': fields.Date.today() + timedelta(days=days),
                    'user_id': self.user_id.id or self.env.uid,
                })
                self.last_interaction_date = fields.Date.today()

    def action_quick_schedule_sample(self):
        """Action button to schedule a Sample Delivery directly from the form header."""
        self.ensure_one()
        self._auto_create_activity(
            'kbmart_crm_automation.mail_act_sample_delivery', 
            days=1, 
            note=_("Prepare and dispatch product samples for wholesale inspection.")
        )