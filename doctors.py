from urllib.parse import quote
from nicegui import ui
import appointments_db
import db

DOCTORS_CSS = """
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

.doc-search-box {
    background: #ffffff;
    border: 1px solid #d0dce3;
    border-radius: 10px;
}

.doc-search-box:focus-within {
    border-color: #0c747a;
}

.spec-pill-active {
    background: #0c747a !important;
    color: #ffffff !important;
    border: 1px solid #0c747a !important;
    border-radius: 9999px !important;
}

.spec-pill {
    background: #ffffff !important;
    color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 9999px !important;
}

.spec-pill:hover {
    border-color: #0c747a !important;
    color: #0c747a !important;
}

.doctor-card {
    background: #ffffff !important;
    border: 1px solid #dce6ec !important;
    border-radius: 14px !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.doctor-card:hover {
    transform: translateY(-2px);
    border-color: #93cfd3 !important;
    box-shadow: 0 12px 26px rgba(12, 116, 122, 0.08) !important;
}

.spec-badge {
    background: #e1f4f4;
    color: #0d6f75;
    font-weight: 600;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 9999px;
}

.profile-btn {
    background: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.profile-btn:hover {
    background: #f8fafc !important;
    border-color: #94a3b8 !important;
}

.book-btn {
    background: #0c747a !important;
    color: #ffffff !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.book-btn:hover {
    background: #095d62 !important;
}

.emergency-btn {
    background: #fff1f2 !important;
    color: #be123c !important;
    border: 1px solid #fecdd3 !important;
    border-radius: 8px !important;
}
"""

SPECIALTIES = [
    "All Specialties",
    "Cardiology",
    "General Medicine",
    "Pediatrics",
    "Dermatology",
    "Neurology",
    "Orthopedics",
]

DOCTORS_DATA = [
    {
        "name": "Dr. Folake Adeyemi",
        "credentials": "FWACP",
        "specialty": "General Medicine",
        "hospital": "Lagoon Hospitals, Ikeja",
        "area": "Ikeja",
        "rating": "4.9",
        "experience": "11 yrs exp",
        "next_slot": "Today, 2:30 PM",
        "bio": "Consultant internist and primary care physician in Ikeja focusing on diagnostics, chronic condition care, and adult wellness.",
    },
    {
        "name": "Dr. Chinedu Nwosu",
        "credentials": "FWACP",
        "specialty": "Neurology",
        "hospital": "Reddington Hospital, Victoria Island",
        "area": "Victoria Island",
        "rating": "4.8",
        "experience": "14 yrs exp",
        "next_slot": "Today, 4:00 PM",
        "bio": "Neurologist on Victoria Island experienced in migraines, stroke prevention, neuropathies, and outpatient neurological evaluations.",
    },
    {
        "name": "Dr. Amina Bello",
        "credentials": "FMCpaed",
        "specialty": "Pediatrics",
        "hospital": "Evercare Hospital, Lekki",
        "area": "Lekki",
        "rating": "4.9",
        "experience": "9 yrs exp",
        "next_slot": "Today, 3:15 PM",
        "bio": "Pediatric specialist in Lekki providing acute fever care, childhood immunizations, growth checks, and family guidance.",
    },
    {
        "name": "Dr. Ibrahim Suleiman",
        "credentials": "FWACP",
        "specialty": "Cardiology",
        "hospital": "First Cardiology Consultants, Ikoyi",
        "area": "Ikoyi",
        "rating": "4.9",
        "experience": "16 yrs exp",
        "next_slot": "Tomorrow, 10:30 AM",
        "bio": "Senior cardiologist in Ikoyi specializing in hypertension management, chest discomfort evaluations, and preventive heart health.",
    },
    {
        "name": "Dr. Ngozi Eze",
        "credentials": "FWACS",
        "specialty": "Orthopedics",
        "hospital": "LUTH, Surulere",
        "area": "Surulere",
        "rating": "4.7",
        "experience": "12 yrs exp",
        "next_slot": "Tomorrow, 8:30 AM",
        "bio": "Orthopedic surgeon in Surulere managing joint pain, sports injuries, fractures, and mobility rehabilitation.",
    },
    {
        "name": "Dr. Tunde Bakare",
        "credentials": "MWACS",
        "specialty": "Dermatology",
        "hospital": "Teju Specialist Hospital, Yaba",
        "area": "Yaba",
        "rating": "4.8",
        "experience": "8 yrs exp",
        "next_slot": "Today, 5:00 PM",
        "bio": "Dermatology and outpatient specialist in Yaba treating rashes, allergies, pigment concerns, and skin infections.",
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


@ui.page("/doctors")
def doctors_page(token: str = "", username: str = "") -> None:
    ui.add_head_html(f"<style>{DOCTORS_CSS}</style>")
    user = _lookup_user(token, username)

    display_name = (
        f"{user['first_name']} {user['last_name']}".strip()
        if user
        else "Clinical Guest"
    )
    active_username = user["username"] if user else (username.strip().lower() or "guest")

    selected_specialty = {"value": "All Specialties"}
    search_query = {"value": ""}
    booking_doc: dict = {}
    pill_buttons: dict[str, ui.button] = {}

    @ui.refreshable
    def render_appt_badge() -> None:
        pending_cnt = appointments_db.get_pending_count(active_username)
        ui.label(str(pending_cnt)).classes(
            "text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-teal-700 text-white"
        )

    with ui.dialog() as profile_dialog, ui.card().classes("w-full max-w-md rounded-2xl p-5"):
        p_spec = ui.label("").classes("spec-badge")
        p_name = ui.label("").classes("text-lg font-extrabold text-slate-900 mt-2")
        p_hosp = ui.label("").classes("text-xs font-semibold text-teal-800")
        p_bio = ui.label("").classes("text-xs text-slate-600 leading-relaxed mt-2")
        p_slot = ui.label("").classes("text-xs font-bold text-emerald-700 mt-3")
        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Close", on_click=profile_dialog.close).props("outline no-caps dense").classes(
                "rounded-lg text-xs"
            )

    with ui.dialog() as book_dialog, ui.card().classes("w-full max-w-md rounded-2xl p-5"):
        ui.label("Book Appointment").classes("text-lg font-extrabold text-slate-900")
        b_doc = ui.label("").classes("text-xs font-semibold text-teal-800")
        b_slot = ui.label("").classes("text-xs text-slate-500 mb-2")
        b_mode = ui.select(
            ["In-Person Clinic Visit", "Video / Telehealth"],
            value="In-Person Clinic Visit",
        ).props("outlined dense").classes("w-full text-xs")
        b_reason = ui.input(placeholder="Reason for visit (optional)").props("outlined dense").classes(
            "w-full text-xs mt-2"
        )

        def confirm_booking() -> None:
            if not booking_doc:
                return
            appointments_db.create_appointment(
                username=active_username,
                doctor_name=f"{booking_doc['name']}, {booking_doc['credentials']}",
                specialty=booking_doc["specialty"],
                hospital=booking_doc["hospital"],
                area=booking_doc["area"],
                visit_mode=b_mode.value or "In-Person Clinic Visit",
                scheduled_slot=booking_doc["next_slot"],
                reason_note=b_reason.value or f"Consultation with {booking_doc['name']}",
            )
            book_dialog.close()
            render_appt_badge.refresh()
            ui.notify(
                f"Booked with {booking_doc['name']}! Added to Appointments as Pending.",
                type="positive",
            )

        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Cancel", on_click=book_dialog.close).props("outline no-caps dense").classes(
                "rounded-lg text-xs"
            )
            ui.button("Confirm Booking", on_click=confirm_booking).props("unelevated no-caps dense").classes(
                "book-btn px-4 py-1.5 text-xs"
            )

    def open_profile(doc: dict) -> None:
        p_spec.text = doc["specialty"]
        p_name.text = f"{doc['name']}, {doc['credentials']}"
        p_hosp.text = f"{doc['hospital']} • {doc['experience']}"
        p_bio.text = doc["bio"]
        p_slot.text = f"Next available: {doc['next_slot']}"
        profile_dialog.open()

    def open_booking(doc: dict) -> None:
        booking_doc.clear()
        booking_doc.update(doc)
        b_doc.text = f"{doc['name']}, {doc['credentials']} — {doc['specialty']}"
        b_slot.text = f"{doc['hospital']} • {doc['next_slot']}"
        b_reason.value = ""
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
                    "nav-item-active w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-bold"
                ):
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
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/hospitals", token, active_username))):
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
                ui.icon("medical_services", size="22px").style("color: #0d7a83;")
                ui.label("Find Specialists").classes("font-extrabold text-base tracking-tight text-slate-900")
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
                ui.label("• Verified Clinician Directory • Lagos, Nigeria").classes("directory-pill")
            ui.label("Find a Specialist").classes(
                "text-3xl sm:text-[34px] font-extrabold tracking-tight text-slate-900 leading-tight"
            )
            ui.label(
                "Browse board-certified doctors across Lagos clinics and book in-person or telehealth consultations."
            ).classes("text-sm text-slate-600 max-w-2xl")

        @ui.refreshable
        def render_doctors_grid() -> None:
            q = search_query["value"].strip().lower()
            spec = selected_specialty["value"]

            filtered = []
            for doc in DOCTORS_DATA:
                matches_spec = spec == "All Specialties" or doc["specialty"] == spec
                matches_q = (
                    not q
                    or q in doc["name"].lower()
                    or q in doc["specialty"].lower()
                    or q in doc["hospital"].lower()
                    or q in doc["area"].lower()
                )
                if matches_spec and matches_q:
                    filtered.append(doc)

            if not filtered:
                with ui.card().classes("doctor-card w-full p-8 text-center").props("flat"):
                    ui.label("No specialists match your filter.").classes("text-sm font-bold text-slate-800")
                    ui.label("Try selecting 'All Specialties' or clearing your search.").classes(
                        "text-xs text-slate-500 mt-1"
                    )
                return

            with ui.grid().classes("w-full grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"):
                for doc in filtered:
                    with ui.card().classes("doctor-card p-5 justify-between gap-4").props("flat"):
                        with ui.column().classes("w-full gap-2.5"):
                            with ui.row().classes("w-full items-center justify-between"):
                                ui.label(doc["specialty"]).classes("spec-badge")
                                with ui.row().classes("items-center gap-1 text-xs font-bold text-slate-800"):
                                    ui.icon("star", size="14px").style("color: #0d7a83;")
                                    ui.label(doc["rating"])

                            ui.label(f"{doc['name']}, {doc['credentials']}").classes(
                                "text-base font-extrabold text-slate-900 leading-snug"
                            )
                            ui.label(f"{doc['hospital']} • {doc['experience']}").classes(
                                "text-xs text-slate-500 leading-snug"
                            )

                        with ui.column().classes("w-full gap-2.5 pt-3 border-t border-slate-100"):
                            with ui.row().classes("w-full items-center justify-between text-xs"):
                                with ui.row().classes("items-center gap-1.5 text-slate-500"):
                                    ui.icon("circle", size="8px").style("color: #0d9488;")
                                    ui.label("Next slot:")
                                ui.label(doc["next_slot"]).classes("font-bold text-slate-900")

                            with ui.row().classes("w-full items-center gap-2.5"):
                                ui.button(
                                    "Profile",
                                    on_click=lambda _, d=doc: open_profile(d),
                                ).props("unelevated no-caps").classes("profile-btn flex-1 py-2 text-xs")
                                ui.button(
                                    "Book",
                                    on_click=lambda _, d=doc: open_booking(d),
                                ).props("unelevated no-caps").classes("book-btn flex-1 py-2 text-xs")

        def on_search_change(e) -> None:
            search_query["value"] = e.value or ""
            render_doctors_grid.refresh()

        def select_specialty(spec_name: str) -> None:
            selected_specialty["value"] = spec_name
            for name, btn in pill_buttons.items():
                if name == spec_name:
                    btn.classes(replace="spec-pill-active px-4 py-1.5 text-xs font-semibold")
                else:
                    btn.classes(replace="spec-pill px-4 py-1.5 text-xs font-semibold")
            render_doctors_grid.refresh()

        with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
            with ui.row().classes("doc-search-box items-center gap-2 px-3 py-1 w-full sm:w-80"):
                ui.icon("search", size="18px").classes("text-slate-400")
                ui.input(
                    placeholder="Search doctor, specialty, or hospital...",
                    on_change=on_search_change,
                ).props("borderless dense").classes("flex-1 text-xs")

            with ui.row().classes("items-center gap-2 flex-wrap"):
                for spec_name in SPECIALTIES:
                    is_active = spec_name == selected_specialty["value"]
                    cls = (
                        "spec-pill-active px-4 py-1.5 text-xs font-semibold"
                        if is_active
                        else "spec-pill px-4 py-1.5 text-xs font-semibold"
                    )
                    btn = ui.button(
                        spec_name,
                        on_click=lambda _, s=spec_name: select_specialty(s),
                    ).props("unelevated no-caps dense").classes(cls)
                    pill_buttons[spec_name] = btn

        render_doctors_grid()

        # Footer
        with ui.row().classes(
            "w-full items-center justify-between pt-4 mt-2 border-t border-slate-200/80 text-xs text-slate-500 flex-wrap gap-2"
        ):
            ui.label("© 2026 HealthReach.AI. All rights reserved.")
            with ui.row().classes("items-center gap-5"):
                ui.link("Privacy Policy", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Terms of Service", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Clinical Support", "#").classes("no-underline text-slate-500 hover:text-slate-800")