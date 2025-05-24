from odoo import models, fields, api

class GatePassWizard(models.TransientModel):
    _name = 'gate.pass.wizard'
    _description = 'Gate Pass Wizard'


    picking_id = fields.Many2one('stock.picking', string='Delivery Order')
    notes = fields.Text(string='Notes')
    date = fields.Datetime(string='Date')
    product_id = fields.Many2many('product.product', string='Products', compute="_compute_product_ids", store=True)
    partner_id = fields.Many2one('res.partner', string='Partner', compute="_compute_partner", store=True)
    product_qty = fields.Float(string='Total Quantity Done', compute="_compute_total_qty", store=True)
    gate_pass_code = fields.Char(string='Gate Pass Code', readonly=True)
    lot_id = fields.Char(string="Lot" , compute="_compute_lot_id")

    @api.depends('picking_id')
    def _compute_product_ids(self):
        for record in self:
            if record.picking_id:
                product_ids = record.picking_id.move_lines.mapped('product_id').ids
                record.product_id = [(6, 0, product_ids)]
            else:
                record.product_id = [(6, 0, [])]

    @api.depends('picking_id')
    def _compute_lot_id(self):
        for record in self:

            lot_names = record.picking_id.move_line_ids.mapped('lot_id.name')
            record.lot_id = ', '.join(lot_names) if lot_names else ''

    @api.depends('picking_id')
    def _compute_partner(self):
        for record in self:
            record.partner_id = record.picking_id.partner_id if record.picking_id else False

    @api.depends('picking_id')
    def _compute_total_qty(self):
        for record in self:
            total_qty = sum(record.picking_id.move_line_ids.mapped('qty_done')) if record.picking_id else 0.0
            record.product_qty = total_qty

    def action_confirm_gate_pass(self):
        self.ensure_one()
        sequence = self.env['ir.sequence'].next_by_code('gate.pass.sequence')
        self.gate_pass_code = sequence

        gate_pass = self.env['gate.pass'].create({
            'name': self.gate_pass_code,
            'picking_id': self.picking_id.id,
            'partner_id': self.partner_id.id,
            'product_ids': self.product_id.id,
            'product_qty': self.product_qty,
            'date': self.date or fields.Datetime.now(),
            'lot_id': self.lot_id,
            'notes': self.notes,
        })

        self.picking_id.message_post(body=f"<b>Gate Pass Created:</b> {self.gate_pass_code}")

        # Return to the picking form (optional)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'res_id': self.picking_id.id,
            'view_mode': 'form',
            'target': 'current',
        }