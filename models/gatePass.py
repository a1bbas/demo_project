from odoo import models,fields,api

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    has_gate_pass = fields.Boolean(
        string='Has Gate Pass',
        compute='_compute_has_gate_pass',
        store=True,
    )

    @api.depends('gate_pass_ids')
    def _compute_has_gate_pass(self):
        for picking in self:
            picking.has_gate_pass = bool(picking.gate_pass_ids)

    gate_pass_ids = fields.One2many(
        'gate.pass',
        'picking_id',
        string='Gate Passes',
    )

    def action_open_gate_pass_wizard(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Gate Pass',
            'res_model': 'gate.pass.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_picking_id': self.id,
            },
        }


class GatePass(models.Model):
    _name = 'gate.pass'
    _description = 'Gate Pass'

    _inherit = ['mail.thread', 'mail.activity.mixin']

    state = fields.Selection([
        ('waiting_approval', 'Waiting Approval'),
        ('approved', 'Approved')
    ], string='Status', default='waiting_approval', readonly=True, tracking=True)

    approval_status = fields.Boolean(string='Approved', default=False , tracking=True)

    name = fields.Char(string='Gate Pass Code', required=True, readonly=True, default='New')
    picking_id = fields.Many2one('stock.picking', string='Delivery Order')
    partner_id = fields.Many2one('res.partner', string='Partner')
    product_ids = fields.Many2one('product.product', string='Product')
    product_qty = fields.Float(string='Total Quantity Done', store=True)
    date = fields.Datetime(string='Date')
    notes = fields.Text(string='Notes')
    lot_id = fields.Char(string="Lot" )

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('gate.pass.sequence') or 'New'
        return super(GatePass, self).create(vals)


    @api.model
    def action_print_gate_pass(self):
        # This will trigger the report generation
        return self.env.ref('bulk_product_updater.report_gate_pass').report_action(self)

    def action_approve(self):
        self.write({
            'state': 'approved',
            'approval_status': True
        })
        return True

    # Method to reject the order
    def action_reject(self):
        self.write({
            'state': 'draft',
            'approval_status': False
        })

    can_user_approve = fields.Boolean(
        string='Can User Approve',
        compute='_compute_can_user_approve',
        store=False
    )

    @api.depends('product_qty', 'state')
    def _compute_can_user_approve(self):
        max_amount = float(
            self.env['ir.config_parameter'].sudo().get_param('bulk_product_updater.gate_pass_max_amount', default='0'))
        inventory_admin_group = self.env.ref('stock.group_stock_manager')
        for record in self:
            user = self.env.user
            record.can_user_approve = (
                    (user in inventory_admin_group.users or record.product_qty <= max_amount) and
                    record.state == 'waiting_approval'  # Only show button in waiting_approval state
            )
