# Copyright (c) 2026, Amar Singh Anand and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt

from sales_crm.constants import OPEN_OPPORTUNITY_STATUSES


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	chart = get_chart(data)
	summary = get_summary(data)
	return columns, data, None, chart, summary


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
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 110},
		{
			"label": _("Sales Stage"),
			"fieldname": "sales_stage",
			"fieldtype": "Link",
			"options": "Sales Stage",
			"width": 130,
		},
		{
			"label": _("Expected Value"),
			"fieldname": "expected_value",
			"fieldtype": "Currency",
			"width": 130,
		},
		{"label": _("Probability %"), "fieldname": "probability", "fieldtype": "Percent", "width": 110},
		{
			"label": _("Weighted Value"),
			"fieldname": "weighted_value",
			"fieldtype": "Currency",
			"width": 130,
		},
		{
			"label": _("Expected Closing"),
			"fieldname": "expected_closing",
			"fieldtype": "Date",
			"width": 130,
		},
		{
			"label": _("Next Follow-up"),
			"fieldname": "custom_next_follow_up_date",
			"fieldtype": "Date",
			"width": 130,
		},
		{
			"label": _("Owner"),
			"fieldname": "opportunity_owner",
			"fieldtype": "Link",
			"options": "User",
			"width": 150,
		},
	]


def get_data(filters):
	conditions = {}
	if filters.get("company"):
		conditions["company"] = filters["company"]
	if filters.get("status"):
		conditions["status"] = filters["status"]
	if filters.get("custom_temperature"):
		conditions["custom_temperature"] = filters["custom_temperature"]
	if filters.get("opportunity_owner"):
		conditions["opportunity_owner"] = filters["opportunity_owner"]
	if not filters.get("include_closed"):
		conditions["status"] = ["in", list(OPEN_OPPORTUNITY_STATUSES) + ["Converted", "Lost"]]
		if filters.get("status"):
			conditions["status"] = filters["status"]

	rows = frappe.get_all(
		"Opportunity",
		filters=conditions,
		fields=[
			"name",
			"customer_name",
			"custom_temperature",
			"status",
			"sales_stage",
			"custom_expected_value",
			"opportunity_amount",
			"probability",
			"expected_closing",
			"custom_next_follow_up_date",
			"opportunity_owner",
		],
		order_by="expected_closing asc",
	)
	for row in rows:
		row.expected_value = flt(row.custom_expected_value) or flt(row.opportunity_amount)
		row.weighted_value = row.expected_value * flt(row.probability) / 100.0
	return rows


def get_chart(data):
	buckets = {"Hot": 0, "Warm": 0, "Cold": 0}
	for row in data:
		key = row.custom_temperature or "Cold"
		if key not in buckets:
			buckets[key] = 0
		if row.status in OPEN_OPPORTUNITY_STATUSES:
			buckets[key] += flt(row.expected_value)
	return {
		"data": {
			"labels": list(buckets.keys()),
			"datasets": [{"name": _("Pipeline Value"), "values": list(buckets.values())}],
		},
		"type": "donut",
	}


def get_summary(data):
	open_rows = [d for d in data if d.status in OPEN_OPPORTUNITY_STATUSES]
	won_rows = [d for d in data if d.status == "Converted"]
	lost_rows = [d for d in data if d.status == "Lost"]
	return [
		{
			"value": sum(flt(d.expected_value) for d in open_rows),
			"label": _("Total Pipeline Value"),
			"datatype": "Currency",
		},
		{
			"value": sum(flt(d.weighted_value) for d in open_rows),
			"label": _("Weighted Pipeline"),
			"datatype": "Currency",
		},
		{
			"value": sum(flt(d.expected_value) for d in won_rows),
			"label": _("Won Value"),
			"datatype": "Currency",
		},
		{
			"value": sum(flt(d.expected_value) for d in lost_rows),
			"label": _("Lost Value"),
			"datatype": "Currency",
		},
	]
