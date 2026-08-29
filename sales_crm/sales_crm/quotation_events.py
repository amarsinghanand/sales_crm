import frappe


def on_submit(doc, method=None):
	_sync_opportunity_from_quotation(doc)


def on_cancel(doc, method=None):
	if not doc.get("custom_estimation"):
		return
	status = frappe.db.get_value("Estimation", doc.custom_estimation, "status")
	if status == "Quoted":
		frappe.db.set_value("Estimation", doc.custom_estimation, "status", "Approved")


def on_update_after_submit(doc, method=None):
	_sync_opportunity_from_quotation(doc)


def _sync_opportunity_from_quotation(doc):
	if not doc.opportunity:
		return

	if doc.status == "Ordered":
		frappe.db.set_value("Opportunity", doc.opportunity, {"status": "Converted", "sales_stage": "Won"})
	elif doc.status == "Lost":
		values = {"status": "Lost", "sales_stage": "Lost"}
		if doc.order_lost_reason:
			values["custom_lost_reason"] = doc.order_lost_reason
		frappe.db.set_value("Opportunity", doc.opportunity, values)
	elif doc.docstatus == 1 and doc.status in ("Open", "Replied"):
		frappe.db.set_value("Opportunity", doc.opportunity, {"status": "Quotation", "sales_stage": "Quotation"})
