import frappe
from frappe import _
from frappe.utils import get_url_to_form, today

from sales_crm.constants import OPEN_OPPORTUNITY_STATUSES

OVERDUE_TODO_PREFIX = "Overdue follow-up for Opportunity"


def notify_overdue_follow_ups():
	"""Daily job: flag overdue opportunities, email owners, and open a ToDo once."""
	opportunities = frappe.get_all(
		"Opportunity",
		filters={
			"status": ["in", list(OPEN_OPPORTUNITY_STATUSES)],
			"custom_next_follow_up_date": ["<", today()],
		},
		fields=["name", "customer_name", "opportunity_owner", "owner", "custom_next_follow_up_date", "title"],
	)

	for opp in opportunities:
		frappe.db.set_value("Opportunity", opp.name, "custom_is_follow_up_overdue", 1, update_modified=False)
		assignee = opp.opportunity_owner or opp.owner
		if not assignee:
			continue
		_ensure_overdue_todo(opp, assignee)
		_send_overdue_mail(opp, assignee)


def _ensure_overdue_todo(opp, assignee: str):
	description = _("{0} {1} (due {2})").format(
		OVERDUE_TODO_PREFIX, opp.name, opp.custom_next_follow_up_date
	)
	existing = frappe.db.exists(
		"ToDo",
		{
			"reference_type": "Opportunity",
			"reference_name": opp.name,
			"allocated_to": assignee,
			"status": "Open",
		},
	)
	if existing:
		return

	todo = frappe.get_doc(
		{
			"doctype": "ToDo",
			"description": description,
			"reference_type": "Opportunity",
			"reference_name": opp.name,
			"allocated_to": assignee,
			"date": today(),
			"priority": "High",
		}
	)
	todo.flags.ignore_permissions = True
	todo.insert()


def _send_overdue_mail(opp, assignee: str):
	email = frappe.db.get_value("User", assignee, "email")
	if not email:
		return

	subject = _("Overdue follow-up: {0}").format(opp.name)
	link = get_url_to_form("Opportunity", opp.name)
	message = _(
		"<p>The follow-up for Opportunity <a href='{0}'>{1}</a> ({2}) was due on {3} and is still open.</p>"
	).format(link, opp.name, opp.customer_name or opp.title or "", opp.custom_next_follow_up_date)

	try:
		frappe.sendmail(
			recipients=[email],
			subject=subject,
			message=message,
			reference_doctype="Opportunity",
			reference_name=opp.name,
			now=True,
		)
	except Exception:
		frappe.log_error(title="Sales CRM overdue follow-up mail failed")
