// Copyright (c) 2026, Amar Singh Anand and contributors
// For license information, please see license.txt

frappe.ui.form.on("Estimation", {
	setup(frm) {
		frm.set_query("opportunity", () => {
			return {
				filters: {
					status: ["in", ["Open", "Quotation", "Replied"]],
				},
			};
		});
	},

	refresh(frm) {
		frm.trigger("toggle_quotation_button");
	},

	opportunity(frm) {
		if (!frm.doc.opportunity) {
			return;
		}
		frappe.db.get_doc("Opportunity", frm.doc.opportunity).then((opp) => {
			if (!frm.doc.company && opp.company) {
				frm.set_value("company", opp.company);
			}
			if (opp.opportunity_from === "Customer" && opp.party_name) {
				frm.set_value("customer", opp.party_name);
			}
			if (opp.currency) {
				frm.set_value("currency", opp.currency);
			}
			if (opp.items && opp.items.length && !(frm.doc.items || []).filter((d) => d.item_code).length) {
				opp.items.forEach((row) => {
					const child = frm.add_child("items");
					child.item_code = row.item_code;
					child.item_name = row.item_name;
					child.qty = row.qty || 1;
					child.uom = row.uom;
					child.markup_percent = frm.doc.default_markup_percent;
					apply_row_math(child);
				});
				frm.refresh_field("items");
				apply_parent_math(frm);
			}
		});
	},

	default_markup_percent(frm) {
		(frm.doc.items || []).forEach((row) => {
			row.markup_percent = frm.doc.default_markup_percent;
			apply_row_math(row);
		});
		frm.refresh_field("items");
		apply_parent_math(frm);
	},

	toggle_quotation_button(frm) {
		frm.remove_custom_button(__("Create Quotation"));
		frm.remove_custom_button(__("Open Quotation"));

		if (frm.doc.docstatus === 1 && frm.doc.status !== "Quoted") {
			frm.add_custom_button(__("Create Quotation"), () => {
				frappe.call({
					method: "sales_crm.sales_crm.doctype.estimation.estimation.make_quotation",
					args: { source_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Creating Quotation"),
					callback(r) {
						if (!r.message) {
							return;
						}
						frappe.show_alert({
							message: __("Quotation {0} created", [r.message]),
							indicator: "green",
						});
						frm.reload_doc();
						frappe.set_route("Form", "Quotation", r.message);
					},
				});
			}).addClass("btn-primary");
		}

		if (frm.doc.quotation) {
			frm.add_custom_button(__("Open Quotation"), () => {
				frappe.set_route("Form", "Quotation", frm.doc.quotation);
			});
		}
	},
});

frappe.ui.form.on("Estimation Item", {
	item_code(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		if (row.markup_percent == null || row.markup_percent === "") {
			row.markup_percent = frm.doc.default_markup_percent;
		}
		apply_row_math(row);
		frm.refresh_field("items");
		apply_parent_math(frm);
	},
	qty: recalc_row,
	material_cost: recalc_row,
	labour_cost: recalc_row,
	outsourcing_cost: recalc_row,
	markup_percent: recalc_row,
	items_add(frm, cdt, cdn) {
		const row = locals[cdt][cdn];
		row.markup_percent = frm.doc.default_markup_percent;
		row.qty = row.qty || 1;
		frm.refresh_field("items");
	},
	items_remove(frm) {
		apply_parent_math(frm);
	},
});

function recalc_row(frm, cdt, cdn) {
	apply_row_math(locals[cdt][cdn]);
	frm.refresh_field("items");
	apply_parent_math(frm);
}

function apply_row_math(row) {
	const total_cost = flt(row.material_cost) + flt(row.labour_cost) + flt(row.outsourcing_cost);
	const selling_price = total_cost * (1 + flt(row.markup_percent) / 100);
	row.total_cost = total_cost;
	row.selling_price = selling_price;
	row.margin_percent = selling_price ? ((selling_price - total_cost) / selling_price) * 100 : 0;
	row.rate = flt(row.qty) ? selling_price / flt(row.qty) : 0;
}

function apply_parent_math(frm) {
	let material = 0;
	let labour = 0;
	let outsourcing = 0;
	let total_cost = 0;
	let selling_price = 0;

	(frm.doc.items || []).forEach((row) => {
		material += flt(row.material_cost);
		labour += flt(row.labour_cost);
		outsourcing += flt(row.outsourcing_cost);
		total_cost += flt(row.total_cost);
		selling_price += flt(row.selling_price);
	});

	frm.doc.material_cost = material;
	frm.doc.labour_cost = labour;
	frm.doc.outsourcing_cost = outsourcing;
	frm.doc.total_cost = total_cost;
	frm.doc.selling_price = selling_price;
	frm.doc.markup_percent = total_cost ? ((selling_price - total_cost) / total_cost) * 100 : 0;
	frm.doc.margin_percent = selling_price ? ((selling_price - total_cost) / selling_price) * 100 : 0;
	frm.refresh_fields([
		"material_cost",
		"labour_cost",
		"outsourcing_cost",
		"total_cost",
		"selling_price",
		"markup_percent",
		"margin_percent",
	]);
}
