# Copyright (c) 2026, Sristhi and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Attendee(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		email: DF.Data
		first_name: DF.Data
		gender: DF.Literal["Male", "Female", "Others"]
		last_name: DF.Data | None
		phone: DF.Data | None
	# end: auto-generated types

	_DOCTYPE_NAME = "Attendee"
