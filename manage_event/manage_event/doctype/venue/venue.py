# Copyright (c) 2026, Sristhi and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Venue(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		address: DF.SmallText | None
		capacity: DF.Int
		city: DF.Data | None
		country: DF.Data | None
		state: DF.Data | None
		venue_name: DF.Data | None
	# end: auto-generated types

	_DOCTYPE_NAME = "Venue"
