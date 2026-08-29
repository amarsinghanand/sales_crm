import frappe

UNRESTRICTED_ROLES = {"System Manager", "Sales Manager", "Administrator"}


def has_app_permission():
	return bool(set(frappe.get_roles()) & {"System Manager", "Sales Manager", "Sales User", "Administrator"})


def _has_unrestricted_access(user: str | None = None) -> bool:
	user = user or frappe.session.user
	if user == "Administrator":
		return True
	return bool(set(frappe.get_roles(user)) & UNRESTRICTED_ROLES)


def _own_opportunity_condition(user: str) -> str:
	escaped = frappe.db.escape(user)
	return f"(`tabOpportunity`.opportunity_owner = {escaped} or `tabOpportunity`.owner = {escaped})"


def get_opportunity_permission_query_conditions(user: str | None = None) -> str | None:
	"""Sales User sees own opportunities; Sales Manager sees all."""
	user = user or frappe.session.user
	if _has_unrestricted_access(user):
		return None
	if "Sales User" not in frappe.get_roles(user):
		return None
	return _own_opportunity_condition(user)


def opportunity_has_permission(doc, user: str | None = None, permission_type: str | None = None) -> bool | None:
	user = user or frappe.session.user
	if _has_unrestricted_access(user):
		return True
	if "Sales User" not in frappe.get_roles(user):
		return None
	return doc.opportunity_owner == user or doc.owner == user


def get_estimation_permission_query_conditions(user: str | None = None) -> str | None:
	"""Sales User sees own estimations (and those linked to opportunities they own)."""
	user = user or frappe.session.user
	if _has_unrestricted_access(user):
		return None
	if "Sales User" not in frappe.get_roles(user):
		return None
	escaped = frappe.db.escape(user)
	return (
		f"(`tabEstimation`.owner = {escaped} or `tabEstimation`.opportunity_owner = {escaped}"
		f" or `tabEstimation`.sales_user = {escaped})"
	)


def estimation_has_permission(doc, user: str | None = None, permission_type: str | None = None) -> bool | None:
	user = user or frappe.session.user
	if _has_unrestricted_access(user):
		return True
	if "Sales User" not in frappe.get_roles(user):
		return None
	return doc.owner == user or doc.get("opportunity_owner") == user or doc.get("sales_user") == user
