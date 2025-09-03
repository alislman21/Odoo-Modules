from odoo import models, fields

class Contract(models.Model):
    _name = 'contract.management.contract'
    _description = 'Contract Management'

    name = fields.Char(string='Contract Name', required=True)
    customer_id = fields.Many2one('res.partner', string='Customer')
    email = fields.Char(string='Email', required=True)
    mobile = fields.Char(string='Mobile', required=True)
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date', required=True)
    amount = fields.Float(string='Amount', required=True)
    
    # Define the currency type as a selection field
    currency_type = fields.Selection([
            ('usd', 'US Dollar'),
            ('ll', 'Lebanese Lira'),
    ], string='Currency Type', required=True)
          
    employee_id = fields.Many2one('hr.employee', string='Employee')

