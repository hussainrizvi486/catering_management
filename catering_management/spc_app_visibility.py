import frappe

SPC_LOGO = "/assets/catering_management/images/logo.png"
SPC_APP = "catering_management"
SPC_TITLE = "Sajid Pakwan Center"


def show_only_sajid_app(bootinfo):
    """Customize the legacy desktop grid and modern apps screen for client users."""
    if frappe.session.user in ("Administrator", "Guest"):
        return

    # New v16 apps screen.
    for app in bootinfo.get("app_data") or []:
        is_sajid = app.get("app_name") == SPC_APP
        app["on_apps_screen"] = is_sajid
        if is_sajid:
            app["app_logo_url"] = SPC_LOGO

    # Legacy v16 Desktop Icons grid: the screenshot's <img> reads these fields.
    for icon in bootinfo.get("desktop_icons") or []:
        if icon.get("name") == SPC_TITLE or icon.get("label") == SPC_TITLE:
            icon["icon_image"] = SPC_LOGO
            icon["logo_url"] = SPC_LOGO