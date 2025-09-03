from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime
from dateutil.relativedelta import relativedelta


class MeetingRoom(models.Model):
    _name = 'meeting.room'
    _description = 'Meeting Room Management'

    name = fields.Char(string='Room Name', required=True)
    room_code = fields.Char(string='Room Code', required=True, unique=True)
    capacity = fields.Integer(string='Capacity', required=True)
    manager_id = fields.Many2one('res.users', string='Manager', required=True)
    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self: self.env.company)
    image = fields.Binary(string='Room Image')
    description = fields.Text(string='Description')

    # Smart button
    booking_count = fields.Integer(
        string= "Today's Booking",
        compute= 'booking_counter',
        default= 0
    )

    status = fields.Selection(
        [('ready', 'Ready'), ('maintenance', 'Under Maintenance')],
        string='Status',
        default='ready',
        required=True
    )

    # Facilities available in the meeting room
    facilities = fields.Many2many('meeting.room.facilities', string='Facilities')


    # -- constraints section --
    # constraint to ensure room capacity is a positive integer
    @api.constrains('capacity')
    def _check_capacity_positive(self):
        for record in self:
            if record.capacity <= 0:
                raise ValidationError("Room capacity must be a positive integer.")
    
    def on_book_now(self):
        return {
            'type': 'ir.actions.act_window',
            'name': f"Book {self.name}",
            'res_model': 'meeting.room.booking',
            'view_mode': 'form',
            'target': 'current',
            'context': {
                'default_room_id': self.id,
            }
        }
    
    # smartbutton methods
    # method 1 -- compute/increase the counter 
    def booking_counter(self):
        for record in self:

            today = fields.Date.today()
            tomorrow = today + relativedelta(days=1)

            record.booking_count = self.env['meeting.room.booking'].search_count([
                ('start_time', '>=', today),
                ('start_time', '<', tomorrow),
            ])

    # method 2 -- click button to diplay the bookings
    def todays_booking(self):
        self.ensure_one()
        today = fields.Date.today()
        tomorrow = today + relativedelta(days=1)
        return {
            'type': 'ir.actions.act_window',
            'name': 'Todays booking',
            'view_mode': 'list,form',
            'res_model': 'meeting.room.booking',
            'domain': [
                ('room_id', '=', self.id),
                ('start_time', '>=', fields.Datetime.to_string(today)),
                ('start_time', '<', fields.Datetime.to_string(tomorrow)),
            ],
            'context': {'create': False}
        }
    
    
            
