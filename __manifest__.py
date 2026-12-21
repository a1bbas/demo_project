{
    'name': 'Rhein Gate pass',
    'version': '13.0.1.0.0',
    'category': 'stock',
    'summary': 'Gate Pass',
    'description': """
            """,
    'author': 'Evolve Services',
    'website': 'https://evolve.pk/',

    # Module icon
    'icon': '/gate_pass/static/description/gatepass.png',  # Define the path to your icon image

    # Module images
    'images': ['static/description/gatepass.png'],  # Thumbnail for your module in the app list

    'depends': [
        'stock',
        'base',  # Ensure the base module is loaded for user-related functions
        'ks_rma',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/gate_pass_views.xml',
        # 'views/gatepass.xml',
        'views/gatepassSetting.xml',
        # 'views/gate_pass_wizard_view.xml',

        'reports/gate_pass_views.xml',
        'sequence/sequence.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'sequence': 10,
}
