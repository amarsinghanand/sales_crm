import frappe
from frappe.utils import flt

from sales_crm.constants import OPEN_OPPORTUNITY_STATUSES


@frappe.whitelist()
def get_total_pipeline_value(filters=None):
	value = _sum_opportunity_amount(status=list(OPEN_OPPORTUNITY_STATUSES))
	return _currency_card(value, status=["in", "Open,Quotation,Replied"])


@frappe.whitelist()
def get_weighted_pipeline(filters=None):
	rows = frappe.get_all(
		"Opportunity",
		filters={"status": ["in", list(OPEN_OPPORTUNITY_STATUSES)]},
		fields=["opportunity_amount", "custom_expected_value", "probability"],
	)
	value = 0.0
	for row in rows:
		amount = flt(row.custom_expected_value) or flt(row.opportunity_amount)
		value += amount * flt(row.probability) / 100.0
	return _currency_card(value, status=["in", "Open,Quotation,Replied"])


@frappe.whitelist()
def get_quotation_value(filters=None):
	value = (
		frappe.db.sql(
			"""
			select coalesce(sum(base_grand_total), 0)
			from `tabQuotation`
			where docstatus = 1
				and status not in ('Lost', 'Ordered', 'Cancelled', 'Expired')
			"""
		)[0][0]
		or 0
	)
	return {
		"value": flt(value),
		"fieldtype": "Currency",
		"route": ["List", "Quotation", "List"],
		"route_options": {"status": ["in", ["Open", "Replied"]]},
	}


@frappe.whitelist()
def get_won_value(filters=None):
	value = _sum_opportunity_amount(status="Converted")
	return _currency_card(value, status="Converted")


@frappe.whitelist()
def get_lost_value(filters=None):
	value = _sum_opportunity_amount(status="Lost")
	return _currency_card(value, status="Lost")


@frappe.whitelist()
def get_overdue_follow_ups(filters=None):
	from frappe.utils import today

	count = frappe.db.count(
		"Opportunity",
		{
			"status": ["in", list(OPEN_OPPORTUNITY_STATUSES)],
			"custom_next_follow_up_date": ["<", today()],
		},
	)
	return {
		"value": count,
		"fieldtype": "Int",
		"route": ["query-report", "Overdue Follow-ups"],
	}


def _sum_opportunity_amount(status):
	filters = {"status": status} if isinstance(status, str) else {"status": ["in", status]}
	rows = frappe.get_all(
		"Opportunity",
		filters=filters,
		fields=["opportunity_amount", "custom_expected_value"],
	)
	total = 0.0
	for row in rows:
		total += flt(row.custom_expected_value) or flt(row.opportunity_amount)
	return total


def _currency_card(value, status):
	return {
		"value": flt(value),
		"fieldtype": "Currency",
		"route": ["List", "Opportunity", "List"],
		"route_options": {"status": status},
	}
