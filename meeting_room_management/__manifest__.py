{
    'name': 'Meeting Room Management',
    'version': '1.0',
    'depends': ['base', 'hr', 'mail'],
    'assets': {
    'web.assets_backend': [
            'meeting_room_management/static/src/template_counter.js',
            'meeting_room_management/static/src/template_counter.xml',
        ],
    },
    'author': 'Ali Salman',
    'category': 'Tools',
    'description': 'Manage meeting rooms and bookings.',
    'data': [

        # Security
       'security/meeting_room_security.xml',
       'security/ir.model.access.csv',

       # Report
        'report/meetnig_report_template.xml',
        'report/meeting_report.xml',

       # Views
        'views/room_meeting_view.xml',
        'views/room_meeting_booking_view.xml',
        'views/room_meeting_facilities.xml',
        'views/email_booking_form.xml',
        'views/schedule_email_booking_remind.xml',
        'views/manager_approve_wizard_view.xml',
        'views/hr_employee.xml',
        'views/website_menu.xml',
        'views/website_booking_template.xml',
        'views/menu_items.xml',
    ],

    'installable': True,
    'application': True,
    'auto_install': False,
}

