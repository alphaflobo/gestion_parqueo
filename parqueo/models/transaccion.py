from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ParqueoTransaccion(models.Model):
    _name = "parqueo.transaccion"
    _description = "Transacción de Parqueo"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _rec_name = "nombre"

    nombre = fields.Char(string="Referencia", readonly=True)
    auto_id = fields.Many2one('parqueo.auto', string="Auto", required=True, ondelete="cascade", tracking=True)
    lugar_id = fields.Many2one('parqueo.lugar', string="Lugar", required=True, tracking=True, domain=[('esta_libre', '=', True)])
    propietario_id = fields.Many2one('res.partner', string="Cliente", related='auto_id.propietario_id', store=True, tracking=True)
    check_in = fields.Datetime(string="Hora entrada", default=fields.Datetime.now, tracking=True)
    check_out = fields.Datetime(string="Hora salida", default=fields.Datetime.now, tracking=True)
    duracion_horas = fields.Float(string="Horas", compute='_compute_duracion', store=True, tracking=True)
    cantidad = fields.Monetary(string="Importe", compute='_compute_cantidad', store=True, tracking=True)
    #multa = fields.Monetary(String="Multa", compute='_compute_multa', store=True, tracking=True);
    currency_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id, tracking=True)
    estado = fields.Selection([('borrador','Borrador'),('ocupado','En Parqueo'),('hecho','Finalizado')], default='borrador', string="Estado", tracking=True)

    _sql_constraints = [
        ('unique_auto_open', 'unique(auto_id, estado)', 'El auto ya tiene una transacción abierta.'),
    ]

    @api.model
    def create(self, vals):
        vals['nombre'] = self.env['ir.sequence'].next_by_code('parqueo.transaccion') or 'N/A'
        tx = super().create(vals)
        return tx

    @api.depends('check_in','check_out')
    def _compute_duracion(self):
        for rec in self:
            if rec.check_in and rec.check_out:
                diff = fields.Datetime.to_datetime(rec.check_out) - fields.Datetime.to_datetime(rec.check_in)
                rec.duracion_horas = round(diff.total_seconds() / 3600.0, 2)
            else:
                rec.duracion_horas = 0.0


    @api.depends('duracion_horas','lugar_id.tarifa_por_hora')
    def _compute_cantidad(self):
        for rec in self:
            tarifa = rec.lugar_id.tarifa_por_hora or 0.0
            rec.cantidad = round(rec.duracion_horas * tarifa, 0)


    def action_checkin(self):
        for rec in self:
            lugar = rec.lugar_id
            if lugar.transaccion_actual_id and lugar.transaccion_actual_id.estado == 'ocupado':
                raise UserError("El lugar %s ya está ocupado." % lugar.nombre)
            rec.check_in = fields.Datetime.now()
            if rec.check_out < rec.check_in:
                raise UserError("La fecha de salida (chek out) deber posterior la fecha de entrada'.")
            rec.estado = 'ocupado'
            lugar.transaccion_actual_id = rec

    def action_checkout(self):
        for rec in self:
            if rec.estado != 'ocupado':
                raise UserError("La transacción no está en estado 'ocupado'.")
            rec.check_out = fields.Datetime.now()
            rec._compute_duracion()
            rec._compute_cantidad()
            rec.estado = 'hecho'
            rec.lugar_id.transaccion_actual_id = False


