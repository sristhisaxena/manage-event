# Copyright (c) 2026, Sristhi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class Payment(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING
	
	if TYPE_CHECKING:
		from frappe.types import DF

		amount: DF.Currency
		payment_date: DF.Date | None
		payment_method: DF.Literal["Cash", "Card", "UPI", "Bank Transfer"]
		registration: DF.Link | None
		status: DF.Literal["Pending", "Paid", "Failed", "Refunded"]

	# end: auto-generated types

	_DOCTYPE_NAME = "Payment"

	# ------------------------------------------------------------------
	# Validate
	# ------------------------------------------------------------------

	def validate(self):
		self.validate_registration()
		self.validate_amount()
		self.validate_ticket_price()
		self.validate_duplicate_payment()

	# ------------------------------------------------------------------
	# On Submit
	# ------------------------------------------------------------------

	def on_submit(self):
		if self.status == "Paid":
			self.update_registration_status()
			

	# ------------------------------------------------------------------
	# On Update
	# ------------------------------------------------------------------

	def on_update(self):
		# self.on_submit_send_mail()
		if self.status == "Paid":
			self.update_registration_status()

	# ------------------------------------------------------------------
	# Validate Registration
	# ------------------------------------------------------------------

	def validate_registration(self):

		if not self.registration:
			frappe.throw(_("Please select a Registration."))

		if not frappe.db.exists("Registration", self.registration):
			frappe.throw(_("Selected Registration does not exist."))

	# ------------------------------------------------------------------
	# Validate Amount
	# ------------------------------------------------------------------

	def validate_amount(self):

		if self.amount is None:
			frappe.throw(_("Amount is required."))

		if self.amount < 0:
			frappe.throw(_("Payment amount cannot be negative."))

	# ------------------------------------------------------------------
	# Validate Ticket Price
	# ------------------------------------------------------------------

	def validate_ticket_price(self):

		event = frappe.db.get_value(
			"Registration",
			self.registration,
			"events"
		)

		if not event:
			frappe.throw(_("Registration is not linked to an Event."))

		ticket_price = frappe.db.get_value(
			"Events",
			event,
			"ticket_price"
		)

		if ticket_price is None:
			frappe.throw(_("Ticket Price is not defined for this Event."))

		if float(self.amount) != float(ticket_price):
			frappe.throw(
				_("Payment amount must be exactly {0}.").format(ticket_price)
			)

	# ------------------------------------------------------------------
	# Prevent Duplicate Successful Payments
	# ------------------------------------------------------------------

	def validate_duplicate_payment(self):

		if self.status != "Paid":
			return

		existing = frappe.db.exists(
			"Payment",
			{
				"registration": self.registration,
				"status": "Paid",
				"name": ["!=", self.name]
			}
		)

		if existing:
			frappe.throw(
				_("A successful payment already exists for this registration.")
			)

	# ------------------------------------------------------------------
	# Update Registration Payment Status
	# ------------------------------------------------------------------

	def update_registration_status(self):

		if not self.registration:
			return

		frappe.db.set_value(
			"Registration",
			self.registration,
			"payments_status",
			"Paid"
		)

	# ------------------------------------------------------------------
	# Send Payment Confirmation Email
	# ------------------------------------------------------------------

	def on_submit_send_mail(self):
		frappe.msgprint("on_submit_send_mail() called")			
		registration = frappe.get_doc("Registration", self.registration)
		attendee = frappe.get_doc("Attendee", registration.attendee)

		if not attendee.email:
			frappe.msgprint(_("Attendee email is not available."))
			return

		frappe.sendmail(
			recipients=[attendee.email],
			template="Payment",
			args={
				"doc": self,
				"registration": registration,
				"attendee": attendee,
			},
		)