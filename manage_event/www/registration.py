import frappe

def get_context(context):
    context.registrations = frappe.get_all(
        "Registration",
        fields=[
            "name",
            "attendee",
            "events",
            "registration_date",
            "status",
            "payments_status"
        ]
    )
    