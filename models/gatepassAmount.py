# models/res_config_settings.py

from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    gate_pass_max_amount = fields.Float(string="Maximum Allowed Gate Pass Quantity", config_parameter="bulk_product_updater.gate_pass_max_amount")
