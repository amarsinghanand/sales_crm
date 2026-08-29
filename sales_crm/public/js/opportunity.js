// Copyright (c) 2026, Amar Singh Anand and contributors
// For license information, please see license.txt

frappe.ui.form.on("Opportunity", {
	refresh(frm) {
		show_overdue_banner(frm);
		add_estimation_button(frm);
	},

	custom_expected_value(frm) {
		if (frm.doc.custom_expected_value && frm.doc.opportunity_amount !== frm.doc.custom_expected_value) {
			frm.set_value("opportunity_amount", frm.doc.custom_expected_value);
		}
	},

	opportunity_amount(frm) {
		if (frm.doc.opportunity_amount && !frm.doc.custom_expected_value) {
			frm.set_value("custom_expected_value", frm.doc.opportunity_amount);
		}
	},

	custom_next_follow_up_date(frm) {
		show_overdue_banner(frm);
	},

	status(frm) {
		show_overdue_banner(frm);
	},
});

function show_overdue_banner(frm) {
	if (frm.dashboard) {
		frm.dashboard.clear_headline();
	}
	if (frm.is_new()) {
		return;
	}

	const open_statuses = ["Open", "Quotation", "Replied"];
	if (
		frm.doc.custom_next_follow_up_date &&
		open_statuses.includes(frm.doc.status) &&
		frappe.datetime.get_diff(frappe.datetime.nowdate(), frm.doc.custom_next_follow_up_date) > 0
	) {
		frm.dashboard.set_headline_alert(
			__("Follow-up is overdue (due {0})", [
				frappe.datetime.str_to_user(frm.doc.custom_next_follow_up_date),
			]),
			"red"
		);
	}
}

function add_estimation_button(frm) {
	if (frm.is_new() || frm.doc.status === "Lost" || frm.doc.status === "Closed") {
		return;
	}
	frm.add_custom_button(
		__("Estimation"),
		() => {
			frappe.new_doc("Estimation", {
				opportunity: frm.doc.name,
				company: frm.doc.company,
				customer: frm.doc.opportunity_from === "Customer" ? frm.doc.party_name : "",
				currency: frm.doc.currency,
				sales_user: frappe.session.user,
			});
		},
		__("Create")
	);
}
