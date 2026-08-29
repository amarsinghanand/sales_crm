def get_opportunity_dashboard(data):
	data.setdefault("transactions", [])
	data["transactions"].append({"label": "Sales CRM", "items": ["Estimation"]})
	return data
