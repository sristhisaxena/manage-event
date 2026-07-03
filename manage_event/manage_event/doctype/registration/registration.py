# Copyright (c) 2026, Sristhi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, nowdate


class Registration(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		attendee: DF.Link | None
		events: DF.Link |None
		payments_status: DF.Literal["Pending", "Paid", "Refunded"]
		registration_date: DF.Date | None
		status: DF.Literal["Pending", "Confirmed", "Cancelled"]

	# end: auto-generated types

	_DOCTYPE_NAME = "Registration"

	# ----------------------------------------------------
	# Main Validation
	# ----------------------------------------------------

	def validate(self):
		self.validate_required_fields()
		self.validate_registration_date()
		self.validate_event_exists()
		self.validate_event_status()
		self.validate_event_dates()
		self.validate_duplicate_registration()
		self.validate_capacity()
		self.validate_payment_status()

	# ----------------------------------------------------
	# Document Events
	# ----------------------------------------------------

	def after_insert(self):
		self.update_event_statistics()
		self.send_confirmation_email()

	def on_update(self):
		self.update_event_statistics()

	def on_trash(self):
		self.update_event_statistics()

	# ----------------------------------------------------
	# Required Fields
	# ----------------------------------------------------

	def validate_required_fields(self):
		if not self.events:
			frappe.throw(_("Please select an Event."))

		if not self.attendee:
			frappe.throw(_("Please select an Attendee."))

	# ----------------------------------------------------
	# Registration Date Validation
	# ----------------------------------------------------

	def validate_registration_date(self):
		if self.registration_date:
			if getdate(self.registration_date) < getdate(nowdate()):
				frappe.throw(_("Registration date cannot be in the past."))

	# ----------------------------------------------------
	# Event Exists
	# ----------------------------------------------------

	def validate_event_exists(self):
		if not frappe.db.exists("Events", self.events):
			frappe.throw(_("Selected Event does not exist."))

	# ----------------------------------------------------
	# Event Status Validation
	# ----------------------------------------------------

	def validate_event_status(self):
		status = frappe.db.get_value("Events", self.events, "status")

		if status != "Open":
			frappe.throw(_("Registration is allowed only when the event status is Open."))

	# ----------------------------------------------------
	# Event Date Validation
	# ----------------------------------------------------

	def validate_event_dates(self):
		end_date = frappe.db.get_value("Events", self.events, "end_date")

		if end_date and getdate(end_date) < getdate(nowdate()):
			frappe.throw(_("This event has already ended."))

	# ----------------------------------------------------
	# Duplicate Registration
	# ----------------------------------------------------

	def validate_duplicate_registration(self):

		exists = frappe.db.exists(
			"Registration",
			{
				"events": self.events,
				"attendee": self.attendee,
				"name": ["!=", self.name]
			}
		)

		if exists:
			frappe.throw(
				_("This attendee is already registered for the selected event.")
			)

	# ----------------------------------------------------
	# Capacity Validation
	# ----------------------------------------------------

	def validate_capacity(self):

		max_capacity = frappe.db.get_value(
			"Events",
			self.events,
			"maximum_capacity"
		)

		if not max_capacity:
			return

		total = frappe.db.count(
			"Registration",
			{
				"events": self.events,
				"status": ["!=", "Cancelled"],
				"name": ["!=", self.name]
			}
		)

		if total >= max_capacity:
			frappe.throw(
				_("This event has reached its maximum capacity.")
			)

	# ----------------------------------------------------
	# Payment Validation
	# ----------------------------------------------------

	def validate_payment_status(self):

		if (
			self.status == "Confirmed"
			and self.payments_status == "Pending"
		):
			frappe.throw(
				_("Registration cannot be Confirmed while payment is Pending.")
			)

		if (
			self.status == "Cancelled"
			and self.payments_status == "Paid"
		):
			frappe.msgprint(
				_("Payment has been made. Consider processing a refund.")
			)

	# ----------------------------------------------------
	# Update Event Statistics
	# ----------------------------------------------------

	def update_event_statistics(self):

		if not self.events:
			return

		registration_count = frappe.db.count(
			"Registration",
			{
				"events": self.events,
				"status": ["!=", "Cancelled"]
			}
		)

		event = frappe.get_doc("Events", self.events)

		event.registration_count = registration_count
		event.available_seats = (
			event.maximum_capacity - registration_count
		)

		if event.available_seats <= 0:
			event.status = "Closed"
		else:
			event.status = "Open"

		event.save(ignore_permissions=True)

	# ----------------------------------------------------
	# Email Confirmation
	# ----------------------------------------------------

	def send_confirmation_email(self):

		attendee = frappe.get_doc("Attendee", self.attendee)
		event = frappe.get_doc("Events", self.events)

		# Skip if attendee has no email
		if not attendee.email:
			return

		full_name = f"{attendee.first_name} {attendee.last_name}"

		subject = f"Registration Confirmed - {event.event_name}"

		message = f"""
		<h2>Registration Confirmation</h2>

		<p>Dear <b>{full_name}</b>,</p>

		<p>Your registration has been successfully confirmed.</p>

		<table border="1" cellpadding="6" cellspacing="0">
			<tr>
				<th align="left">Event</th>
				<td>{event.event_name}</td>
			</tr>
			<tr>
				<th align="left">Start Date</th>
				<td>{event.start_date}</td>
			</tr>
			<tr>
				<th align="left">End Date</th>
				<td>{event.end_date}</td>
			</tr>
			<tr>
				<th align="left">Venue</th>
				<td>{event.venue}</td>
			</tr>
			<tr>
				<th align="left">Registration Date</th>
				<td>{self.registration_date}</td>
			</tr>
		</table>

		<br>

		<p>Thank you for registering.</p>

		<p>Regards,<br><b>Event Management Team</b></p>
		"""

		frappe.sendmail(
			recipients=[attendee.email],
			subject=subject,
			message=message
		)