import frappe

ENIGMAERP_TITLE = "SAJID Pakwaan Center"
ENIGMAERP_LOGO = "/assets/catering_management/images/logo.png"


def apply_erpnext_branding():
    try:
        erpnext_hooks = frappe.get_module("erpnext.hooks")
    except ImportError:
        return

    entries = getattr(erpnext_hooks, "add_to_apps_screen", None) or []
    if any(entry.get("title") == ENIGMAERP_TITLE for entry in entries):
        return

    erpnext_hooks.add_to_apps_screen = [
        {**entry, "title": ENIGMAERP_TITLE, "logo": ENIGMAERP_LOGO}
        if entry.get("name") == "erpnext"
        else entry
        for entry in entries
    ]


def before_request():
    apply_erpnext_branding()


def before_job():
    apply_erpnext_branding()