from odoo import fields, models, api
from odoo.exceptions import ValidationError
from odoo.tools import format_datetime

class AuctionItem(models.Model):
    _name='auction.item'
    _description='Auction Model'

    # Base fields
    name = fields.Char(string='Item Name', required=True)
    auction_maker = fields.Many2one('res.users', string='Auction Maker', required=True, default=lambda self: self.env.user)
    description = fields.Text(string='Item details')
    starting_price = fields.Float(string='Base price', required=True)

    current_price = fields.Float(
        string='Current highest bid',
        default=lambda self: self.starting_price
    )

    
    image = fields.Binary(string="Image", attachment=True)
    # Time fields
    auction_start = fields.Datetime(string='Auction start time')
    auction_end = fields.Datetime(string='Auction end time')
    time_remaining = fields.Integer(string='Time remaining', compute='_compute_time_remaining', store=True)

    status = fields.Selection(
        [('draft', 'Draft'), ('active', 'Active'), ('ended', 'Ended')],
        string='Item status',
        default='draft',
        required=True,
    )

    winner_id = fields.Many2one(
        'res.users',
        string = 'Winner'
    )

    bid_ids = fields.One2many(
        'auction.bid',
        'auction_item_id', 
        string = 'All bids'
    )

    # New fields 
    categories = fields.Selection(
        [
            ('art', 'Art & Collectibles'), 
            ('furniture', 'Furniture'), 
            ('electronics', 'Electronics')
        ],
        string='Categories',
        required=True
    )

    number_of_bids = fields.Integer(default=0)

    end_formatted = fields.Char(string='End time formatted', compute='_compute_end_formatted')
    how_many_watched = fields.Integer(string='Number of watchers', default=0)

    
    @api.depends('auction_end')
    def _compute_end_formatted(self):
        for rec in self:
            if not rec.auction_end:
                rec.end_formatted = ""
                continue

            # Prefer locale-aware formatting (Babel)
            tz = rec._context.get('tz') or rec.env.user.tz or 'UTC'
            try:
                rec.end_formatted = format_datetime(
                    rec.env,
                    rec.auction_end,
                    tz=tz,
                    dt_format="EEEE 'at' h:mm a",  # e.g. Monday at 9:00 AM
                )
            except Exception:
                # Fallback: convert to user TZ then strftime
                local_dt = fields.Datetime.context_timestamp(rec, rec.auction_end)
                rec.end_formatted = "{} at {}:{} {}".format(
                    local_dt.strftime("%A"), # day 
                    local_dt.strftime("%I").lstrip('0'),  # cross-platform: remove leading 0
                    local_dt.strftime("%M"), # minutes
                    local_dt.strftime("%p"), #AM or PM
                )


    @api.model
    def create(self, vals):
        if 'current_price' not in vals and 'starting_price' in vals:
            vals['current_price'] = vals['starting_price']
        return super().create(vals)

    # constraints
    # starting_price must be positive
    @api.constrains('starting_price')
    def _check_starting_price(self):
        for record in self:
            if record.starting_price <= 0:
                raise ValidationError("Starting price must be positive.")

    @api.constrains('current_price')
    def _check_current_price_gt_starting_price(self):
        for record in self:
            if record.current_price < record.starting_price:
                raise ValidationError("Current price must be greater than or equal to the starting price.")

    # Compute time remaining
    def _compute_time_remaining(self):
        now = fields.Datetime.now()
        for record in self:
            if record.auction_end:
                time_diff = record.auction_end - now
                record.time_remaining = int(time_diff.total_seconds() // 3600)
                if record.time_remaining < 0:
                    record.time_remaining = 0
            else:
                record.time_remaining = 0


    # Scheduled Actions
    # Check expired auctions
    def _check_expired_auctions(self):
        now = fields.Datetime.now()
        expired_auctions = self.search([
            ('auction_end', '<', now),
            ('status', '=', 'active')
        ])

        for auction in expired_auctions:
            auction.status = 'ended'
            for bids in auction.bid_ids:
                if bids.bid_amount == auction.current_price:
                    auction.winner_id = bids.bidder_id
                    bids.status = 'won'
                else:
                    bids.status = 'lost'

            if auction.winner_id:
                auction._send_email_to_winner(auction.winner_id)

    # Check time remaining for active auctions
    def _check_time_remaining(self):
        now = fields.Datetime.now()

        active_auctions = self.search([
            ('auction_end', '>', now),
            ('status', '=', 'active')           
        ])

        for auction in active_auctions:
            time_diff = auction.auction_end - now
            auction.time_remaining = int(time_diff.total_seconds() // 3600)

    @api.onchange('auction_start', 'auction_end')
    def _onchange_auction_dates(self):
        now = fields.Datetime.now()
        if self.auction_end and self.auction_end < now:
            self.status = 'ended'

    # Email notification for the winner
    def _send_email_to_winner(self, winner):
        template = self.env.ref('auction_system.email_winner_auction')
        if template:
            template.send_mail(self.id, force_send=True)
