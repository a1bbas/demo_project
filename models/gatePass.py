from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, AccessError

class GatePass(models.Model):
    _name = 'gate.pass'
    _description = 'Gate Pass'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Gate Pass Code', required=True, readonly=True, default='New')
    picking_id = fields.Many2many('stock.picking', string='Delivery Order', required=True)
    partner_id = fields.Many2one('res.partner', string='Partner', required=True)
    date = fields.Datetime(string='Date', default=fields.Datetime.now)
    notes = fields.Text(string="Notes")

    line_ids = fields.One2many('gate.pass.line', 'gate_pass_id', string='Gate Pass Lines')

    approved = fields.Boolean(string="Approved", default=False, tracking=True)

    total_quantity = fields.Float(
        string='Total Quantity',
        compute='_compute_total_quantity',
        store=True
    )

    @api.depends('line_ids.quantity_manual')
    def _compute_total_quantity(self):
        for record in self:
            record.total_quantity = sum(line.quantity_manual for line in record.line_ids)

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('gate.pass.sequence') or 'New'
        return super(GatePass, self).create(vals)



    def action_approve_gate_pass(self):
        config = self.env['ir.config_parameter'].sudo()
        min_qty = float(config.get_param('gate_pass.gate_pass_max_amount', default=0.0))

        for record in self:
            if record.total_quantity <= min_qty:
                # Quantity below threshold, approve automatically or allow
                record.approved = True
            else:
                # Quantity above threshold, check if user is Administrator
                if not self.env.user.has_group('base.group_system'):
                    raise AccessError(_("You must be an Administrator to approve a Gate Pass exceeding the maximum quantity."))
                record.approved = True



class GatePassLine(models.Model):
    _name = 'gate.pass.line'
    _description = 'Gate Pass Line'

    gate_pass_id = fields.Many2one('gate.pass', string='Gate Pass', required=True, ondelete='cascade')
    mo_ref = fields.Many2one('mrp.production', string='MO Reference', required=True)
    product_id = fields.Many2one('product.product', string='Product', required=True)
    quantity_manual = fields.Float(string='Quantity', required=True)


    @api.onchange('mo_ref')
    def _onchange_mo_ref(self):
        if self.mo_ref:
            self.product_id = self.mo_ref.product_id
        else:
            self.product_id = False

    @api.model
    def create(self, vals):
        if not vals.get('product_id') and vals.get('mo_ref'):
            mo = self.env['mrp.production'].browse(vals['mo_ref'])
            if mo.exists():
                vals['product_id'] = mo.product_id.id
        return super(GatePassLine, self).create(vals)
