from odoo import http
import logging

_logger = logging.getLogger(__name__)

class MyBids(http.Controller):

    @http.route('/my-bids', type='http', auth='user', website=True)
    def my_bids(self, status=None, search=None, **kw):
        domain = [('bidder_id', '=', http.request.env.user.id)]

        # Apply status filter if selected
        if status:
            domain.append(('status', '=', status))

        # Apply search filter if given
        if search:
            domain.append(('auction_item_id.name', 'ilike', search))  # search by auction name

        user_bids = http.request.env['auction.bid'].sudo().search(
            domain,
            order="id desc"
        )

        # Filter won and lost bids
        won_bids = user_bids.filtered(lambda b: b.status == 'won')
        lost_bids = user_bids.filtered(lambda b: b.status == 'lost')
        unique_lost_bids = lost_bids.mapped('auction_item_id') 

        # calculate the total amount of won bids 
        total_amount = sum(bid.bid_amount for bid in won_bids) or 0

        return http.request.render('auction_system.my_bids_page', {
            'bids': user_bids,
            'selected_status': status,
            'search_query': search or '',
            'won_bids_count': len(won_bids),
            'lost_bids_count': len(unique_lost_bids) or 0,
            'total_amount': total_amount
        })

    # Profile
    @http.route('/my-profile', type='http', auth='user', website=True)
    def my_profile(self, **kw):
        user = http.request.env.user
        # Get user bids
        bids = http.request.env['auction.bid'].sudo().search([('bidder_id', '=', user.id)])
        won_bids = bids.filtered(lambda b: b.status == 'won')

        bids_number = len(bids)
        won_bids_count = len(won_bids)
        total_amount = sum(bid.bid_amount for bid in won_bids)

        # Compute group membership (Verified Users)
        is_verified = user.has_group('your_module.group_verified_users')

        return http.request.render('auction_system.user_profile_page', {
            'user': user,
            'bids_number': bids_number,
            'total_amount': total_amount,
            'won_bids_count': won_bids_count,
            'is_verified': is_verified,
        })
    