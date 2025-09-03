{
    'name': 'Todo List',
    'version': '1.0',
    'depends': ['base'],
    'assets': {
        'web.assets_backend': [
            'todo_list/static/src/component/*.js',
            'todo_list/static/src/component/*.scss',
            'todo_list/static/src/component/*.xml',
        ]
    },
    'author': 'Ali Salman',
    'category': 'Tools',
    'description': 'To do list using OWL framework',
    'data': [
        'security/ir.model.access.csv',

        #views
        'views/todo_list_view.xml'
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}

