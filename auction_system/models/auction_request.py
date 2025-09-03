from odoo import models, fields, api
from odoo.exceptions import ValidationError

class AuctionItemRequest(models.Model):
    _name = 'auction.item.request'
    _description = 'Auction Item Request'

    name = fields.Char(string='Item Name', required=True)
    categories = fields.Selection(
        [
            ('art', 'Art & Collectibles'), 
            ('furniture', 'Furniture'), 
            ('electronics', 'Electronics')
        ],
        string='Categories',
        required=True
    )
    request_maker = fields.Many2one('res.users', string='Request Maker', required=True, default=lambda self: self.env.user.id)
    description = fields.Text(string='Item Description')
    starting_price = fields.Float(string='Starting Price', required=True)

    req_auction_start = fields.Datetime(string='Auction start time')
    req_auction_end = fields.Datetime(string='Auction end time')
    
    image = fields.Binary(string="Image", attachment=True)
    
    req_status = fields.Selection(
        [
            ('waiting', 'Waiting'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ],
        string='Status',
        default='waiting',
        required=True
    )

    approved_date = fields.Datetime(string='Approved Date')
    created_date = fields.Datetime(string='Created Date', default=fields.Datetime.now)

    feedback = fields.Text(string='Feedback')

    @api.constrains('req_auction_end', 'req_auction_start')
    def _check_auction_dates(self):
        now = fields.Datetime.now()
        for record in self:
            if record.req_auction_start and record.req_auction_end:
                if record.req_auction_start < now:
                    raise ValidationError("Auction start time must be in the future.")
                if record.req_auction_start >= record.req_auction_end:
                    raise ValidationError("Auction start time must be before auction end time.")
    
    # send request email
    def send_request_email_user(self):
        template = self.env.ref('auction_system.email_request_notification')
        if template:
            template.send_mail(self.id, force_send=True)

    def send_request_email_manager(self):
        template = self.env.ref('auction_system.email_manager_approval_needed')
        if template:
            template.send_mail(self.id, force_send=True)

    
    def send_request_email_status(self):
        template = self.env.ref('auction_system.email_request_status_update')
        if template:
            template.send_mail(self.id, force_send=True)
