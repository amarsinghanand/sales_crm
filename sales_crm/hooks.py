app_name = "sales_crm"
app_title = "Sales CRM"
app_publisher = "Amar Singh Anand"
app_description = "Sales CRM on ERPNext: Lead → Opportunity → Estimation → Quotation → Follow-up → Won/Lost"
app_email = "amarsinghanand@gmail.com"
app_license = "mit"
required_apps = ["erpnext"]

add_to_apps_screen = [
	{
		"name": "sales_crm",
		"logo": "/assets/sales_crm/images/sales-crm-logo.svg",
		"title": "Sales CRM",
		"route": "/app/sales-crm",
		"has_permission": "sales_crm.permissions.has_app_permission",
	}
]

doctype_js = {
	"Opportunity": "public/js/opportunity.js",
	"Quotation": "public/js/quotation.js",
}

doctype_list_js = {
	"Opportunity": "public/js/opportunity_list.js",
}

after_install = "sales_crm.install.after_install"

# Custom Fields on standard ERPNext DocTypes (Lead, Opportunity, Quotation).
# Synced on install-app and bench migrate from sales_crm/fixtures/custom_field.json.
fixtures = [
	{"dt": "Custom Field", "filters": [["module", "=", "Sales CRM"]]},
]

permission_query_conditions = {
	"Opportunity": "sales_crm.permissions.get_opportunity_permission_query_conditions",
	"Estimation": "sales_crm.permissions.get_estimation_permission_query_conditions",
}

has_permission = {
	"Opportunity": "sales_crm.permissions.opportunity_has_permission",
	"Estimation": "sales_crm.permissions.estimation_has_permission",
}

doc_events = {
	"Opportunity": {
		"validate": "sales_crm.sales_crm.opportunity_events.validate",
	},
	"Communication": {
		"after_insert": "sales_crm.sales_crm.opportunity_events.update_last_activity_from_linked_doc",
	},
	"ToDo": {
		"after_insert": "sales_crm.sales_crm.opportunity_events.update_last_activity_from_linked_doc",
	},
	"Quotation": {
		"on_submit": "sales_crm.sales_crm.quotation_events.on_submit",
		"on_cancel": "sales_crm.sales_crm.quotation_events.on_cancel",
		"on_update_after_submit": "sales_crm.sales_crm.quotation_events.on_update_after_submit",
	},
}

scheduler_events = {
	"daily": [
		"sales_crm.tasks.notify_overdue_follow_ups",
	],
}

override_doctype_dashboards = {
	"Opportunity": "sales_crm.sales_crm.dashboard_overrides.get_opportunity_dashboard",
}
