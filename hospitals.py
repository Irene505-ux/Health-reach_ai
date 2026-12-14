from urllib.parse import quote
from nicegui import ui
import appointments_db
import db

HOSPITALS_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

body {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    background: #f4f8fa;
    color: #0f172a;
    margin: 0;
    min-height: 100vh;
}

.top-nav {
    background: rgba(255, 255, 255, 0.94);
    backdrop-filter: blur(14px);
    border-bottom: 1px solid #e2e8f0;
}

.side-drawer {
    background: rgba(255, 255, 255, 0.97) !important;
    border-right: 1px solid #e2e8f0 !important;
}

.nav-item-active {
    background: rgba(13, 122, 131, 0.10);
    color: #0d7a83 !important;
    border: 1px solid rgba(13, 122, 131, 0.22);
}

.nav-item {
    color: #334155;
    border: 1px solid transparent;
    transition: background 0.15s ease, color 0.15s ease;
}

.nav-item:hover {
    background: #f1f5f9;
    color: #0f172a;
}

.directory-pill {
    background: #d9f2f0;
    color: #0b6b68;
    font-weight: 700;
    font-size: 11px;
    padding: 4px 12px;
    border-radius: 9999px;
}

.hosp-search-box {
    background: #ffffff;
    border: 1px solid #d0dce3;
    border-radius: 10px;
}

.hosp-search-box:focus-within {
    border-color: #0c747a;
}

.loc-pill-active {
    background: #0c747a !important;
    color: #ffffff !important;
    border: 1px solid #0c747a !important;
    border-radius: 9999px !important;
}

.loc-pill {
    background: #ffffff !important;
    color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 9999px !important;
}

.loc-pill:hover {
    border-color: #0c747a !important;
    color: #0c747a !important;
}

.hospital-card {
    background: #ffffff !important;
    border: 1px solid #dce6ec !important;
    border-radius: 14px !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.hospital-card:hover {
    transform: translateY(-2px);
    border-color: #93cfd3 !important;
    box-shadow: 0 12px 26px rgba(12, 116, 122, 0.08) !important;
}

.area-badge {
    background: #e1f4f4;
    color: #0d6f75;
    font-weight: 600;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 9999px;
}

.er-badge {
    background: #ecfdf5;
    color: #047857;
    border: 1px solid #a7f3d0;
    font-weight: 700;
    font-size: 10px;
    padding: 2px 8px;
    border-radius: 9999px;
}

.dept-chip {
    background: #f1f5f9;
    color: #334155;
    font-size: 11px;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 6px;
}

.details-btn {
    background: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.details-btn:hover {
    background: #f8fafc !important;
    border-color: #94a3b8 !important;
}

.book-visit-btn {
    background: #0c747a !important;
    color: #ffffff !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.book-visit-btn:hover {
    background: #095d62 !important;
}

.emergency-btn {
    background: #fff1f2 !important;
    color: #be123c !important;
    border: 1px solid #fecdd3 !important;
    border-radius: 8px !important;
}
"""

LOCATION_FILTERS = [
    "All Lagos",
    "Ikeja",
    "Victoria Island",
    "Lekki",
    "Ikoyi",
    "Surulere",
    "Yaba",
]

HOSPITALS_DATA = [
    {
        "name": "Lagoon Hospitals, Ikeja",
        "area": "Ikeja",
        "address": "17B Opebi Link Road, Ikeja, Lagos",
        "rating": "4.8",
        "er_24_7": True,
        "next_slot": "Today, 2:30 PM",
        "lead_clinician": "Dr. Folake Adeyemi, FWACP",
        "departments": ["Cardiology", "Emergency Care", "Internal Medicine", "Diagnostics"],
        "overview": "Multi-specialty acute care hospital in Ikeja with 24/7 emergency response, cardiac diagnostics, and inpatient wards.",
    },
    {
        "name": "Reddington Hospital, Victoria Island",
        "area": "Victoria Island",
        "address": "12 Idowu Martins Street, Victoria Island, Lagos",
        "rating": "4.9",
        "er_24_7": True,
        "next_slot": "Today, 4:00 PM",
        "lead_clinician": "Dr. Chinedu Nwosu, FWACP",
        "departments": ["Neurology", "Cardiology", "Critical Care", "Imaging"],
        "overview": "Tertiary medical center on Victoria Island known for neuro-care, cardiology consultations, and 24-hour emergency triage.",
    },
    {
        "name": "Evercare Hospital, Lekki",
        "area": "Lekki",
        "address": "1 Admiralty Way, Lekki Phase 1, Lagos",
        "rating": "4.9",
        "er_24_7": True,
        "next_slot": "Today, 3:15 PM",
        "lead_clinician": "Dr. Amina Bello, FMCpaed",
        "departments": ["Pediatrics", "Emergency Care", "Maternity", "Surgery"],
        "overview": "Full-service hospital in Lekki offering 24/7 emergency care, dedicated pediatric units, and surgical suites.",
    },
    {
        "name": "First Cardiology Consultants, Ikoyi",
        "area": "Ikoyi",
        "address": "25B Bourdillon Road, Ikoyi, Lagos",
        "rating": "4.9",
        "er_24_7": False,
        "next_slot": "Tomorrow, 10:30 AM",
        "lead_clinician": "Dr. Ibrahim Suleiman, FWACP",
        "departments": ["Cardiology", "ECG & Echo", "Preventive Care"],
        "overview": "Specialized heart and vascular center in Ikoyi focused on diagnostic cardiology, blood pressure management, and outpatient care.",
    },
    {
        "name": "LUTH (Lagos University Teaching Hospital)",
        "area": "Surulere",
        "address": "Idi-Araba / Surulere Axis, Lagos",
        "rating": "4.7",
        "er_24_7": True,
        "next_slot": "Tomorrow, 8:30 AM",
        "lead_clinician": "Dr. Ngozi Eze, FWACS",
        "departments": ["Orthopedics", "Emergency Care", "General Surgery", "Specialist Clinics"],
        "overview": "Major teaching and referral hospital serving Surulere and surrounding districts with broad specialist departments and trauma care.",
    },
    {
        "name": "Teju Specialist Hospital, Yaba",
        "area": "Yaba",
        "address": "116 Herbert Macaulay Way, Yaba, Lagos",
        "rating": "4.7",
        "er_24_7": True,
        "next_slot": "Today, 5:00 PM",
        "lead_clinician": "Dr. Tunde Bakare, MWACS",
        "departments": ["Dermatology", "Outpatient Care", "Lab & Pharmacy", "Urgent Care"],
        "overview": "Accessible clinic and hospital on the Yaba mainland corridor offering rapid outpatient visits, lab work, and skin/general care.",
    },
]


def _lookup_user(token: str, username: str) -> dict | None:
    if token:
        with db.get_connection() as conn:
            row = conn.execute(
                """
                SELECT u.username, u.first_name, u.last_name, u.email, u.created_at
                FROM sessions s
                JOIN users u ON u.username = s.username
                WHERE s.token = ?
                """,
                (token,),
            ).fetchone()
            if row:
                return dict(row)

    if username.strip():
        clean_user = username.strip().lower()
        with db.get_connection() as conn:
            row = conn.execute(
                "SELECT username, first_name, last_name, email, created_at FROM users WHERE username = ?",
                (clean_user,),
            ).fetchone()
            if row:
                return dict(row)

    return None


def _sign_out(token: str) -> None:
    if token:
        with db.get_connection() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
            conn.commit()
    ui.navigate.to("/")


def _nav_url(path: str, token: str, username: str) -> str:
    params = []
    if token:
        params.append(f"token={quote(token)}")
    if username:
        params.append(f"username={quote(username)}")
    return f"{path}?{'&'.join(params)}" if params else path


@ui.page("/hospitals")
def hospitals_page(token: str = "", username: str = "", area: str = "All Lagos") -> None:
    ui.add_head_html(f"<style>{HOSPITALS_CSS}</style>")
    user = _lookup_user(token, username)

    display_name = (
        f"{user['first_name']} {user['last_name']}".strip()
        if user
        else "Clinical Guest"
    )
    active_username = user["username"] if user else (username.strip().lower() or "guest")

    initial_area = area if area in LOCATION_FILTERS else "All Lagos"
    selected_location = {"value": initial_area}
    search_query = {"value": ""}
    booking_hosp: dict = {}
    pill_buttons: dict[str, ui.button] = {}

    @ui.refreshable
    def render_appt_badge() -> None:
        pending_cnt = appointments_db.get_pending_count(active_username)
        ui.label(str(pending_cnt)).classes(
            "text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-teal-700 text-white"
        )

    # Details & Booking Dialogs
    with ui.dialog() as details_dialog, ui.card().classes("w-full max-w-md rounded-2xl p-5"):
        d_area = ui.label("").classes("area-badge")
        d_name = ui.label("").classes("text-lg font-extrabold text-slate-900 mt-2")
        d_addr = ui.label("").classes("text-xs font-semibold text-slate-600")
        d_depts = ui.label("").classes("text-xs font-medium text-teal-800 mt-2")
        d_overview = ui.label("").classes("text-xs text-slate-600 leading-relaxed mt-1")
        d_slot = ui.label("").classes("text-xs font-bold text-emerald-700 mt-2")
        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Close", on_click=details_dialog.close).props("outline no-caps dense").classes(
                "rounded-lg text-xs"
            )

    with ui.dialog() as book_dialog, ui.card().classes("w-full max-w-md rounded-2xl p-5"):
        ui.label("Book Hospital Visit").classes("text-lg font-extrabold text-slate-900")
        b_hosp = ui.label("").classes("text-xs font-semibold text-teal-800")
        b_addr = ui.label("").classes("text-xs text-slate-500 mb-2")
        b_mode = ui.select(
            ["In-Person Clinic Visit", "Video / Telehealth"],
            value="In-Person Clinic Visit",
        ).props("outlined dense").classes("w-full text-xs")
        b_dept = ui.input(placeholder="Department or reason for visit (optional)").props("outlined dense").classes(
            "w-full text-xs mt-2"
        )

        def confirm_booking() -> None:
            if not booking_hosp:
                return
            primary_dept = booking_hosp["departments"][0] if booking_hosp.get("departments") else "General Care"
            appointments_db.create_appointment(
                username=active_username,
                doctor_name=booking_hosp["lead_clinician"],
                specialty=primary_dept,
                hospital=booking_hosp["name"],
                area=booking_hosp["area"],
                visit_mode=b_mode.value or "In-Person Clinic Visit",
                scheduled_slot=booking_hosp["next_slot"],
                reason_note=b_dept.value or f"Hospital visit at {booking_hosp['name']}",
            )
            book_dialog.close()
            render_appt_badge.refresh()
            ui.notify(
                f"Booked at {booking_hosp['name']}! Added to Appointments as Pending.",
                type="positive",
            )

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancel", on_click=book_dialog.close).props("outline no-caps dense").classes(
                "rounded-lg text-xs"
            )
            ui.button("Confirm Visit", on_click=confirm_booking).props("unelevated no-caps dense").classes(
                "book-visit-btn px-4 py-1.5 text-xs"
            )

    def open_details(hosp: dict) -> None:
        d_area.text = f"{hosp['area']}, Lagos"
        d_name.text = hosp["name"]
        d_addr.text = hosp["address"]
        d_depts.text = "Departments: " + ", ".join(hosp["departments"])
        d_overview.text = hosp["overview"]
        d_slot.text = f"Next available slot: {hosp['next_slot']}  (★ {hosp['rating']})"
        details_dialog.open()

    def open_booking(hosp: dict) -> None:
        booking_hosp.clear()
        booking_hosp.update(hosp)
        b_hosp.text = f"{hosp['name']} ({hosp['area']})"
        b_addr.text = f"{hosp['address']} • Next slot: {hosp['next_slot']}"
        b_dept.value = ""
        book_dialog.open()

    # Closable Left Side Navbar
    drawer = ui.left_drawer(value=True, elevated=False).classes("side-drawer p-4")

    with drawer:
        with ui.column().classes("w-full h-full justify-between gap-4"):
            with ui.column().classes("w-full gap-3"):
                with ui.row().classes("w-full items-center justify-between pb-2 border-b border-slate-200"):
                    with ui.row().classes("items-center gap-2"):
                        ui.icon("health_and_safety", size="22px").style("color: #0d7a83;")
                        ui.label("HealthReach.AI").classes("font-extrabold text-sm tracking-tight text-slate-900")
                        ui.label("v2.4").classes(
                            "text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200"
                        )
                    ui.button(icon="close", on_click=drawer.hide).props("flat round dense size=sm color=grey-7")

                ui.input(placeholder="Search shortcut  ⌘K").props("outlined dense rounded").classes(
                    "w-full text-xs bg-slate-50"
                )

                ui.label("NAVIGATION").classes("text-[10px] font-bold tracking-wider text-slate-400 px-1 mt-1")

                with ui.row().classes(
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/dashboard", token, active_username))):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("dashboard", size="18px")
                        ui.label("Dashboard")

                with ui.row().classes(
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/ai-assistant", token, active_username))):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("smart_toy", size="18px")
                        ui.label("AI Assistant")
                    ui.label("AI").classes(
                        "text-[10px] font-bold px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800"
                    )

                with ui.row().classes(
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/doctors", token, active_username))):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("medical_services", size="18px")
                        ui.label("Doctors")

                with ui.row().classes(
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/appointments", token, active_username))):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("event_available", size="18px")
                        ui.label("Appointments")
                    render_appt_badge()

                with ui.row().classes(
                    "nav-item-active w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-bold"
                ):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("local_hospital", size="18px")
                        ui.label("Hospitals")

                with ui.row().classes(
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/knowledge-hub", token, active_username))):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("menu_book", size="18px")
                        ui.label("Knowledge Hub")

            with ui.column().classes("w-full gap-2.5 pt-3 border-t border-slate-200"):
                ui.button(
                    "EMERGENCY HELPLINE",
                    icon="sos",
                    on_click=lambda: ui.notify(
                        "Emergency Helpline: Call 112 (Nigeria Toll-Free) or 767 (Lagos Emergency).",
                        type="warning",
                    ),
                ).props("unelevated no-caps").classes("emergency-btn w-full py-2 text-[11px] font-bold")

                ui.button(
                    "Sign Out" if user else "Sign In",
                    icon="logout" if user else "login",
                    on_click=lambda: _sign_out(token),
                ).props("outline no-caps dense").classes("w-full rounded-lg text-xs font-semibold text-slate-700 py-1.5")

    # Top Bar
    with ui.row().classes("top-nav w-full items-center justify-between px-5 py-2.5 sticky top-0 z-20"):
        with ui.row().classes("items-center gap-3"):
            ui.button(icon="menu", on_click=drawer.toggle).props("flat round dense color=slate-8")
            with ui.row().classes("items-center gap-2"):
                ui.icon("local_hospital", size="22px").style("color: #0d7a83;")
                ui.label("Hospital Directory").classes("font-extrabold text-base tracking-tight text-slate-900")
                ui.label("Lagos Network").classes(
                    "text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200"
                )

        with ui.row().classes("items-center gap-2.5"):
            ui.label(display_name).classes("hidden sm:block text-xs font-semibold text-slate-600")
            ui.button(
                "EMERGENCY HELPLINE",
                icon="sos",
                on_click=lambda: ui.notify(
                    "Emergency Helpline: Call 112 (Nigeria Toll-Free) or 767 (Lagos Emergency).",
                    type="warning",
                ),
            ).props("unelevated no-caps dense").classes("emergency-btn hidden sm:flex px-3 py-1 text-[11px] font-bold")
            ui.button(
                "Sign Out" if user else "Sign In",
                icon="logout" if user else "login",
                on_click=lambda: _sign_out(token),
            ).props("outline no-caps dense").classes("rounded-lg text-xs font-semibold text-slate-700 px-2.5")

    # Main Centered Page Container
    with ui.column().classes("w-full max-w-6xl mx-auto px-6 py-7 gap-5"):

        with ui.column().classes("w-full gap-2"):
            with ui.row().classes("items-center gap-2"):
                ui.label("• Lagos Hospital Network • Select an Area or Browse All").classes("directory-pill")
            ui.label("Hospitals Near You").classes(
                "text-3xl sm:text-[34px] font-extrabold tracking-tight text-slate-900 leading-tight"
            )
            ui.label(
                "Browse all partner hospitals across Lagos or filter by neighborhood to find care near your selected location."
            ).classes("text-sm text-slate-600 max-w-2xl")

        @ui.refreshable
        def render_hospital_grid() -> None:
            q = search_query["value"].strip().lower()
            loc = selected_location["value"]

            filtered = []
            for hosp in HOSPITALS_DATA:
                matches_loc = loc == "All Lagos" or hosp["area"] == loc
                dept_text = " ".join(hosp["departments"]).lower()
                matches_q = (
                    not q
                    or q in hosp["name"].lower()
                    or q in hosp["area"].lower()
                    or q in hosp["address"].lower()
                    or q in dept_text
                )
                if matches_loc and matches_q:
                    filtered.append(hosp)

            scope_label = (
                "Showing all hospitals across Lagos"
                if loc == "All Lagos"
                else f"Showing hospitals near {loc}, Lagos"
            )
            ui.label(f"{scope_label} ({len(filtered)})").classes("text-xs font-bold text-slate-500")

            if not filtered:
                with ui.card().classes("hospital-card w-full p-8 text-center").props("flat"):
                    ui.label(f"No hospitals found for '{loc}' with your current filter.").classes(
                        "text-sm font-bold text-slate-800"
                    )
                    ui.label("Choose 'All Lagos' or clear your search to view all hospitals.").classes(
                        "text-xs text-slate-500 mt-1"
                    )
                return

            with ui.grid().classes("w-full grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"):
                for hosp in filtered:
                    with ui.card().classes("hospital-card p-5 justify-between gap-4").props("flat"):
                        with ui.column().classes("w-full gap-2.5"):
                            with ui.row().classes("w-full items-start justify-between gap-2"):
                                with ui.row().classes("items-center gap-2 flex-wrap"):
                                    ui.label(hosp["area"]).classes("area-badge")
                                    if hosp["er_24_7"]:
                                        ui.label("24/7 ER").classes("er-badge")

                                with ui.row().classes("items-center gap-1 shrink-0 text-xs font-bold text-slate-800"):
                                    ui.icon("star", size="14px").style("color: #0d7a83;")
                                    ui.label(hosp["rating"])

                            ui.label(hosp["name"]).classes(
                                "text-base font-extrabold text-slate-900 leading-snug"
                            )
                            ui.label(hosp["address"]).classes("text-xs text-slate-500 leading-snug")

                            with ui.row().classes("items-center gap-1.5 flex-wrap pt-1"):
                                for dept in hosp["departments"][:3]:
                                    ui.label(dept).classes("dept-chip")

                        with ui.column().classes("w-full gap-2.5 pt-3 border-t border-slate-100"):
                            with ui.row().classes("w-full items-center justify-between text-xs"):
                                with ui.row().classes("items-center gap-1.5 text-slate-500"):
                                    ui.icon("circle", size="8px").style("color: #0d9488;")
                                    ui.label("Next slot:")
                                ui.label(hosp["next_slot"]).classes("font-bold text-slate-900")

                            with ui.row().classes("w-full items-center gap-2.5"):
                                ui.button(
                                    "Details",
                                    on_click=lambda _, h=hosp: open_details(h),
                                ).props("unelevated no-caps").classes("details-btn flex-1 py-2 text-xs")
                                ui.button(
                                    "Book Visit",
                                    on_click=lambda _, h=hosp: open_booking(h),
                                ).props("unelevated no-caps").classes("book-visit-btn flex-1 py-2 text-xs")

        def on_search_change(e) -> None:
            search_query["value"] = e.value or ""
            render_hospital_grid.refresh()

        def select_location(loc_name: str) -> None:
            selected_location["value"] = loc_name
            for name, btn in pill_buttons.items():
                if name == loc_name:
                    btn.classes(replace="loc-pill-active px-4 py-1.5 text-xs font-semibold")
                else:
                    btn.classes(replace="loc-pill px-4 py-1.5 text-xs font-semibold")
            render_hospital_grid.refresh()

        with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
            with ui.row().classes("hosp-search-box items-center gap-2 px-3 py-1 w-full sm:w-80"):
                ui.icon("search", size="18px").classes("text-slate-400")
                ui.input(
                    placeholder="Search hospital, area, or department...",
                    on_change=on_search_change,
                ).props("borderless dense").classes("flex-1 text-xs")

            with ui.row().classes("items-center gap-2 flex-wrap"):
                for loc_name in LOCATION_FILTERS:
                    is_active = loc_name == selected_location["value"]
                    cls = (
                        "loc-pill-active px-4 py-1.5 text-xs font-semibold"
                        if is_active
                        else "loc-pill px-4 py-1.5 text-xs font-semibold"
                    )
                    btn = ui.button(
                        loc_name,
                        on_click=lambda _, l=loc_name: select_location(l),
                    ).props("unelevated no-caps dense").classes(cls)
                    pill_buttons[loc_name] = btn

        render_hospital_grid()

        # Footer
        with ui.row().classes(
            "w-full items-center justify-between pt-4 mt-2 border-t border-slate-200/80 text-xs text-slate-500 flex-wrap gap-2"
        ):
            ui.label("© 2026 HealthReach.AI. All rights reserved.")
            with ui.row().classes("items-center gap-5"):
                ui.link("Privacy Policy", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Terms of Service", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Clinical Support", "#").classes("no-underline text-slate-500 hover:text-slate-800")