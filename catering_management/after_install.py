import frappe
import base64
import os
from frappe.utils.file_manager import save_file


def png_to_base64_info(file_path):
	with open(file_path, "rb") as image_file:
		encoded_string = base64.b64encode(image_file.read())
	file_name = os.path.basename(file_path)
	return {"filename": file_name, "base64": encoded_string.decode("utf-8")}


def after_install():
	WebsiteSettings = {}
	logo_object = png_to_base64_info("./assets/catering_management/images/logo.png")
	logo_file = save_file(
		logo_object.get("filename"),
		logo_object.get("base64"),
		"Website Settings",
		"Website Settings",
		decode=True,
		is_private=0,
	)
	if logo_file.name:
		WebsiteSettings["banner_image"] = logo_file.file_url
		NavbarSettings = {}
		NavbarSettings["app_logo"] = logo_file.file_url
		NavbarSettings["logo_width"] = 150
		WebsiteSettings["favicon"] = logo_file.file_url
		WebsiteSettings["splash_image"] = logo_file.file_url
		WebsiteSettings["app_logo"] = logo_file.file_url
		WebsiteSettings["footer_logo"] = logo_file.file_url
		frappe.db.set_value("Navbar Settings", "Navbar Settings", NavbarSettings)

	if WebsiteSettings:
		WebsiteSettings["title_prefix"] = "Sajid Pakwan Center"
		WebsiteSettings["app_name"] = "Sajid Pakwan Center"
		WebsiteSettings["copyright"] = "Sajid Pakwan Center"
		WebsiteSettings["footer_powered"] = "A product of Sajid Pakwan Center"
		WebsiteSettings["hide_footer_signup"] = 1
		WebsiteSettings["show_footer_on_login"] = 0
		WebsiteSettings["hide_login"] = 1
		WebsiteSettings["disable_signup"] = 1
		WebsiteSettings["show_language_picker"] = 1
		WebsiteSettings["copyright"] = "Sajid Pakwan Center"
		frappe.db.set_value("Website Settings", "Website Settings", WebsiteSettings)
		frappe.db.commit()

	frappe.db.sql("UPDATE `tabDesktop Icon` SET hidden = 1 WHERE name != 'Sajid Pakwan Center' ")
	if not frappe.db.get_value("Desktop Icon", "Sajid Pakwan Center"):
		desk_icon = frappe.new_doc("Desktop Icon")
		desk_icon.label = "Sajid Pakwan Center"
		desk_icon.link_type = "Workspace Sidebar"
		desk_icon.icon_type = "Link"
		desk_icon.standard = 0
		desk_icon.logo_url = logo_file.file_url
		desk_icon.app = "catering_management"
		desk_icon.flags.ignore_permissions = True
		desk_icon.flags.ignore_links = True
		desk_icon.save()

	frappe.db.sql(
		"UPDATE `tabDesktop Icon` SET hidden = 0, link_to = 'Sajid Pakwan Center', sidebar='Sajid Pakwan Center'  WHERE name = 'Sajid Pakwan Center'"
	)
	frappe.db.set_value("Desktop Settings", "Desktop Settings", {"desktop_page": "Desktop Icons"})
	frappe.db.commit()
