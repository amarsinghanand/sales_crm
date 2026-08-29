import frappe
from frappe.utils import getdate, nowdate

from sales_crm.constants import OPEN_OPPORTUNITY_STATUSES


def validate(doc, method=None):
    _sync_expected_value(doc)
    _set_last_activity(doc)
    _set_overdue_flag(doc)
    _apply_won_lost_stage(doc)


def _sync_expected_value(doc):
    """Keep custom Expected Value and standard Opportunity Amount in sync."""
    if doc.custom_expected_value and not doc.opportunity_amount:
        doc.opportunity_amount = doc.custom_expected_value
    elif doc.opportunity_amount and not doc.custom_expected_value:
        doc.custom_expected_value = doc.opportunity_amount
    elif doc.custom_expected_value:
        doc.opportunity_amount = doc.custom_expected_value


def _set_last_activity(doc):
    doc.custom_last_activity_date = nowdate()


def _set_overdue_flag(doc):
    is_open = doc.status in OPEN_OPPORTUNITY_STATUSES
    is_overdue = bool(
        doc.custom_next_follow_up_date
        and getdate(doc.custom_next_follow_up_date) < getdate(nowdate())
    )
    doc.custom_is_follow_up_overdue = 1 if is_open and is_overdue else 0


def _apply_won_lost_stage(doc):
    if doc.status == "Converted" and not doc.sales_stage:
        doc.sales_stage = "Won"
    elif doc.status == "Lost" and not doc.sales_stage:
        doc.sales_stage = "Lost"


def update_last_activity_from_linked_doc(doc, method=None):
    reference_doctype = doc.get("reference_doctype") or doc.get("reference_type")
    reference_name = doc.get("reference_name")
    if reference_doctype != "Opportunity" or not reference_name:
        return
    if not frappe.db.exists("Opportunity", reference_name):
        return
    frappe.db.set_value(
        "Opportunity",
        reference_name,
        "custom_last_activity_date",
        nowdate(),
        update_modified=False,
    )
