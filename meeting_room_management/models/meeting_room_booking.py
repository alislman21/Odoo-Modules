from odoo import api, models, fields
from odoo.exceptions import ValidationError
from datetime import datetime, date, time
import logging
_logger = logging.getLogger(__name__)

class MeetingRoomBooking(models.Model):
    _name = 'meeting.room.booking'
    _inherit= ['mail.thread', 'mail.activity.mixin'] # For Chatter
    _description = 'Meeting Room Booking Management'

    # day of week field with computed value api
    day_of_week = fields.Char(
        string='Day of Week',
        compute='_compute_day_of_week',
        store=True,
        tracking=True
    )

    start_time = fields.Datetime(string='Start Time', required=True)
    end_time = fields.Datetime(string='End Time', required=True)

    nb_of_hours = fields.Char(
        string='Number of Hours', 
        compute='_compute_nb_of_hours', 
        store=True,
        tracking=True
    )

    booked_by = fields.Many2one(
        'hr.employee',
        string='Booked By',
        tracking=True
    )


    room_id = fields.Many2one(
        'meeting.room', 
        string='Meeting Room', 
        required=True, 
        ondelete='cascade',
        tracking=True
    )


    attendees = fields.Integer(
        string='Number of Attendees',
        required=True,
        compute='_compute_attendees_nb',
        tracking=True
    )

    attendees_id = fields.Many2many(
        'hr.employee',
        string='Employee Attendees',
        required=True,
        tracking=True
    )

    status_booking_request = fields.Selection(
        [('pending', 'Pending'), ('approved', 'Approved'), ('cancelled', 'Cancelled')],
        string='Booking Status',
        default='pending',
        required=True,
        tracking=True
    )

    remarks = fields.Text(string="Manager Remarks")

    # -- depends section --
    # compute day of week from start_time
    @api.depends('start_time')
    def _compute_day_of_week(self):
        for record in self:
            if record.start_time:
                record.day_of_week = record.start_time.strftime('%A')
            else:
                record.day_of_week = ''

    # compute number of hours from start_time and end_time
    @api.depends('start_time', 'end_time')
    def _compute_nb_of_hours(self):
        for record in self:
            if record.start_time and record.end_time:
                difference = record.end_time - record.start_time
                record.nb_of_hours = str(difference.total_seconds() // 3600) + ' hours'
            else:
                record.nb_of_hours = ''

    @api.depends('attendees_id')
    def _compute_attendees_nb(self):
        for record in self:
            record.attendees = len(record.attendees_id)


    # -- constraint section --
    # constraint to ensure number of attendees does not exceed room capacity
    @api.constrains('attendees', 'room_id')
    def _check_attendees_limit(self):
        for record in self:
            if record.attendees > record.room_id.capacity:
                raise ValidationError("Number of attendees cannot exceed room capacity.")
            
    # 1- booking end time is after start time 
    @api.constrains('start_time', 'end_time')
    def _check_end_time_after_start_time(self):
        for record in self:
            if record.start_time >= record.end_time:
                raise ValidationError("End time must be after start time.")
            
    # 2- booking does not overlap with existing bookings
    @api.constrains('start_time')
    def _check_booking_not_in_past(self):
        for record in self:
            if record.start_time < fields.Datetime.now():
                raise ValidationError("Booking date cannot be in the past.")
            
    # 3- date of booking is not in the past
    @api.constrains('start_time', 'end_time', 'room_id')
    def _check_no_overlapping_bookings(self):
        for record in self:
            overlapping_bookings = self.search([
                ('room_id', '=', record.room_id.id),
                ('id', '!=', record.id),
                '|',
                    '&',
                        ('start_time', '<=', record.start_time),
                        ('end_time', '>', record.start_time),
                    '&',
                        ('start_time', '<', record.end_time),
                        ('end_time', '>=', record.end_time)
            ])
            if overlapping_bookings:
                raise ValidationError("This booking overlaps with an existing booking.")
            
    # 4- ensure room status is 'ready' for booking
    @api.constrains('room_id')
    def _check_room_status(self):
        for record in self:
            if record.room_id.status != 'ready':
                raise ValidationError("Room is not available for booking. Please check the room status.")
            
    # Button Actions
    def action_approver_button(self):

        self.ensure_one() 
        wizard_id = self.env['manager.approve.wizard'].create({
                'booking_id': self.id,
                
        })

        return {
                'name': 'Manager Approval',
                'type': 'ir.actions.act_window',
                'res_model': 'manager.approve.wizard',
                'view_mode': 'form',
                'view_form': 'form',
                'res_id': wizard_id.id, 
                'target': 'new', 
                'context': self.env.context, 
                                            
        }

            
    def action_cancelled_button(self):

         # check if the current account is a manager
        if not self.env.user.has_group('meeting_room_management.group_meeting_room_manager'):
            raise ValidationError("You do not have permission to approve a booking.")
        
        for record in self:
             if record.status_booking_request == 'pending':
                record.status_booking_request = 'cancelled'
                return True
             

    @api.model
    def create(self, vals_list):
        
        record = super().create(vals_list)

        # 2. Retrieve the email template.
        try:
            template = self.env.ref("meeting_room_management.email_booking_user")
        except ValueError:
            # Log an error or handle the missing template gracefully
            _logger.error("Email template 'meeting_room_management.email_booking_user' not found!")
            return record # Still return the created record

        # 3. Prepare email values (optional, if template already defines 'email_from')
        email_values = {'email_from': self.env.user.email}
        # 4. Send the email using the newly created record.
        template.send_mail(record.id, force_send=True, email_values=email_values)
        # 5. Return the newly created record.
        return record
        

    # -- Scheduled Actions --
    # This method is designed to be called by the cron job
    @api.model
    def _cron_send_attendance_reminders(self):
        # Get today's date
        today_date = date.today()
        
        # Create datetime objects for the start and end of today
        start_of_today = datetime.combine(today_date, time.min) # 00:00:00
        end_of_today = datetime.combine(today_date, time.max)   # 23:59:59.999999

        bookings_for_today = self.search([
            ('status_booking_request', '=', 'approved'),
            ('start_time', '>=', start_of_today),
            ('start_time', '<=', end_of_today),
        ])
        
        # Now call the main action method on the found records
        bookings_for_today.action_attendence_reminder()

    # This method sends the reminders. It should be called on a recordset.
    def action_attendence_reminder(self):
        for record in self:
            # Loop over attendees to send a personalized email to each
            for employee in record.attendees_id:
                try:
                    # The template is linked to the booking model, so we pass the booking's ID
                    template = record.env.ref("meeting_room_management.email_employee_remnd")
                except ValueError:
                    _logger.error("Email template 'meeting_room_management.email_employee_remnd' not found!")
                    continue
                
                # Check for a valid recipient email
                if not employee.work_email:
                    _logger.warning(f"No work email found for employee {employee.name}. Skipping reminder.")
                    continue
                    
                email_values = {
                    'email_from': record.booked_by.email,
                    'email_to': employee.work_email,
                }
                
                # The template model is meeting_room_booking, so pass record.id
                template.send_mail(record.id, force_send=True, email_values=email_values)
