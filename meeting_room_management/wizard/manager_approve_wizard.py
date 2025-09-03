from odoo import fields, models
import logging
_logger = logging.getLogger(__name__)



class ManagerApproveWizard(models.TransientModel):
    _name = 'manager.approve.wizard'
    _description = 'Manager Approve Wizard'

    # Fields
    booking_id = fields.Many2one(
        'meeting.room.booking',
        string= 'Booking'
    )

    remark = fields.Text(string='Remark')


    # Methods
    def action_approve_booking(self):
        self.ensure_one()

        booking_record = self.booking_id

        if not booking_record:
            return {'type': 'ir.actions.act_window_close'}
            
        booking_record.write({
            'remarks': self.remark,
            'status_booking_request': 'approved'
        })
        
        try:
            template = self.env.ref("meeting_room_management.email_booking_manager")

            email_values = {
                'email_from': self.env.user.email,
            }
        
            # This line must be inside the try block
            template.send_mail(booking_record.id, force_send=True, email_values=email_values)
            
        except ValueError:
            _logger.error("Email template 'meeting_room_management.email_booking_manager' not found! Email not sent.")

        return {'type': 'ir.actions.act_window_close'}