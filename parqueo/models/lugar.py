from odoo import models, fields, api
from odoo.exceptions import UserError

class ParqueoLugar(models.Model):
    _name = "parqueo.lugar"
    _description = "Lugar de Parqueo"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _rec_name = "nombre"

    nombre = fields.Char(string="Nombre", required=True, tracking=True)
    tarifa_por_hora = fields.Float(string="Tarifa x hora", required=True, default=0.0, tracking=True)
    esta_libre = fields.Boolean(string="Libre", compute='_compute_esta_libre', store=True, tracking=True)
    transaccion_actual_id = fields.Many2one('parqueo.transaccion', string="Transacción actual", ondelete='cascade', tracking=True)

    _sql_constraints = [
        ('nombre_unique', 'unique(nombre)', 'El nombre del lugar debe ser único.'),
    ]

    @api.depends('transaccion_actual_id', 'transaccion_actual_id.estado')
    def _compute_esta_libre(self):
        for rec in self:
            rec.esta_libre = not (rec.transaccion_actual_id and rec.transaccion_actual_id.estado == 'ocupado')


    def _esta_libre(self):
        for lugar in self:
            if not lugar.esta_libre:
                raise UserError("El lugar %s no está libre." % lugar.nombre)

