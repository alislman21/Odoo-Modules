{
    'name': 'Contract Management',
    'version': '1.0',
    'depends': ['base', 'hr'],
    'author': 'Ali Salman',
    'category': 'Tools',
    'description': 'Manage contracts with customers and employees.',
   'data': [
       'security/contract_security.xml',
        'views/contract_view.xml',
        'security/ir.model.access.csv',
    ],

    'installable': True,
    'application': True,
     'auto_install': False,  # Explicitly set to False
}
