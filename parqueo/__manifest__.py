{
    'name': 'Administración de Parqueo',
    'author': 'Fabian Lobo',
    'summary': 'Sistema de administración de parqueos',
    'license': 'LGPL-3',
    'version': '1.0.0',
    'depends': [
        'base',
        'mail',
    ],
    'data': [
        'security/ir.model.category.xml',
        'security/parqueo_groups.xml',
        'security/ir.model.access.csv',

        'data/sequence.xml',

        'views/cliente_vista.xml',
        'views/autos_vista.xml',
        'views/lugar_vista.xml',
        'views/transaccion_vista.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': True,
}
