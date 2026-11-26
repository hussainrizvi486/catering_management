"""Read-only business summary for Sajid Pakwan Center.

Totals are calculated from records the signed-in user can read.
Amounts are in the selected company's currency; invoice receivables/payables
are restricted to invoices in that currency to avoid mixed-currency totals.
"""
import frappe
from frappe.utils import getdate, nowdate, flt


def _date_window(period):
    now = getdate(nowdate())
    if period == "today":
        return [str(now), str(now)]
    if period == "month":
        return [str(now.replace(day=1)), str(now)]
    if period == "year":
        return [str(now.replace(month=1, day=1)), str(now)]
    return None


def _filters(company, date_field=None, window=None, **extra):
    values = {"company": company, **extra}
    if date_field and window:
        values[date_field] = ["between", window]
    return values


def _allowed(doctype):
    return frappe.has_permission(doctype, "read")


def _list(doctype, **kwargs):
    if not _allowed(doctype):
        return []
    return frappe.get_list(doctype, **kwargs)


def _agg(doctype, field, filters):
    if not _allowed(doctype):
        return {"amount": None, "count": None}
    result = frappe.get_list(
        doctype,
        fields=[{"SUM": field, "as": "amount"}, {"COUNT": "name", "as": "qty"}],
        filters=filters,
        limit_page_length=1,
    )
    row = result[0] if result else {}
    return {"amount": flt(row.get("amount")), "count": int(row.get("qty") or 0)}


def _count(doctype):
    if not _allowed(doctype):
        return None
    result = frappe.get_list(doctype, fields=[{"COUNT": "name", "as": "qty"}], limit_page_length=1)
    return int(result[0].get("qty") or 0) if result else 0


@frappe.whitelist()
def get_business_dashboard(period="month"):
    """Return permission-filtered read-only dashboard data."""
    if frappe.session.user == "Guest":
        frappe.throw("Please log in", frappe.PermissionError)
    if period not in {"today", "month", "year", "all"}:
        frappe.throw("Invalid date range")

    # Only a company the current user may access can be selected.
    companies = _list("Company", fields=["name", "default_currency"], limit_page_length=100)
    preferred = frappe.defaults.get_user_default("Company")
    if companies:
        active = next((c for c in companies if c.name == preferred), companies[0])
        company = active.name
        currency = active.default_currency or "PKR"
    else:
        # Some cashier roles can read orders but not the Company master.
        visible = _list("Sales Order", fields=["company"], limit_page_length=1)
        company = preferred or (visible[0].company if visible else None)
        if not company:
            frappe.throw("Set a default company for this user", frappe.PermissionError)
        currency = frappe.get_cached_value("Company", company, "default_currency") or "PKR"
    window = _date_window(period)

    order_filters = _filters(company, "transaction_date", window)
    receivables_filters = _filters(
        company, "posting_date", window,
        docstatus=1, currency=currency, outstanding_amount=[">", 0],
    )
    payables_filters = dict(receivables_filters)
    received_filters = _filters(company, "posting_date", window, docstatus=1, payment_type="Receive", party_type="Customer")
    paid_filters = _filters(company, "posting_date", window, docstatus=1, payment_type="Pay", party_type="Supplier")

    order_counts = {"total": None, "complete": None, "pending": None, "draft": None, "cancelled": None, "statuses": []}
    recent_orders = []
    if _allowed("Sales Order"):
        grouped = _list("Sales Order", fields=["status", "docstatus", {"COUNT": "name", "as": "qty"}],
                        filters=order_filters, group_by="status, docstatus", limit_page_length=0)
        counts = {"total": 0, "complete": 0, "pending": 0, "draft": 0, "cancelled": 0}
        for row in grouped:
            n = int(row.qty or 0)
            status = row.status or "Other"
            state = int(row.docstatus or 0)
            counts["total"] += n
            if state == 2:
                counts["cancelled"] += n
            elif state == 0:
                counts["draft"] += n
            elif status in {"Completed", "Closed"}:
                counts["complete"] += n
            else:
                counts["pending"] += n
            order_counts["statuses"].append({"label": status, "count": n})
        order_counts.update(counts)
        recent_orders = _list(
            "Sales Order", fields=["name", "customer_name", "status", "transaction_date", "grand_total"],
            filters=order_filters, order_by="transaction_date desc, creation desc", limit_page_length=7)

    received = _agg("Payment Entry", "base_received_amount", received_filters)
    paid = _agg("Payment Entry", "base_paid_amount", paid_filters)
    pending_customer = _agg("Sales Invoice", "outstanding_amount", receivables_filters)
    pending_supplier = _agg("Purchase Invoice", "outstanding_amount", payables_filters)
    invoice_sales = _agg("Sales Invoice", "base_grand_total", _filters(company, "posting_date", window, docstatus=1))
    customer_count = _count("Customer")
    supplier_count = _count("Supplier")

    customer_dues = _list(
        "Sales Invoice", fields=["customer", {"SUM": "outstanding_amount", "as": "amount"}, {"COUNT": "name", "as": "invoices"}],
        filters=receivables_filters, group_by="customer", order_by="amount desc", limit_page_length=6)
    supplier_dues = _list(
        "Purchase Invoice", fields=["supplier", {"SUM": "outstanding_amount", "as": "amount"}, {"COUNT": "name", "as": "invoices"}],
        filters=payables_filters, group_by="supplier", order_by="amount desc", limit_page_length=6)
    recent_payments = _list(
        "Payment Entry", fields=["name", "posting_date", "party_name", "party", "payment_type", "base_received_amount", "base_paid_amount"],
        filters=_filters(company, "posting_date", window, docstatus=1, payment_type=["in", ["Receive", "Pay"]]),
        order_by="posting_date desc, creation desc", limit_page_length=8)

    return {
        "company": company, "currency": currency, "period": period,
        "period_note": "Period-wise totals. Customer/supplier dues are based on submitted invoices in company currency.",
        "orders": order_counts,
        "received": received, "paid": paid,
        "pending_customer": pending_customer, "pending_supplier": pending_supplier,
        "invoice_sales": invoice_sales, "customer_count": customer_count, "supplier_count": supplier_count,
        "customer_dues": customer_dues, "supplier_dues": supplier_dues,
        "recent_orders": recent_orders, "recent_payments": recent_payments,
    }
