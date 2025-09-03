from odoo import fields, models

class BidWizard(models.TransientModel):
    _name = 'bid.wizard'
    _description = 'Bid Wizard'

    auction_item_id = fields.Many2one(
        'auction.item',
        string='Auction Item',
        required=True
    )
    bid_amount = fields.Float(string='Bid Amount', required=True)

    bidder_id = fields.Many2one(
        'res.users',
        string = 'Who placed the bid',
        required = True,
        default=lambda self: self.env.user,
        readonly=True
    )

    bid_time = fields.Datetime(
        string='Time of bid',
        readonly=True,
    )

    # Methods to create new bid from wizard
    def action_place_bid(self):
        self.ensure_one()
        self.bid_time = fields.Datetime.now()
        self.env['auction.bid'].create({
            'auction_item_id': self.auction_item_id.id,
            'bid_amount': self.bid_amount,
            'bidder_id': self.bidder_id.id,
            'bid_time': self.bid_time,
        })