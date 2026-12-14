from urllib.parse import quote
from nicegui import ui
import appointments_db
import db

APPOINTMENTS_CSS = """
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

.appt-pill {
    background: #d9f2f0;
    color: #0b6b68;
    font-weight: 700;
    font-size: 11px;
    padding: 4px 12px;
    border-radius: 9999px;
}

.appt-card {
    background: #ffffff !important;
    border: 1px solid #dce6ec !important;
    border-radius: 14px !important;
}

.status-pending {
    background: #fef3c7;
    color: #92400e;
    border: 1px solid #fde68a;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 10px;
    border-radius: 9999px;
}

.status-completed {
    background: #ecfdf5;
    color: #047857;
    border: 1px solid #a7f3d0;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 10px;
    border-radius: 9999px;
}

.status-cancelled {
    background: #e2e8f0;
    color: #475569;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 10px;
    border-radius: 9999px;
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


@ui.page("/appointments")
def appointments_page(token: str = "", username: str = "") -> None:
    ui.add_head_html(f"<style>{APPOINTMENTS_CSS}</style>")
    user = _lookup_user(token, username)

    display_name = (
        f"{user['first_name']} {user['last_name']}".strip()
        if user
        else "Clinical Guest"
    )
    active_username = user["username"] if user else (username.strip().lower() or "guest")

    @ui.refreshable
    def render_badge() -> None:
        pending_cnt = appointments_db.get_pending_count(active_username)
        ui.label(str(pending_cnt)).classes(
            "text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-teal-700 text-white"
        )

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
                    "nav-item-active w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-bold"
                ):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("event_available", size="18px")
                        ui.label("Appointments")
                    render_badge()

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
                ui.icon("event_available", size="22px").style("color: #0d7a83;")
                ui.label("My Appointments").classes("font-extrabold text-base tracking-tight text-slate-900")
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

    # Main Content
    with ui.column().classes("w-full max-w-5xl mx-auto px-6 py-7 gap-5"):
        with ui.row().classes("w-full items-end justify-between flex-wrap gap-3"):
            with ui.column().classes("gap-1.5"):
                ui.label("• Care Schedule & Bookings • Lagos, Nigeria").classes("appt-pill w-fit")
                ui.label("My Appointments").classes(
                    "text-3xl font-extrabold tracking-tight text-slate-900 leading-tight"
                )
                ui.label("Manage your upcoming consultations, view visit notes, or cancel pending visits.").classes(
                    "text-sm text-slate-600"
                )

            with ui.row().classes("items-center gap-2"):
                ui.button(
                    "Find a Hospital",
                    icon="local_hospital",
                    on_click=lambda: ui.navigate.to(_nav_url("/hospitals", token, active_username)),
                ).props("outline no-caps").classes("rounded-lg text-xs font-semibold text-teal-800 px-4 py-2")
                ui.button(
                    "Book New Visit",
                    icon="add",
                    on_click=lambda: ui.navigate.to(_nav_url("/doctors", token, active_username)),
                ).props("unelevated no-caps").classes("book-btn px-4 py-2 text-xs")

        @ui.refreshable
        def render_list() -> None:
            items = appointments_db.get_appointments(active_username)
            if not items:
                with ui.card().classes("appt-card w-full p-8 text-center").props("flat"):
                    ui.label("No appointments booked yet.").classes("text-sm font-bold text-slate-800")
                    ui.label("Book a specialist in Doctors or pick a care center in Hospitals to get started.").classes(
                        "text-xs text-slate-500 mt-1"
                    )
                    with ui.row().classes("justify-center gap-2 mt-4"):
                        ui.button(
                            "Browse Doctors",
                            on_click=lambda: ui.navigate.to(_nav_url("/doctors", token, active_username)),
                        ).props("unelevated no-caps").classes("book-btn px-4 py-2 text-xs")
                        ui.button(
                            "Browse Hospitals",
                            on_click=lambda: ui.navigate.to(_nav_url("/hospitals", token, active_username)),
                        ).props("outline no-caps").classes("rounded-lg text-xs font-semibold text-teal-800 px-4 py-2")
                return

            with ui.column().classes("w-full gap-3"):
                for appt in items:
                    status_val = appt["status"]
                    if status_val == "Pending":
                        badge_cls = "status-pending"
                    elif status_val == "Completed":
                        badge_cls = "status-completed"
                    else:
                        badge_cls = "status-cancelled"

                    def cancel_one(appt_id: int = appt["id"]) -> None:
                        appointments_db.cancel_appointment(appt_id, active_username)
                        render_list.refresh()
                        render_badge.refresh()
                        ui.notify("Appointment cancelled.", type="info")

                    def complete_one(appt_id: int = appt["id"]) -> None:
                        appointments_db.complete_appointment(appt_id, active_username)
                        render_list.refresh()
                        render_badge.refresh()
                        ui.notify("Appointment marked as completed.", type="positive")

                    with ui.card().classes("appt-card w-full p-5").props("flat"):
                        with ui.row().classes("w-full items-start justify-between gap-3 flex-wrap"):
                            with ui.column().classes("gap-1 flex-1"):
                                with ui.row().classes("items-center gap-2 flex-wrap"):
                                    ui.label(appt["doctor_name"]).classes("text-base font-extrabold text-slate-900")
                                    ui.label(appt["specialty"]).classes("appt-pill")
                                    ui.label(status_val).classes(badge_cls)
                                ui.label(
                                    f"{appt['hospital']} ({appt['area']}) • {appt['visit_mode']} • {appt['scheduled_slot']}"
                                ).classes("text-xs font-semibold text-slate-600")
                                if appt.get("reason_note"):
                                    ui.label(f"Reason: {appt['reason_note']}").classes("text-xs text-slate-500")
                                if appt.get("clinical_summary"):
                                    ui.label(f"Summary: {appt['clinical_summary']}").classes(
                                        "text-xs text-teal-900 bg-teal-50/70 border border-teal-100 rounded-lg px-3 py-1.5 mt-1"
                                    )

                            if status_val == "Pending":
                                with ui.row().classes("items-center gap-2"):
                                    ui.button(
                                        "Complete",
                                        on_click=complete_one,
                                    ).props("unelevated no-caps dense").classes("book-btn text-xs px-3 py-1.5")
                                    ui.button(
                                        "Cancel",
                                        on_click=cancel_one,
                                    ).props("outline no-caps dense color=negative").classes("rounded-lg text-xs px-3 py-1.5")

        render_list()

        # Footer
        with ui.row().classes(
            "w-full items-center justify-between pt-4 mt-2 border-t border-slate-200/80 text-xs text-slate-500 flex-wrap gap-2"
        ):
            ui.label("© 2026 HealthReach.AI. All rights reserved.")
            with ui.row().classes("items-center gap-5"):
                ui.link("Privacy Policy", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Terms of Service", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Clinical Support", "#").classes("no-underline text-slate-500 hover:text-slate-800")