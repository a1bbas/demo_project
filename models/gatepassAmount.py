# models/res_config_settings.py

from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    gate_pass_max_amount = fields.Float(string="Maximum Quantity", config_parameter="gate_pass.gate_pass_max_amount")
