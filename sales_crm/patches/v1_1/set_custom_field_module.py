"""Assign module so Custom Field fixtures stay scoped to Sales CRM."""

import frappe

FIELD_NAMES = (
	("Opportunity", "custom_crm_section"),
	("Opportunity", "custom_temperature"),
	("Opportunity", "custom_next_follow_up_date"),
	("Opportunity", "custom_last_activity_date"),
	("Opportunity", "custom_crm_column"),
	("Opportunity", "custom_expected_value"),
	("Opportunity", "custom_lost_reason"),
	("Opportunity", "custom_is_follow_up_overdue"),
	("Quotation", "custom_estimation"),
	("Lead", "custom_temperature"),
	("Lead", "custom_next_follow_up_date"),
)


def execute():
	for dt, fieldname in FIELD_NAMES:
		name = f"{dt}-{fieldname}"
		if frappe.db.exists("Custom Field", name):
			frappe.db.set_value("Custom Field", name, "module", "Sales CRM", update_modified=False)
