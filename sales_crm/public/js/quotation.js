// Copyright (c) 2026, Amar Singh Anand and contributors
// For license information, please see license.txt

frappe.ui.form.on("Quotation", {
	refresh(frm) {
		if (frm.doc.custom_estimation) {
			frm.add_custom_button(__("Open Estimation"), () => {
				frappe.set_route("Form", "Estimation", frm.doc.custom_estimation);
			});
		}
	},
});
