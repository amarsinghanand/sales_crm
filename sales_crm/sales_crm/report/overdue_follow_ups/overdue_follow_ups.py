# Copyright (c) 2026, Amar Singh Anand and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import date_diff, today

from sales_crm.constants import OPEN_OPPORTUNITY_STATUSES


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"label": _("Opportunity"),
			"fieldname": "name",
			"fieldtype": "Link",
			"options": "Opportunity",
			"width": 160,
		},
		{"label": _("Customer / Lead"), "fieldname": "customer_name", "fieldtype": "Data", "width": 180},
		{"label": _("Hot / Warm / Cold"), "fieldname": "custom_temperature", "fieldtype": "Data", "width": 120},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{
			"label": _("Next Follow-up Date"),
			"fieldname": "custom_next_follow_up_date",
			"fieldtype": "Date",
			"width": 140,
		},
		{"label": _("Days Overdue"), "fieldname": "days_overdue", "fieldtype": "Int", "width": 110},
		{
			"label": _("Expected Value"),
			"fieldname": "expected_value",
			"fieldtype": "Currency",
			"width": 130,
		},
		{"label": _("Probability %"), "fieldname": "probability", "fieldtype": "Percent", "width": 110},
		{
			"label": _("Opportunity Owner"),
			"fieldname": "opportunity_owner",
			"fieldtype": "Link",
			"options": "User",
			"width": 160,
		},
		{
			"label": _("Expected Closing"),
			"fieldname": "expected_closing",
			"fieldtype": "Date",
			"width": 130,
		},
	]


def get_data(filters):
	conditions = {
		"status": ["in", list(OPEN_OPPORTUNITY_STATUSES)],
		"custom_next_follow_up_date": ["<", today()],
	}
	if filters.get("company"):
		conditions["company"] = filters["company"]
	if filters.get("opportunity_owner"):
		conditions["opportunity_owner"] = filters["opportunity_owner"]
	if filters.get("custom_temperature"):
		conditions["custom_temperature"] = filters["custom_temperature"]

	rows = frappe.get_all(
		"Opportunity",
		filters=conditions,
		fields=[
			"name",
			"customer_name",
			"custom_temperature",
			"status",
			"custom_next_follow_up_date",
			"custom_expected_value",
			"opportunity_amount",
			"probability",
			"opportunity_owner",
			"expected_closing",
		],
		order_by="custom_next_follow_up_date asc",
	)

	for row in rows:
		row.expected_value = row.custom_expected_value or row.opportunity_amount
		row.days_overdue = date_diff(today(), row.custom_next_follow_up_date)
	return rows
