from urllib.parse import quote
from nicegui import ui
import appointments_db
import db

KNOWLEDGE_HUB_CSS = """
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

.hub-pill {
    background: #d9f2f0;
    color: #0b6b68;
    font-weight: 700;
    font-size: 11px;
    padding: 4px 12px;
    border-radius: 9999px;
}

.hub-search-box {
    background: #ffffff;
    border: 1px solid #d0dce3;
    border-radius: 10px;
}

.hub-search-box:focus-within {
    border-color: #0c747a;
}

.cat-pill-active {
    background: #0c747a !important;
    color: #ffffff !important;
    border: 1px solid #0c747a !important;
    border-radius: 9999px !important;
}

.cat-pill {
    background: #ffffff !important;
    color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 9999px !important;
}

.cat-pill:hover {
    border-color: #0c747a !important;
    color: #0c747a !important;
}

.article-card {
    background: #ffffff !important;
    border: 1px solid #dce6ec !important;
    border-radius: 14px !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.article-card:hover {
    transform: translateY(-2px);
    border-color: #93cfd3 !important;
    box-shadow: 0 12px 26px rgba(12, 116, 122, 0.08) !important;
}

.cat-badge {
    background: #e1f4f4;
    color: #0d6f75;
    font-weight: 600;
    font-size: 11px;
    padding: 3px 10px;
    border-radius: 9999px;
}

.read-btn {
    background: #0c747a !important;
    color: #ffffff !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.read-btn:hover {
    background: #095d62 !important;
}

.ask-ai-btn {
    background: #ffffff !important;
    color: #0d7a83 !important;
    border: 1px solid #99d5da !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.ask-ai-btn:hover {
    background: #f0f9fa !important;
}

.emergency-btn {
    background: #fff1f2 !important;
    color: #be123c !important;
    border: 1px solid #fecdd3 !important;
    border-radius: 8px !important;
}
"""

CATEGORIES = [
    "All Topics",
    "Infectious Care",
    "Heart & BP",
    "Maternal & Child",
    "Emergency Prep",
    "Preventive Wellness",
]

ARTICLES_DATA = [
    {
        "title": "Malaria vs. Typhoid: Why Testing Before Treating Matters",
        "category": "Infectious Care",
        "read_time": "4 min read",
        "reviewed_by": "Reviewed by Dr. Folake Adeyemi, FWACP",
        "summary": "Fever, chills, and body aches overlap across malaria, typhoid, and viral illnesses—learn why rapid diagnostic testing avoids unnecessary antibiotics.",
        "key_points": [
            "Never self-medicate with antibiotics or antimalarials without confirming with a blood film, RDT, or culture test.",
            "Hydration with clean water or oral rehydration salts (ORS) is critical during any febrile illness.",
            "Seek urgent hospital care if fever is accompanied by confusion, persistent vomiting, yellowing of eyes, or difficulty breathing.",
        ],
    },
    {
        "title": "Managing High Blood Pressure in Everyday Lagos Life",
        "category": "Heart & BP",
        "read_time": "5 min read",
        "reviewed_by": "Reviewed by Dr. Ibrahim Suleiman, FWACP",
        "summary": "Practical steps for tracking blood pressure at home, reducing hidden sodium in daily meals, and knowing when readings need same-day review.",
        "key_points": [
            "Check BP after sitting quietly for 5 minutes with your arm supported at heart level—avoid caffeine 30 minutes prior.",
            "Readings consistently at or above 140/90 mmHg warrant a structured plan with a cardiologist or primary physician.",
            "A reading of 180/120 mmHg or higher—especially with chest pain, vision changes, or severe headache—is an emergency.",
        ],
    },
    {
        "title": "Childhood Fever & Hydration: A Parent's Quick Guide",
        "category": "Maternal & Child",
        "read_time": "3 min read",
        "reviewed_by": "Reviewed by Dr. Amina Bello, FMCpaed",
        "summary": "How to monitor your child's temperature safely, keep fluids up, and recognize red flags that require immediate pediatric evaluation.",
        "key_points": [
            "Dress children in light cotton clothing and offer frequent small sips of water, breastmilk, or pediatric ORS.",
            "Always dose pediatric paracetamol or ibuprofen strictly by weight, never aspirin.",
            "Go to an emergency unit immediately if a baby under 3 months has a fever ≥ 38.0°C, or if any child is unusually drowsy or stiff-necked.",
        ],
    },
    {
        "title": "Lagos Emergency Numbers & What to Do in the First 10 Minutes",
        "category": "Emergency Prep",
        "read_time": "3 min read",
        "reviewed_by": "HealthReach.AI Clinical Safety Team",
        "summary": "Keep Nigeria's toll-free 112 and Lagos 767 emergency lines handy, plus key steps while waiting for ambulance or hospital transfer.",
        "key_points": [
            "Save 112 (Nigeria National Emergency) and 767 (Lagos State Emergency) on speed dial for all household members.",
            "Share exact landmarks, street names, and nearest major junction in Lagos when requesting emergency dispatch.",
            "For suspected stroke or chest pain, note the exact time symptoms started—clinicians rely on this window for treatment.",
        ],
    },
    {
        "title": "Annual Preventive Screenings Every Adult Should Schedule",
        "category": "Preventive Wellness",
        "read_time": "6 min read",
        "reviewed_by": "Reviewed by Dr. Chinedu Nwosu, FWACP",
        "summary": "A concise checklist covering blood pressure, fasting blood sugar, lipid profile, kidney/liver markers, and vision checks.",
        "key_points": [
            "Baseline fasting glucose and HbA1c help catch prediabetes years before complications appear.",
            "Routine lipid panels and blood pressure checks protect against silent cardiovascular risk.",
            "Keep digital copies of past lab results so your specialist can compare trends year over year.",
        ],
    },
    {
        "title": "Telehealth vs. In-Person Clinic: Choosing the Right Visit",
        "category": "Preventive Wellness",
        "read_time": "4 min read",
        "reviewed_by": "Reviewed by Dr. Tunde Bakare, MWACS",
        "summary": "When a video consultation saves hours in Lagos traffic—and when an in-person physical exam or lab test is essential.",
        "key_points": [
            "Telehealth works great for medication reviews, lab result walkthroughs, skin rashes, and follow-up check-ins.",
            "Choose an in-person hospital visit for chest pain, acute abdominal pain, injuries, or when blood tests and scans are needed.",
            "Write down your top 3 questions and current medications before joining your consultation.",
        ],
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


@ui.page("/knowledge-hub")
def knowledge_hub_page(token: str = "", username: str = "") -> None:
    ui.add_head_html(f"<style>{KNOWLEDGE_HUB_CSS}</style>")
    user = _lookup_user(token, username)

    display_name = (
        f"{user['first_name']} {user['last_name']}".strip()
        if user
        else "Clinical Guest"
    )
    active_username = user["username"] if user else (username.strip().lower() or "guest")

    selected_category = {"value": "All Topics"}
    search_query = {"value": ""}
    pill_buttons: dict[str, ui.button] = {}

    @ui.refreshable
    def render_appt_badge() -> None:
        pending_cnt = appointments_db.get_pending_count(active_username)
        ui.label(str(pending_cnt)).classes(
            "text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-teal-700 text-white"
        )

    # Article Reader Dialog
    with ui.dialog() as reader_dialog, ui.card().classes("w-full max-w-lg rounded-2xl p-6 gap-2"):
        r_cat = ui.label("").classes("cat-badge w-fit")
        r_title = ui.label("").classes("text-lg font-extrabold text-slate-900 mt-1")
        r_meta = ui.label("").classes("text-xs font-semibold text-teal-800")
        r_summary = ui.label("").classes("text-xs text-slate-600 leading-relaxed mt-1")
        ui.separator().classes("my-2")
        ui.label("KEY CLINICAL TAKEAWAYS").classes("text-[10px] font-bold tracking-wider text-slate-400")
        r_points = ui.column().classes("w-full gap-2 mt-1")
        with ui.row().classes("w-full justify-end gap-2 mt-4"):
            ui.button("Close", on_click=reader_dialog.close).props("outline no-caps dense").classes(
                "rounded-lg text-xs px-3"
            )
            ui.button(
                "Ask AI Assistant",
                icon="smart_toy",
                on_click=lambda: ui.navigate.to(_nav_url("/ai-assistant", token, active_username)),
            ).props("unelevated no-caps dense").classes("read-btn px-4 py-1.5 text-xs")

    def open_article(article: dict) -> None:
        r_cat.text = article["category"]
        r_title.text = article["title"]
        r_meta.text = f"{article['reviewed_by']} • {article['read_time']}"
        r_summary.text = article["summary"]
        r_points.clear()
        with r_points:
            for pt in article["key_points"]:
                with ui.row().classes("items-start gap-2"):
                    ui.icon("check_circle", size="16px").style("color: #0d7a83; margin-top: 2px;")
                    ui.label(pt).classes("text-xs text-slate-700 leading-relaxed flex-1")
        reader_dialog.open()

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
                    "nav-item w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-semibold"
                ).on("click", lambda: ui.navigate.to(_nav_url("/hospitals", token, active_username))):
                    with ui.row().classes("items-center gap-2.5"):
                        ui.icon("local_hospital", size="18px")
                        ui.label("Hospitals")

                with ui.row().classes(
                    "nav-item-active w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-bold"
                ):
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
                ui.icon("menu_book", size="22px").style("color: #0d7a83;")
                ui.label("Clinical Knowledge Hub").classes("font-extrabold text-base tracking-tight text-slate-900")
                ui.label("Verified Guides").classes(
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
                ui.label("• Evidence-Based Patient Guides • Lagos Clinical Team").classes("hub-pill")
            ui.label("Health Knowledge Hub").classes(
                "text-3xl sm:text-[34px] font-extrabold tracking-tight text-slate-900 leading-tight"
            )
            ui.label(
                "Clear, clinician-reviewed guides on common conditions, preventive screenings, and emergency preparedness."
            ).classes("text-sm text-slate-600 max-w-2xl")

        @ui.refreshable
        def render_articles() -> None:
            q = search_query["value"].strip().lower()
            cat = selected_category["value"]

            filtered = []
            for art in ARTICLES_DATA:
                matches_cat = cat == "All Topics" or art["category"] == cat
                matches_q = (
                    not q
                    or q in art["title"].lower()
                    or q in art["category"].lower()
                    or q in art["summary"].lower()
                )
                if matches_cat and matches_q:
                    filtered.append(art)

            if not filtered:
                with ui.card().classes("article-card w-full p-8 text-center").props("flat"):
                    ui.label("No articles match your search.").classes("text-sm font-bold text-slate-800")
                    ui.label("Try clearing your search or selecting 'All Topics'.").classes(
                        "text-xs text-slate-500 mt-1"
                    )
                return

            with ui.grid().classes("w-full grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"):
                for art in filtered:
                    with ui.card().classes("article-card p-5 justify-between gap-4").props("flat"):
                        with ui.column().classes("w-full gap-2.5"):
                            with ui.row().classes("w-full items-center justify-between gap-2"):
                                ui.label(art["category"]).classes("cat-badge")
                                ui.label(art["read_time"]).classes("text-[11px] font-semibold text-slate-400")

                            ui.label(art["title"]).classes(
                                "text-base font-extrabold text-slate-900 leading-snug"
                            )
                            ui.label(art["summary"]).classes("text-xs text-slate-600 leading-relaxed")

                        with ui.column().classes("w-full gap-2.5 pt-3 border-t border-slate-100"):
                            ui.label(art["reviewed_by"]).classes("text-[11px] font-semibold text-teal-800")
                            with ui.row().classes("w-full items-center gap-2"):
                                ui.button(
                                    "Read Guide",
                                    on_click=lambda _, a=art: open_article(a),
                                ).props("unelevated no-caps").classes("read-btn flex-1 py-2 text-xs")
                                ui.button(
                                    "Ask AI",
                                    icon="smart_toy",
                                    on_click=lambda: ui.navigate.to(_nav_url("/ai-assistant", token, active_username)),
                                ).props("unelevated no-caps").classes("ask-ai-btn px-3 py-2 text-xs")

        def on_search_change(e) -> None:
            search_query["value"] = e.value or ""
            render_articles.refresh()

        def select_category(cat_name: str) -> None:
            selected_category["value"] = cat_name
            for name, btn in pill_buttons.items():
                if name == cat_name:
                    btn.classes(replace="cat-pill-active px-4 py-1.5 text-xs font-semibold")
                else:
                    btn.classes(replace="cat-pill px-4 py-1.5 text-xs font-semibold")
            render_articles.refresh()

        with ui.row().classes("w-full items-center justify-between gap-3 flex-wrap"):
            with ui.row().classes("hub-search-box items-center gap-2 px-3 py-1 w-full sm:w-80"):
                ui.icon("search", size="18px").classes("text-slate-400")
                ui.input(
                    placeholder="Search health topics, symptoms, guides...",
                    on_change=on_search_change,
                ).props("borderless dense").classes("flex-1 text-xs")

            with ui.row().classes("items-center gap-2 flex-wrap"):
                for cat_name in CATEGORIES:
                    is_active = cat_name == selected_category["value"]
                    cls = (
                        "cat-pill-active px-4 py-1.5 text-xs font-semibold"
                        if is_active
                        else "cat-pill px-4 py-1.5 text-xs font-semibold"
                    )
                    btn = ui.button(
                        cat_name,
                        on_click=lambda _, c=cat_name: select_category(c),
                    ).props("unelevated no-caps dense").classes(cls)
                    pill_buttons[cat_name] = btn

        render_articles()

        # Footer
        with ui.row().classes(
            "w-full items-center justify-between pt-4 mt-2 border-t border-slate-200/80 text-xs text-slate-500 flex-wrap gap-2"
        ):
            ui.label("© 2026 HealthReach.AI. All rights reserved.")
            with ui.row().classes("items-center gap-5"):
                ui.link("Privacy Policy", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Terms of Service", "#").classes("no-underline text-slate-500 hover:text-slate-800")
                ui.link("Clinical Support", "#").classes("no-underline text-slate-500 hover:text-slate-800")