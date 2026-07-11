import frappe
from frappe import _

def get_context(context):
    route = frappe.form_dict.route

    event = frappe.get_value(
        "Events",
        {"route": f"events/{route}"},
        [
            "name",
            "event_name",
            "description",
            "venue",
            "organizer",
            "category",
            "start_date",
            "end_date",
            "ticket_price",
            "available_seats"
        ],
        as_dict=True
    )

    if not event:
        frappe.throw(_("Event not found"))

    context.event = event
    context.title = event.event_name

    return context