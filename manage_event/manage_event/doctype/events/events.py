# Copyright (c) 2026, Sristhi and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Events(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		available_seats: DF.Int
		category: DF.Link | None
		description: DF.TextEditor | None
		end_date: DF.Datetime | None
		event_name: DF.Data
		maximum_capacity: DF.Int
		organizer: DF.Link | None
		published: DF.Check
		registration_count: DF.Int
		route: DF.Data | None
		start_date: DF.Datetime | None
		status: DF.Literal["Working", "Open", "Closed", "Completed", "Cancelled"]
		ticket_price: DF.Currency
		title: DF.Data
		venue: DF.Link | None
	# end: auto-generated types

	_DOCTYPE_NAME = "Events"

	def validate(self):
		self.validate_dates()
		self.validate_capacity()
		self.validate_ticket_price()

	def validate_dates(self):
		if self.start_date and self.end_date:
			if self.end_date < self.start_date:
				frappe.throw("End Date cannot be before Start Date.")

	def validate_capacity(self):
		if self.maximum_capacity is not None and self.maximum_capacity < 0:
			frappe.throw("Maximum Capacity cannot be negative.")

	def validate_ticket_price(self):
		if self.ticket_price is not None and self.ticket_price < 0:
			frappe.throw("Ticket Price cannot be negative.")