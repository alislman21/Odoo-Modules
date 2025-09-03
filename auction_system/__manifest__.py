{
    'name': 'Auction System',
    'version': '1.0',
    'depends': ['base', 'website'],
    'assets': {
       
        'web.assets_frontend': [
            'auction_system/static/src/js/bid_template_page.js',
            'auction_system/static/src/js/feedback_form.js',
        ]
    },

    'author': 'Ali Salman',
    'category': 'Tools',
    'description': 'Auction System',
    'data': [
        'security/auction_system_security.xml',
        'security/ir.model.access.csv',
        
        # Website
        'views/website/auctions_page.xml',
        'views/website/website_auction_menu.xml',
        'views/website/bid_page.xml',
        'views/website/my_bid_page.xml',
        'views/website/user_profile_page.xml',
        'views/website/auctions_requests_list.xml',
        'views/website/create_auction_request.xml',
        'views/website/auction_request_form.xml',
        'views/website/manage_requests.xml',

        #mail
        'views/mail_view/auction_winner_mail.xml',
        'views/mail_view/auction_request.xml',
        # Views
        'views/auction_items_view.xml',
        # Wizard
        'wizard/bid_wizard/bid_wizard.xml',

        # Data
        'data/auction_cron.xml',
    ],

    'installable': True,
    'application': True,
    'auto_install': False,
}