const original = frappe.listview_settings["Opportunity"] || {};
const original_indicator = original.get_indicator;
const original_onload = original.onload;
const original_fields = original.add_fields || [];

frappe.listview_settings["Opportunity"] = Object.assign({}, original, {
	add_fields: original_fields.concat([
		"custom_temperature",
		"custom_next_follow_up_date",
		"custom_is_follow_up_overdue",
		"status",
	]),
	get_indicator(doc) {
		const open_statuses = ["Open", "Quotation", "Replied"];
		const is_open = open_statuses.includes(doc.status);
		const is_overdue =
			doc.custom_next_follow_up_date &&
			is_open &&
			frappe.datetime.get_diff(frappe.datetime.nowdate(), doc.custom_next_follow_up_date) > 0;

		if (is_overdue) {
			return [
				__("Overdue Follow-up"),
				"red",
				"custom_next_follow_up_date,<,Today|status,in,Open,Quotation,Replied",
			];
		}

		if (original_indicator) {
			return original_indicator(doc);
		}
		return [__(doc.status), frappe.utils.guess_colour(doc.status), "status,=," + doc.status];
	},
	onload(listview) {
		if (original_onload) {
			original_onload(listview);
		}
		listview.page.add_inner_button(__("Overdue Follow-ups"), () => {
			frappe.set_route("query-report", "Overdue Follow-ups");
		});
	},
	formatters: Object.assign({}, original.formatters || {}, {
		custom_temperature(value) {
			if (!value) {
				return "";
			}
			const color = { Hot: "red", Warm: "orange", Cold: "blue" }[value] || "gray";
			return `<span class="indicator-pill ${color} filterable ellipsis">${__(value)}</span>`;
		},
	}),
});
