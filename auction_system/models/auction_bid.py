from odoo import fields, models, api
from odoo.tools.misc import format_datetime


class AuctionBid(models.Model):
    _name = 'auction.bid'
    _description = 'Auction Bid'

    auction_item_id = fields.Many2one(
        'auction.item',
        string = 'Related auction item',
        required = True
    )

    bidder_id = fields.Many2one(
        'res.users',
        string = 'Who placed the bid',
        required = True,
        default=lambda self: self.env.user,
        readonly=True
    )

    bid_amount = fields.Float(string = 'Bid value', required = True)
    bid_time = fields.Datetime(
        string='Time of bid',
        readonly=True,
    )

    bid_time_formated = fields.Char(string='Formatted Time of Bid', compute='_compute_bid_time_formated')

    status = fields.Selection([
        ('won', 'Won'),
        ('lost', 'Lost'),
        ],
        required=True,
        default='lost'  
    )


    @api.depends('bid_time')
    def _compute_bid_time_formated(self):
        for rec in self:
            if not rec.bid_time:
                rec.bid_time_formated = ""
                continue

            tz = rec._context.get('tz') or rec.env.user.tz or 'UTC'
            local_dt = fields.Datetime.context_timestamp(rec, rec.bid_time)
            
            try:
                # Use localized datetime
                rec.bid_time_formated = format_datetime(
                    rec.env,
                    local_dt,
                    tz=tz,
                    dt_format="EEEE 'at' h:mm a",
                )
            except Exception:
                # Fallback
                rec.bid_time_formated = "{} at {}:{} {}".format(
                    local_dt.strftime("%A"),
                    local_dt.strftime("%I").lstrip('0'),
                    local_dt.strftime("%M"),
                    local_dt.strftime("%p"),
                )


    # Depends on bid_amount change
    @api.depends('bid_amount')
    def _onchange_bid_amount(self):
        for record in self:
            record.bid_time = fields.Datetime.now()
    
    @api.constrains('bid_amount')
    def _check_bid_amount(self):
        for record in self:
            if record.bid_amount <= 0:
                raise models.ValidationError("Bid amount must be positive.")
            elif record.bid_amount < record.auction_item_id.current_price:
                raise models.ValidationError("Bid amount must be greater than the current price.")
            else:
                record.auction_item_id.current_price = record.bid_amount

    

