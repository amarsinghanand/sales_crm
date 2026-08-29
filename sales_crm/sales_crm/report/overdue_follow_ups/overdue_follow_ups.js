// Copyright (c) 2026, Amar Singh Anand and contributors
// For license information, please see license.txt

frappe.query_reports["Overdue Follow-ups"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
		},
		{
			fieldname: "opportunity_owner",
			label: __("Opportunity Owner"),
			fieldtype: "Link",
			options: "User",
		},
		{
			fieldname: "custom_temperature",
			label: __("Hot / Warm / Cold"),
			fieldtype: "Select",
			options: "\nHot\nWarm\nCold",
		},
	],
};
