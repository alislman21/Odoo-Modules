from odoo import http
from odoo.http import request

class booking_controller(http.Controller):

    # Render to the booking template
    @http.route('/book_meeting', type='http', auth='public', website=True)
    def booking_page(self, **kwargs):
        return request.render('meeting_room_management.booking_form_page')



    @http.route('/website/booking/submit', type='http', auth='public', website=True, csrf=True)
    def submit_booking_form(self, **post):
        # Helper to convert browser datetime-local to Odoo datetime string
        def to_odoo_datetime(s):
            if not s:
                return False
            s = s.replace('T', ' ')
            # if browser gives YYYY-MM-DD HH:MM (len 16), add seconds
            if len(s) == 16:
                s = s + ':00'
            return s

        # Read basic fields
        start_time = to_odoo_datetime(post.get('start_time'))
        end_time = to_odoo_datetime(post.get('end_time'))
        room_id = post.get('room_id')

        # Booked_by: prefer posted value, otherwise try matching current user -> employee
        booked_by = post.get('booked_by')
        if booked_by and booked_by.isdigit():
            booked_by_id = int(booked_by)
        else:
            emp = request.env['hr.employee'].sudo().search([('user_id', '=', request.session.uid)], limit=1)
            booked_by_id = emp.id if emp else False

        # Attendees: read ALL selected checkboxes
        attendees_raw = post.get('attendees_id', [])
        attendees_ids = [int(a) for a in attendees_raw if a and a.isdigit()]

        # Server-side validation: your model requires attendees_id, start/end, room etc.
        if not attendees_ids:
            return request.render('meeting_room_management.booking_form_page', {
                'error': 'Please select at least one attendee.',
            })

            # Prepare values (many2many uses (6, 0, [ids]))
        vals = {
            'start_time': start_time,
            'end_time': end_time,
            'room_id': int(room_id) if room_id and room_id.isdigit() else False,
            'booked_by': booked_by_id,
            'attendees_id': [(6, 0, attendees_ids)],
        }

        # Create record
        request.env['meeting.room.booking'].sudo().create(vals)

        # Redirect / show success
        return request.redirect('/odoo/website')






