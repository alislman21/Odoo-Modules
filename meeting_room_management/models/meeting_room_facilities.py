from odoo import models, fields

class Facilities(models.Model):
    _name = 'meeting.room.facilities'
    _description = 'Meeting Room Facilities'

    name = fields.Char(string='Facility Name', required=True)
    description = fields.Text(string='Description')

    