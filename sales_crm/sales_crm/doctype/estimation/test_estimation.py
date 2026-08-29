# Copyright (c) 2026, Amar Singh Anand and contributors
# See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import flt

from sales_crm.sales_crm.doctype.estimation.estimation import make_quotation


class TestEstimation(FrappeTestCase):
	def setUp(self):
		self.company = frappe.defaults.get_defaults().get("company") or frappe.db.get_single_value(
			"Global Defaults", "default_company"
		)
		if not self.company:
			self.skipTest("No default company configured on this site.")
		self.customer = _ensure_customer()
		self.item = _ensure_item()
		self.opportunity = _ensure_opportunity(self.company, self.customer)

	def test_cost_and_margin_calculation(self):
		estimation = _make_estimation(self.company, self.customer, self.opportunity, self.item)
		self.assertEqual(flt(estimation.total_cost, 2), 1000.00)
		self.assertEqual(flt(estimation.selling_price, 2), 1200.00)
		self.assertEqual(flt(estimation.markup_percent, 2), 20.00)
		self.assertEqual(flt(estimation.margin_percent, 2), 16.67)
		self.assertEqual(flt(estimation.items[0].rate, 2), 1200.00)

	def test_create_quotation_from_approved_estimation(self):
		estimation = _make_estimation(self.company, self.customer, self.opportunity, self.item)
		estimation.submit()
		quotation_name = make_quotation(estimation.name)
		quotation = frappe.get_doc("Quotation", quotation_name)

		self.assertEqual(quotation.custom_estimation, estimation.name)
		self.assertEqual(quotation.opportunity, self.opportunity)
		self.assertEqual(quotation.party_name, self.customer)
		self.assertEqual(flt(quotation.items[0].rate, 2), 1200.00)
		self.assertEqual(frappe.db.get_value("Estimation", estimation.name, "status"), "Quoted")
		self.assertEqual(frappe.db.get_value("Opportunity", self.opportunity, "status"), "Quotation")


def _ensure_customer():
	name = "_Test Sales CRM Customer"
	if not frappe.db.exists("Customer", name):
		doc = frappe.get_doc(
			{
				"doctype": "Customer",
				"customer_name": name,
				"customer_type": "Company",
				"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name")
				or "Commercial",
				"territory": frappe.db.get_single_value("Selling Settings", "territory") or "All Territories",
			}
		)
		doc.insert(ignore_permissions=True)
	return name


def _ensure_item():
	name = "_Test Sales CRM Item"
	if not frappe.db.exists("Item", name):
		doc = frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": name,
				"item_name": name,
				"item_group": frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "All Item Groups",
				"stock_uom": "Nos",
				"is_stock_item": 0,
				"include_item_in_manufacturing": 0,
			}
		)
		doc.insert(ignore_permissions=True)
	return name


def _ensure_opportunity(company, customer):
	existing = frappe.db.get_value(
		"Opportunity",
		{"opportunity_from": "Customer", "party_name": customer, "status": "Open"},
		"name",
	)
	if existing:
		return existing
	doc = frappe.get_doc(
		{
			"doctype": "Opportunity",
			"opportunity_from": "Customer",
			"party_name": customer,
			"company": company,
			"status": "Open",
			"custom_temperature": "Hot",
			"custom_expected_value": 1200,
		}
	)
	doc.insert(ignore_permissions=True)
	return doc.name


def _make_estimation(company, customer, opportunity, item):
	doc = frappe.get_doc(
		{
			"doctype": "Estimation",
			"company": company,
			"customer": customer,
			"opportunity": opportunity,
			"default_markup_percent": 20,
			"items": [
				{
					"item_code": item,
					"qty": 1,
					"material_cost": 400,
					"labour_cost": 350,
					"outsourcing_cost": 250,
					"markup_percent": 20,
				}
			],
		}
	)
	doc.insert()
	return doc
