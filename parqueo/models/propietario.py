from odoo import models, fields

class ResPartner(models.Model):
    _inherit = "res.partner"

    autos_ids = fields.One2many('parqueo.auto', 'propietario_id', string="Autos")
    es_cliente = fields.Boolean(string="Cliente de Parqueo", default=False)
