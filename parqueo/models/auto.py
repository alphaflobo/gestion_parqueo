from odoo import models, fields, api

class ParqueoAuto(models.Model):
    _name = "parqueo.auto"
    _description = "Auto"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _rec_name = "placa"

    placa = fields.Char(string="Placa", required=True, tracking=True)
    modelo = fields.Char(string="Modelo", tracking=True)
    propietario_id = fields.Many2one('res.partner', string="Propietario", tracking=True)
    #parqueado = fields.Boolean(string="Activo", default=True, tracking=True)

    _sql_constraints = [
        ('placa_unique', 'unique(placa)', 'La placa debe ser única.'),
    ]

    @api.model
    def create(self, vals):
        record = super().create(vals)
        if record.propietario_id and not record.propietario_id.es_cliente:
            record.propietario_id.sudo().write({'es_cliente': True})
        return record
