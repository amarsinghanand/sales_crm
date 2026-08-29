frappe.listview_settings["Estimation"] = {
	add_fields: ["status", "customer", "selling_price", "opportunity"],
	get_indicator(doc) {
		const colors = {
			Draft: "gray",
			Approved: "green",
			Quoted: "blue",
			Cancelled: "red",
		};
		return [__(doc.status), colors[doc.status] || "gray", "status,=," + doc.status];
	},
};
