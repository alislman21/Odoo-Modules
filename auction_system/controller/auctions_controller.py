from odoo import http, fields
from datetime import datetime
import json
import base64

class AuctionWebsite(http.Controller):

    @http.route('/auctions', type='http', auth='public', website=True)
    def auction_page(self, category=None, search=None, **kw):
        domain = []

        # Filter by category
        if category:
            domain.append(('categories', '=', category))

        # Filter by search query
        if search:
            domain.append(('name', 'ilike', search))

        auctions = http.request.env['auction.item'].sudo().search(domain)
        active_auctions_number = len(auctions.filtered(lambda a: a.status == 'active'))

        # bids count
        bid_count = http.request.env['auction.bid'].sudo().search_count([]) or 0

        won_bids = http.request.env['auction.bid'].sudo().search([('status', '=', 'won')])
        total_won_bids_value = sum(bid.bid_amount for bid in won_bids) or 0.0

        return http.request.render('auction_system.auction_page', {
            'auctions': auctions,
            'active_auctions_number': active_auctions_number,
            'selected_category': category,
            'search_query': search or '',
            'bid_count': bid_count,
            'total_won_bids_value': total_won_bids_value
        })


    # Place a new bid on an auction item
    @http.route('/auction/<int:auction_id>/bid', type='http', auth='user', methods=['POST'], csrf=False, website=True)
    def new_bid_auction(self, auction_id, **kw):
        try:
            data = json.loads(http.request.httprequest.data)
            bid_amount = float(data.get('bid_amount', 0.0))
        except Exception:
            return http.request.make_response(
                json.dumps({'status': 'error', 'message': 'Invalid data'}),
                headers=[('Content-Type', 'application/json')]
            )

        auction = http.request.env['auction.item'].sudo().browse(auction_id)
        if auction and auction.exists() and auction.status == 'active':
            new_bid = http.request.env['auction.bid'].sudo().create({
                'auction_item_id': auction_id,
                'bid_amount': bid_amount,
                'bidder_id': http.request.env.user.id,
                'bid_time': fields.Datetime.now()
            })

            if new_bid:
                auction.sudo().write({
                    'current_price': bid_amount,
                    'number_of_bids': auction.number_of_bids + 1
                })
                return http.request.make_response(
                    json.dumps({'status': 'success'}),
                    headers=[('Content-Type', 'application/json')]
                )

        return http.request.make_response(
            json.dumps({'status': 'error'}),
            headers=[('Content-Type', 'application/json')]
        )


    # Auction details page
    @http.route('/auction/details/<int:auction_id>', type='http', auth='public', website=True)
    def auction_details(self, auction_id):
        auction = http.request.env['auction.item'].sudo().browse(auction_id)
        if auction:
            # Get unique bidders
            unique_bidders = auction.bid_ids.mapped('bidder_id')
            unique_bidders_count = len(unique_bidders)
            # update view count
            auction.sudo().write({'how_many_watched': auction.how_many_watched + 1})
            return http.request.render('auction_system.bid_page', {
                'auction': auction,
                'unique_bidders_count': unique_bidders_count
            })
        return http.request.render('auction_system.404')


    # Create Auction Page
    @http.route('/auction-form', type='http', auth='user', website=True)
    def create_auction_page(self, **kw):
        return http.request.render('auction_system.create_auction_page', {})


    # Create Auction Submit
    @http.route('/requests/approve/<int:request_id>', type='http', auth='user', website=True, csrf=True)
    def create_new_auction(self, request_id, **kw):
        auction_request = http.request.env['auction.item.request'].sudo().browse(request_id)
        # Handle datetime fields
    
        # Prepare auction data
        auction_data = {
            'name': auction_request.name,
            'description': auction_request.description,
            'categories': auction_request.categories,
            'image': auction_request.image,
            'starting_price': auction_request.starting_price,
            'auction_start': auction_request.req_auction_start,
            'auction_end': auction_request.req_auction_end,
            'status': 'active',
            'auction_maker': auction_request.request_maker.id
        }

        # Create record
        new_auction = http.request.env['auction.item'].sudo().create(auction_data)
        if new_auction:
            auction_request.sudo().write(
            {
                'req_status': 'approved',
                'approved_date': fields.Datetime.now()
            })
            http.request.env['auction.item.request'].sudo().browse(auction_request.id).send_request_email_status()
            return http.request.redirect('/auction/details/{}'.format(new_auction.id))
        return http.request.render('auction_system.create_auction_page', {'error': 'Failed to create auction'})
    

    @http.route('/requests/reject/<int:request_id>', type='http', auth='user', website=True, methods=['POST'], csrf=False)
    def reject_auction_request(self, request_id, **kw):
        auction_request = http.request.env['auction.item.request'].sudo().browse(request_id)
        if auction_request.exists():
            auction_request.write({
                'req_status': 'rejected',
                'feedback': kw.get('feedback', '').strip()
            })
            auction_request.send_request_email_status()
            return http.request.redirect('/manage-requests')
        return http.request.render('auction_system.404')



