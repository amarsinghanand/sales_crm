# Sales CRM for ERPNext

Custom Frappe app that adds an **Estimation** step to the standard ERPNext CRM / selling flow:

**Lead → Opportunity → Estimation → Quotation → Follow-up → Won / Lost**

It extends ERPNext instead of replacing it. Lead, Opportunity, and Quotation stay standard. Estimation is the only new transactional DocType.

---

## 1. Git repository

Local Git repo (branch `main`):

```text
/home/amar-singh-anand/frappe/frappe-bench/apps/sales_crm
```

This bench does not have the GitHub CLI (`gh`). To publish:

```bash
cd /home/amar-singh-anand/frappe/frappe-bench/apps/sales_crm
git remote add origin git@github.com:<your-org>/sales_crm.git
git push -u origin main
```

The app is already installed on `site1.local`.

---

## 2. Installation

Requires **Frappe v15** and **ERPNext v15**.

```bash
cd /path/to/frappe-bench

# from a Git remote
bench get-app sales_crm https://github.com/<org>/sales_crm.git --branch main

# or, if the app is already under apps/sales_crm
bench pip install -e apps/sales_crm

bench --site <site-name> install-app sales_crm
bench --site <site-name> migrate
bench build --app sales_crm
bench --site <site-name> clear-cache
bench restart
```

On this bench the site is `site1.local`:

```bash
bench --site site1.local install-app sales_crm
bench --site site1.local migrate
```

Assign users:

| Role | Access |
|---|---|
| **Sales User** | Own Opportunities and Estimations |
| **Sales Manager** | All Opportunities and Estimations |

ERPNext already ships these roles. The app reuses them.

---

## 3. Demo recording (5–10 minutes)

Record the Desk UI covering this script:

1. Open workspace **Sales CRM** and show the pipeline cards and Hot / Warm / Cold chart.
2. Create a **Lead**, set Hot / Warm / Cold, convert to **Customer** then **Opportunity** (standard ERPNext).
3. On the Opportunity, set Expected Value, Probability %, Expected Closing Date, Next Follow-up Date (yesterday), and temperature **Hot**. Save. Show the red overdue banner and list indicator.
4. **Create → Estimation**. Enter Item, Qty, Material / Labour / Outsourcing cost, Markup %. Show Total Cost, Selling Price, Margin %.
5. Submit the Estimation (Approved), click **Create Quotation**. Show the draft ERPNext Quotation with rates from the Estimation.
6. Submit the Quotation. Show Opportunity status **Quotation**.
7. Mark the Opportunity **Lost** with a Lost Reason, then reopen another deal and convert via Quotation **Ordered** / Opportunity **Converted** for Won.
8. Open reports **Overdue Follow-ups** and **Sales Pipeline Summary**.
9. Log in as a Sales User vs Sales Manager and show record visibility.

---

## 4. Architecture

The design rule is: **use ERPNext documents for the pipeline, add custom fields and one new document only where ERPNext has no equivalent.**

```text
Lead (standard)
  └─ Opportunity (standard + CRM tracking fields)
        └─ Estimation (custom, submittable)
              └─ Quotation (standard, linked via custom_estimation)
                    └─ Won (Opportunity status Converted)
                    └─ Lost (Opportunity status Lost)
```

- **Lead / Opportunity / Quotation** are not copied into new DocTypes.
- **Expected Closing Date**, **Probability %**, and structured **Lost Reasons** already exist on Opportunity. They are reused.
- **Expected Value** is a custom field kept in sync with `opportunity_amount` so standard CRM reports still work.
- **Custom Fields** on Lead / Opportunity / Quotation are shipped as fixtures (`sales_crm/fixtures/custom_field.json`) and synced on install/migrate.
- **Sales User / Sales Manager** and **Sales Stage** masters are seeded in patches (`patches/v1_1`). `after_install` calls the same helpers because first `install-app` marks patches completed without running them.
- **Estimation** is the only new transaction. Submit = Approved. **Create Quotation** inserts a draft ERPNext Quotation (party, items, rates) and stamps `custom_estimation`.
- **Overdue follow-ups** are handled three ways: list/form highlight, script report + number card, daily scheduler + standard Notification (`Days After` on Next Follow-up Date).
- **Permissions** stay on ERPNext roles. Sales User is restricted with `permission_query_conditions` / `has_permission` on Opportunity, and `if_owner` on Estimation. Sales Manager is unrestricted.

Formulas (line totals, not per-unit):

```text
Total Cost    = Material + Labour + Outsourcing
Selling Price = Total Cost × (1 + Markup % / 100)
Margin %      = (Selling Price − Total Cost) / Selling Price × 100
Rate          = Selling Price / Qty   →  Quotation Item.rate
Weighted Pipeline = Σ Expected Value × Probability % / 100   (open opportunities)
```

---

## 5. Standard ERPNext DocTypes used

| DocType | Role in this app |
|---|---|
| Lead | Pipeline start |
| Opportunity | Deal tracking, CRM fields, Won/Lost |
| Opportunity Item | Copied into Estimation when present |
| Opportunity Lost Reason | Structured lost reasons |
| Sales Stage | Workflow stages |
| Customer | Party on Estimation / Quotation |
| Item / UOM | Estimation and Quotation lines |
| Quotation / Quotation Item | Commercial offer created from Estimation |
| Company / Currency | Company context |
| ToDo | Overdue follow-up task |
| Notification | Email / system alert for overdue follow-up |
| User / Role | Sales User, Sales Manager |
| Dashboard / Number Card / Dashboard Chart / Workspace | Desk UI |

---

## 6. Custom DocTypes created

| DocType | Type | Purpose |
|---|---|---|
| **Estimation** | Submittable | Costing + markup before Quotation |
| **Estimation Item** | Child table | Item / Scope, qty, costs, markup, selling price, margin |

Custom fields (not DocTypes) on standard documents:

- Opportunity: Hot / Warm / Cold, Next Follow-up Date, Last Activity Date, Expected Value, Lost Reason, Follow-up Overdue (internal)
- Quotation: Estimation
- Lead: Hot / Warm / Cold, Next Follow-up Date

---

## 7. Time taken

About **3.5 hours** including design, implementation, install, and documentation.

---

## Permissions

| | Sales User | Sales Manager |
|---|---|---|
| Opportunity | Own (`owner` or `opportunity_owner`) | All |
| Estimation | Own (`if_owner` + submit) | All, including cancel / amend |
| Quotation | Standard ERPNext Sales User perms | Standard ERPNext Sales Manager perms |

---

## License

MIT
