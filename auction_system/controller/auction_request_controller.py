from odoo import http, fields
from datetime import datetime
import json, base64

class AuctionWebsite(http.Controller):
    @http.route('/requests', type='http', auth='user', website=True)
    def list_requests(self,search=None, status=None, **kwargs):
        auction_requests = http.request.env['auction.item.request'].search([('request_maker', '=', http.request.env.user.id)])
        waiting_count = len(auction_requests.filtered(lambda r: r.req_status == 'waiting'))
        approved_count = len(auction_requests.filtered(lambda r: r.req_status == 'approved'))
        rejected_count = len(auction_requests.filtered(lambda r: r.req_status == 'rejected'))

        if search:
            auction_requests = auction_requests.filtered(lambda r: search.lower() in r.name.lower())
        
        if status in ['waiting', 'approved', 'rejected']:
            auction_requests = auction_requests.filtered(lambda r: r.req_status == status)

        return http.request.render('auction_system.request_list', {
                'auction_requests': auction_requests,
                'waiting_count': waiting_count,
                'approved_count': approved_count,
                'rejected_count': rejected_count,
                'search_query': search or '',
                'selected_status': status or '',
            })

    @http.route('/requests/create', type='http', auth='user', website=True)
    def add_request_form(self, **kwargs):
        return http.request.render('auction_system.create_request', {})

    @http.route('/add-request', type='http', auth='user', website=True)
    def add_request(self, **kwargs):
        if kwargs:

            dt_start = None
            dt_end = None
            if kwargs.get('req_auction_start'):
                dt_start = datetime.strptime(kwargs['req_auction_start'], "%Y-%m-%dT%H:%M")
            if kwargs.get('req_auction_end'):
                dt_end = datetime.strptime(kwargs['req_auction_end'], "%Y-%m-%dT%H:%M")

            image_data = False
            if kwargs.get('image'):
                file = kwargs['image']  # Werkzeug FileStorage
                image_data = base64.b64encode(file.read()).decode('utf-8')  # convert to base64 string

            new_request = http.request.env['auction.item.request'].sudo().create({
                'name': kwargs.get('name'),
                'categories': kwargs.get('category'),
                'description': kwargs.get('description'),
                'starting_price': float(kwargs.get('starting_price', 0.0)),
                'req_auction_start': dt_start,
                'req_auction_end': dt_end,
                'image': image_data,
                'created_date': fields.Datetime.now()
            })
            if new_request:
                http.request.env['auction.item.request'].sudo().browse(new_request.id).send_request_email_user()
                http.request.env['auction.item.request'].sudo().browse(new_request.id).send_request_email_manager()
            return http.request.redirect('/requests')
        
        return http.request.render('auction_system.create_request', {})

    
    @http.route('/request/details/<int:request_id>', type='http', auth='user', website=True)
    def edit_request(self, request_id, **kwargs):
        auction_request = http.request.env['auction.item.request'].sudo().browse(request_id)
        print('Auction Request:', auction_request)

        if not auction_request.exists():
            return http.request.not_found()

        return http.request.render(
            'auction_system.request_detail_edit_page',
            {'auction_request': auction_request}
        )


    #Editing page
    @http.route('/auction/request/update/<int:request_id>', type='http', auth='user', website=True, methods=['POST'], csrf=False)
    def update_request(self, request_id, **kwargs):
        auction_request = http.request.env['auction.item.request'].sudo().browse(request_id)
        if not auction_request.exists():
            return http.request.not_found()

        if kwargs:
            dt_start = None
            dt_end = None
            if kwargs.get('req_auction_start'):
                dt_start = datetime.strptime(kwargs['req_auction_start'], "%Y-%m-%dT%H:%M")
            if kwargs.get('req_auction_end'):
                dt_end = datetime.strptime(kwargs['req_auction_end'], "%Y-%m-%dT%H:%M")

            image_data = auction_request.image
            if kwargs.get('image'):
                file = kwargs['image']
                image_data = base64.b64encode(file.read()).decode('utf-8')

            auction_request.sudo().write({
                'name': kwargs.get('name'),
                'categories': kwargs.get('categories'),  # match your template
                'description': kwargs.get('description'),
                'starting_price': float(kwargs.get('starting_price', 0.0)),
                'req_auction_start': dt_start,
                'req_auction_end': dt_end,
                'image': image_data,
            })
        return http.request.redirect('/requests')
    

    @http.route('/manage-requests', type='http', auth='user', website=True)
    def manage_requests(self, search=None, status=None, **kwargs):
        auction_requests = http.request.env['auction.item.request'].sudo().search([])
        waiting_count = len(auction_requests.filtered(lambda r: r.req_status == 'waiting'))
        approved_count = len(auction_requests.filtered(lambda r: r.req_status == 'approved'))
        rejected_count = len(auction_requests.filtered(lambda r: r.req_status == 'rejected'))

        if search:
            auction_requests = auction_requests.filtered(lambda r: search.lower() in r.name.lower())
        
        if status in ['waiting', 'approved', 'rejected']:
            auction_requests = auction_requests.filtered(lambda r: r.req_status == status)
        return http.request.render('auction_system.manage_requests', {
            'auction_requests': auction_requests,
            'waiting_count': waiting_count,
            'approved_count': approved_count,
            'rejected_count': rejected_count,
            'search_query': search or '',
            'selected_status': status or '',
        })
