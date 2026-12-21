from odoo import models, fields, api
from odoo.exceptions import UserError


class GatePassWizard(models.TransientModel):
    _name = 'gate.pass.wizard'
    _description = 'Gate Pass Wizard'

    picking_ids = fields.Many2many('stock.picking', string='Delivery Orders')
    notes = fields.Text(string='Notes')
    date = fields.Datetime(string='Date')
    product_id = fields.Many2many('product.product', string='Products', compute="_compute_product_ids", store=True)
    partner_id = fields.Many2many('res.partner', string='Partners', compute="_compute_partner", store=True)
    product_qty = fields.Float(string='Total Quantity Done', compute="_compute_total_qty", store=True)
    gate_pass_code = fields.Char(string='Gate Pass Code', readonly=True)
    lot_id = fields.Char(string="Lot", compute="_compute_lot_id", store=False)

    @api.depends('picking_ids')
    def _compute_product_ids(self):
        for record in self:
            product_ids = record.picking_ids.mapped('move_lines.product_id').ids
            record.product_id = [(6, 0, product_ids)] if product_ids else [(6, 0, [])]

    @api.depends('picking_ids')
    def _compute_lot_id(self):
        for record in self:
            lot_names = record.picking_ids.mapped('move_line_ids.lot_id.name')
            record.lot_id = ', '.join(filter(None, lot_names)) if lot_names else ''

    @api.depends('picking_ids')
    def _compute_partner(self):
        for record in self:
            partners = record.picking_ids.mapped('partner_id').ids
            record.partner_id = [(6, 0, partners)] if partners else [(6, 0, [])]

    @api.depends('picking_ids')
    def _compute_total_qty(self):
        for record in self:
            total_qty = sum(record.picking_ids.mapped('move_line_ids.qty_done'))
            record.product_qty = total_qty

    def action_confirm_gate_pass(self):
        self.ensure_one()

        if not self.picking_ids:
            raise UserError("Please select at least one Delivery Order.")

        sequence = self.env['ir.sequence'].next_by_code('gate.pass.sequence')
        self.gate_pass_code = sequence

        gate_pass = self.env['gate.pass'].create({
            'name': self.gate_pass_code,
            'picking_ids': [(6, 0, self.picking_ids.ids)],
            'partner_ids': [(6, 0, self.partner_id.ids)],
            'product_ids': [(6, 0, self.product_id.ids)],
            'product_qty': self.product_qty,
            'date': self.date or fields.Datetime.now(),
            'lot_id': self.lot_id,
            'notes': self.notes,
        })

        # Post a message on each picking
        for picking in self.picking_ids:
            picking.message_post(body=f"<b>Gate Pass Created:</b> {self.gate_pass_code}")

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'res_id': self.picking_ids[0].id,  # redirect to first picking
            'view_mode': 'form',
            'target': 'current',
        }
