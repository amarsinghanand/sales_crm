// Copyright (c) 2026, Amar Singh Anand and contributors
// For license information, please see license.txt

frappe.query_reports["Sales Pipeline Summary"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			default: frappe.defaults.get_user_default("Company"),
		},
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "Select",
			options: "\nOpen\nQuotation\nReplied\nConverted\nLost\nClosed",
		},
		{
			fieldname: "custom_temperature",
			label: __("Hot / Warm / Cold"),
			fieldtype: "Select",
			options: "\nHot\nWarm\nCold",
		},
		{
			fieldname: "opportunity_owner",
			label: __("Opportunity Owner"),
			fieldtype: "Link",
			options: "User",
		},
	],
};
