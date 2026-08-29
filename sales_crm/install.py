"""First-install helpers.

Custom Fields come from fixtures. Roles and Sales Stages are also patched;
``after_install`` still seeds them because ``install-app`` marks patches
completed without running them.
"""

import frappe

from sales_crm.constants import SALES_STAGES, STANDARD_SALES_ROLES


def after_install():
	ensure_standard_roles()
	ensure_sales_stages()
	frappe.clear_cache()


def ensure_standard_roles():
	"""Reuse ERPNext Sales User / Sales Manager; create them if missing."""
	for role_name in STANDARD_SALES_ROLES:
		if frappe.db.exists("Role", role_name):
			continue
		frappe.get_doc(
			{
				"doctype": "Role",
				"role_name": role_name,
				"desk_access": 1,
			}
		).insert(ignore_permissions=True)


def ensure_sales_stages():
	"""Map the CRM workflow onto standard Opportunity.sales_stage."""
	for stage_name in SALES_STAGES:
		if frappe.db.exists("Sales Stage", stage_name):
			continue
		frappe.get_doc({"doctype": "Sales Stage", "stage_name": stage_name}).insert(ignore_permissions=True)
