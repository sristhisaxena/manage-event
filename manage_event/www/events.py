import frappe
from frappe.utils import format_datetime

def get_context(context):
    context.no_cache = 1

    events = frappe.get_all(
        "Events",
        filters={"published": 1},
        fields=[
            "name",
            "event_name",
            "venue",
            "start_date",
            "ticket_price",
            "available_seats",
            "route"
        ],
        order_by="start_date asc"
    )

    for event in events:
        if event.get("start_date"):
            event["formatted_date"] = format_datetime(
                event["start_date"],
                "dd MM yyyy, hh:mm a"
            )
        else:
            event["formatted_date"] = ""

    context.title = "Upcoming Events"
    context.events = events

    return context