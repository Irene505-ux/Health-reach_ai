from datetime import datetime
from urllib.parse import quote
from nicegui import ui
import appointments_db
import db

DASHBOARD_CSS = """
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

.hero-card {
    background: radial-gradient(circle at 88% 18%, rgba(16, 185, 129, 0.12), transparent 46%),
                radial-gradient(circle at 12% 90%, rgba(13, 122, 131, 0.08), transparent 48%),
                #ffffff;
    border: 1px solid #e2e8f0;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.05);
}

.stat-card {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.03);
    transition: transform 0.18s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.stat-card:hover {
    transform: translateY(-2px);
    border-color: #99d5da;
    box-shadow: 0 10px 24px rgba(13, 122, 131, 0.09);
}

.teal-cta-btn {
    background: linear-gradient(135deg, #0d7a83 0%, #095b62 100%) !important;
    box-shadow: 0 8px 18px rgba(13, 122, 131, 0.22);
    border-radius: 12px !important;
}

.teal-cta-btn:hover {
    filter: brightness(1.05);
}

.emergency-btn {
    background: #fff1f2 !important;
    color: #be123c !important;
    border: 1px solid #fecdd3 !important;
    border-radius: 8px !important;
}

.emergency-btn:hover {
    background: #ffe4e6 !important;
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


@ui.page("/dashboard")
def dashboard_page(token: str = "", username: str = "") -> None:
    ui.add_head_html(f"<style>{DASHBOARD_CSS}</style>")
    user = _lookup_user(token, username)

    first_name = user["first_name"] if user else "there"
    display_name = (
        f"{user['first_name']} {user['last_name']}".strip()
        if user
        else "Clinical Guest"
    )
    active_username = user["username"] if user else (username.strip().lower() or "guest")
    pending_count = appointments_db.get_pending_count(active_username)
    today_label = datetime.now().strftime("%A, %B %d, %Y")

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
                    "nav-item-active w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-bold"
                ):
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
                    ui.label(str(pending_count)).classes(
                        "text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-teal-700 text-white"
                    )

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
                ui.icon("health_and_safety", size="22px").style("color: #0d7a83;")
                ui.label("Clinical Overview").classes("font-extrabold text-base tracking-tight text-slate-900")
                ui.label("Lagos Network").classes(
                    "text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200"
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

    # Main Dashboard Content
    with ui.column().classes("w-full max-w-6xl mx-auto px-6 py-7 gap-6"):

        # Hero Welcome & Care Finder Card
        with ui.card().classes("hero-card w-full rounded-3xl p-7 gap-5").props("flat"):
            with ui.row().classes("w-full items-start justify-between flex-wrap gap-3"):
                with ui.column().classes("gap-1.5 max-w-2xl"):
                    with ui.row().classes("items-center gap-2 flex-wrap"):
                        ui.label("• Care Intelligence Active • Lagos, Nigeria").classes(
                            "text-[11px] font-bold px-3 py-1 rounded-full bg-teal-50 text-teal-800 border border-teal-200"
                        )
                        ui.label(today_label).classes("text-xs font-medium text-slate-500")

                    ui.label(f"Welcome back, {first_name}").classes(
                        "text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 leading-tight mt-1"
                    )
                    ui.label(
                        "Connect with verified Lagos specialists, triage symptoms with AI, or locate partner hospitals near your area."
                    ).classes("text-sm text-slate-600 leading-relaxed")

                with ui.row().classes("items-center gap-2"):
                    ui.button(
                        "Ask AI Assistant",
                        icon="smart_toy",
                        on_click=lambda: ui.navigate.to(_nav_url("/ai-assistant", token, active_username)),
                    ).props("unelevated no-caps").classes("teal-cta-btn text-white font-semibold text-xs px-4 py-2.5")

            # Care Search Bar -> routes directly to /hospitals filtered by chosen area
            with ui.row().classes(
                "w-full items-center gap-2.5 bg-slate-50 p-2 rounded-2xl border border-slate-200/90 flex-wrap"
            ):
                region_select = ui.select(
                    ["All Lagos", "Ikeja", "Victoria Island", "Lekki", "Ikoyi", "Surulere", "Yaba"],
                    value="All Lagos",
                ).props("borderless dense").classes("w-full sm:w-48 px-2 text-xs font-semibold")

                ui.separator().props("vertical").classes("hidden sm:block h-6")

                care_input = ui.input(
                    placeholder="Search symptoms, specialties, or hospitals (e.g., Cardiology, Lagoon)..."
                ).props("borderless dense").classes("flex-1 min-w-[200px] px-2 text-xs")

                def run_search() -> None:
                    reg = region_select.value or "All Lagos"
                    target = _nav_url("/hospitals", token, active_username)
                    if reg != "All Lagos":
                        sep = "&" if "?" in target else "?"
                        target = f"{target}{sep}area={quote(reg)}"
                    ui.navigate.to(target)

                care_input.on("keydown.enter", run_search)
                ui.button("Find Care →", on_click=run_search).props("unelevated no-caps").classes(
                    "teal-cta-btn text-white font-semibold text-xs px-5 py-2.5"
                )

        # Quick Action & Live Metrics Grid
        with ui.grid().classes("w-full grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4"):
            with ui.card().classes("stat-card rounded-2xl p-5 gap-2 cursor-pointer").props("flat").on(
                "click", lambda: ui.navigate.to(_nav_url("/ai-assistant", token, active_username))
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.icon("smart_toy", size="24px").style("color: #0d7a83;")
                    ui.label("24/7 Live").classes(
                        "text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700"
                    )
                ui.label("AI Symptom Triage").classes("text-sm font-extrabold text-slate-900 mt-1")
                ui.label("Instant clinical guidance and specialist matching.").classes("text-xs text-slate-500")

            with ui.card().classes("stat-card rounded-2xl p-5 gap-2 cursor-pointer").props("flat").on(
                "click", lambda: ui.navigate.to(_nav_url("/doctors", token, active_username))
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.icon("medical_services", size="24px").style("color: #0d7a83;")
                    ui.label("Verified").classes(
                        "text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800"
                    )
                ui.label("Lagos Specialists").classes("text-sm font-extrabold text-slate-900 mt-1")
                ui.label("Book in-person or telehealth visits with top doctors.").classes("text-xs text-slate-500")

            with ui.card().classes("stat-card rounded-2xl p-5 gap-2 cursor-pointer").props("flat").on(
                "click", lambda: ui.navigate.to(_nav_url("/appointments", token, active_username))
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.icon("event_available", size="24px").style("color: #0d7a83;")
                    ui.label(f"{pending_count} Pending").classes(
                        "text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-50 text-amber-800 border border-amber-200"
                    )
                ui.label("My Appointments").classes("text-sm font-extrabold text-slate-900 mt-1")
                ui.label("Review upcoming consultations and visit history.").classes("text-xs text-slate-500")

            with ui.card().classes("stat-card rounded-2xl p-5 gap-2 cursor-pointer").props("flat").on(
                "click", lambda: ui.navigate.to(_nav_url("/hospitals", token, active_username))
            ):
                with ui.row().classes("w-full items-center justify-between"):
                    ui.icon("local_hospital", size="24px").style("color: #0d7a83;")
                    ui.label("6 Centers").classes(
                        "text-[10px] font-bold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800"
                    )
                ui.label("Partner Hospitals").classes("text-sm font-extrabold text-slate-900 mt-1")
                ui.label("Browse emergency and specialty hospitals by Lagos area.").classes("text-xs text-slate-500")

        # Knowledge Hub Callout Banner
        with ui.card().classes("stat-card w-full rounded-2xl p-5").props("flat"):
            with ui.row().classes("w-full items-center justify-between flex-wrap gap-3"):
                with ui.row().classes("items-center gap-3"):
                    with ui.element("div").classes(
                        "w-10 h-10 rounded-xl flex items-center justify-center bg-teal-50 border border-teal-200 shrink-0"
                    ):
                        ui.icon("menu_book", size="20px").style("color: #0d7a83;")
                    with ui.column().classes("gap-0.5"):
                        ui.label("Clinical Knowledge Hub").classes("text-sm font-extrabold text-slate-900")
                        ui.label(
                            "Read clinician-reviewed guides on malaria vs. typhoid, blood pressure tracking, and Lagos emergency prep."
                        ).classes("text-xs text-slate-600")
                ui.button(
                    "Explore Guides →",
                    on_click=lambda: ui.navigate.to(_nav_url("/knowledge-hub", token, active_username)),
                ).props("outline no-caps dense").classes("rounded-xl text-xs font-bold text-teal-800 px-4 py-2")

        # Footer
        with ui.row().classes(
            "w-full items-center justify-between pt-3 border-t border-slate-200/80 text-xs text-slate-500 flex-wrap gap-2"
        ):
            ui.label("© 2026 HealthReach.AI. All rights reserved.")
            with ui.row().classes("items-center gap-5"):
                ui.link("Privacy Policy", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Terms of Service", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Clinical Support", "#").classes("no-underline text-slate-500 hover:text-slate-800")