from odoo import fields, models

class HrEmployee(models.Model):
    _inherit="hr.employee"

    booking_id = fields.One2many(
        'meeting.room.booking',
        'booked_by',
        string="Bookings"
    )
