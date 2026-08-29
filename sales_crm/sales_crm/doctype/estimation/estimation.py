# Copyright (c) 2026, Amar Singh Anand and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, nowdate


class Estimation(Document):
    def before_insert(self):
        if not self.sales_user:
            self.sales_user = frappe.session.user

    def validate(self):
        self._set_party_from_opportunity()
        self.calculate_totals()
        self._validate_items()
        self._set_status_from_docstatus()

    def on_submit(self):
        self.db_set("status", "Approved")
        self._update_opportunity_stage("Estimation")
        self._sync_opportunity_expected_value()

    def on_cancel(self):
        self.db_set("status", "Cancelled")
        if self.quotation:
            quotation_status = frappe.db.get_value(
                "Quotation", self.quotation, ["docstatus", "status"], as_dict=True
            )
            if quotation_status and quotation_status.docstatus == 1:
                frappe.throw(
                    _(
                        "Cannot cancel this Estimation because Quotation {0} is still submitted."
                    ).format(frappe.utils.get_link_to_form("Quotation", self.quotation))
                )

    def calculate_totals(self):
        totals = {
            "material_cost": 0.0,
            "labour_cost": 0.0,
            "outsourcing_cost": 0.0,
            "total_cost": 0.0,
            "selling_price": 0.0,
        }

        for item in self.items:
            _calculate_item_row(item, default_markup=self.default_markup_percent)
            totals["material_cost"] += flt(item.material_cost)
            totals["labour_cost"] += flt(item.labour_cost)
            totals["outsourcing_cost"] += flt(item.outsourcing_cost)
            totals["total_cost"] += flt(item.total_cost)
            totals["selling_price"] += flt(item.selling_price)

        self.material_cost = totals["material_cost"]
        self.labour_cost = totals["labour_cost"]
        self.outsourcing_cost = totals["outsourcing_cost"]
        self.total_cost = totals["total_cost"]
        self.selling_price = totals["selling_price"]

        if flt(self.total_cost):
            self.markup_percent = (
                (flt(self.selling_price) - flt(self.total_cost)) / flt(self.total_cost)
            ) * 100.0
        else:
            self.markup_percent = 0.0

        if flt(self.selling_price):
            self.margin_percent = (
                (flt(self.selling_price) - flt(self.total_cost))
                / flt(self.selling_price)
            ) * 100.0
        else:
            self.margin_percent = 0.0

    def _set_party_from_opportunity(self):
        if not self.opportunity:
            return

        opp = frappe.db.get_value(
            "Opportunity",
            self.opportunity,
            [
                "opportunity_from",
                "party_name",
                "company",
                "opportunity_owner",
                "currency",
            ],
            as_dict=True,
        )
        if not opp:
            return

        if not self.company:
            self.company = opp.company
        if not self.opportunity_owner:
            self.opportunity_owner = opp.opportunity_owner
        if not self.currency:
            self.currency = opp.currency or frappe.get_cached_value(
                "Company", self.company, "default_currency"
            )

        if opp.opportunity_from == "Customer" and not self.customer:
            self.customer = opp.party_name
        elif opp.opportunity_from == "Lead" and not self.customer:
            customer = frappe.db.get_value("Customer", {"lead_name": opp.party_name})
            if customer:
                self.customer = customer

    def _validate_items(self):
        if not self.items:
            frappe.throw(_("Add at least one item / scope row."))
        for item in self.items:
            if not item.item_code and not (item.item_name or item.scope):
                frappe.throw(_("Each row needs an Item or a Scope description."))
            if flt(item.qty) <= 0:
                frappe.throw(
                    _("Qty must be greater than zero in row {0}.").format(item.idx)
                )

    def _set_status_from_docstatus(self):
        if self.docstatus == 0 and self.status not in ("Quoted",):
            self.status = "Draft"
        elif self.docstatus == 2:
            self.status = "Cancelled"

    def _update_opportunity_stage(self, stage: str):
        if not self.opportunity:
            return
        frappe.db.set_value("Opportunity", self.opportunity, "sales_stage", stage)
        frappe.db.set_value(
            "Opportunity",
            self.opportunity,
            "custom_last_activity_date",
            nowdate(),
            update_modified=False,
        )

    def _sync_opportunity_expected_value(self):
        if not self.opportunity or not flt(self.selling_price):
            return
        frappe.db.set_value(
            "Opportunity",
            self.opportunity,
            {
                "custom_expected_value": self.selling_price,
                "opportunity_amount": self.selling_price,
            },
        )


def _calculate_item_row(item, default_markup=None):
    if item.markup_percent in (None, "") and default_markup not in (None, ""):
        item.markup_percent = default_markup

    item.total_cost = (
        flt(item.material_cost) + flt(item.labour_cost) + flt(item.outsourcing_cost)
    )
    item.selling_price = flt(item.total_cost) * (1 + flt(item.markup_percent) / 100.0)
    if flt(item.selling_price):
        item.margin_percent = (
            (flt(item.selling_price) - flt(item.total_cost)) / flt(item.selling_price)
        ) * 100.0
    else:
        item.margin_percent = 0.0
    item.rate = flt(item.selling_price) / flt(item.qty) if flt(item.qty) else 0.0


@frappe.whitelist()
def make_quotation(source_name: str) -> str:
    """Create a draft ERPNext Quotation from an approved Estimation and return its name."""
    estimation = frappe.get_doc("Estimation", source_name)
    if estimation.docstatus != 1:
        frappe.throw(_("Submit the Estimation before creating a Quotation."))
    if estimation.status == "Quoted" and estimation.quotation:
        frappe.throw(
            _("Quotation {0} already exists for this Estimation.").format(
                frappe.utils.get_link_to_form("Quotation", estimation.quotation)
            )
        )

    existing = frappe.db.get_value(
        "Quotation",
        {"custom_estimation": estimation.name, "docstatus": ["<", 2]},
        "name",
    )
    if existing:
        frappe.throw(
            _("Quotation {0} already exists for this Estimation.").format(
                frappe.utils.get_link_to_form("Quotation", existing)
            )
        )

    quotation = _build_quotation(estimation)
    quotation.insert()

    estimation.db_set("quotation", quotation.name)
    estimation.db_set("status", "Quoted")
    if estimation.opportunity:
        frappe.db.set_value(
            "Opportunity",
            estimation.opportunity,
            {
                "status": "Quotation",
                "sales_stage": "Quotation",
                "custom_last_activity_date": nowdate(),
            },
        )

    return quotation.name


def _build_quotation(estimation: Estimation):
    opportunity = None
    if estimation.opportunity:
        opportunity = frappe.get_doc("Opportunity", estimation.opportunity)

    quotation = frappe.new_doc("Quotation")
    quotation.company = estimation.company
    quotation.transaction_date = nowdate()
    quotation.order_type = "Sales"
    quotation.opportunity = estimation.opportunity
    quotation.custom_estimation = estimation.name
    quotation.currency = estimation.currency or frappe.get_cached_value(
        "Company", estimation.company, "default_currency"
    )

    if opportunity:
        quotation_to = (
            opportunity.opportunity_from
            if opportunity.opportunity_from in ("Customer", "Lead")
            else "Customer"
        )
        quotation.quotation_to = quotation_to
        quotation.party_name = opportunity.party_name
        if quotation_to == "Customer" and estimation.customer:
            quotation.party_name = estimation.customer
    else:
        if not estimation.customer:
            frappe.throw(
                _(
                    "Set a Customer on the Estimation (or link an Opportunity) to create a Quotation."
                )
            )
        quotation.quotation_to = "Customer"
        quotation.party_name = estimation.customer

    for item in estimation.items:
        if not item.item_code:
            frappe.throw(
                _("Row {0}: select an Item before creating a Quotation.").format(
                    item.idx
                )
            )
        quotation.append(
            "items",
            {
                "item_code": item.item_code,
                "item_name": item.item_name,
                "description": item.scope or item.item_name,
                "qty": item.qty or 1,
                "uom": item.uom,
                "rate": item.rate,
            },
        )

    if not quotation.items:
        frappe.throw(_("Cannot create a Quotation without item rows."))

    quotation.run_method("set_missing_values")
    quotation.run_method("calculate_taxes_and_totals")
    return quotation
