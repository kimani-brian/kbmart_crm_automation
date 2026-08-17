{
    'name': 'KB Mart - CRM Activity Automation',
    'version': '19.0.1.0.0',
    'category': 'Sales/CRM',
    'summary': 'Automates wholesale follow-ups, custom activity types, and deal aging tracking in CRM.',
    'description': """
        KB Mart CRM Automation Module:
        - Auto-schedules follow-up activities on stage transitions (Quotation, Negotiation).
        - Introduces wholesale activity types: Bulk Quote Follow-up, Sample Delivery, Credit Review.
        - Enforces overdue activity checks before marking deals as Won.
        - Tracks idle deal age on CRM forms and Kanban cards.
    """,
    'author': 'KB Mart Engineering',
    'license': 'LGPL-3',
    'depends': [
        'crm',
    ],
    'data': [
        'data/mail_activity_type_data.xml',
        'views/crm_lead_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}