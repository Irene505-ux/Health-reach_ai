import asyncio
from datetime import datetime
import os
from urllib.parse import quote
from google import genai
from google.genai import types
from nicegui import ui
import appointments_db
import db

GEMINI_MODEL = "gemini-3.5-flash-lite"

AI_ASSISTANT_CSS = """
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

.chat-shell {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.05);
}

.assistant-bubble {
    background: #f1f7f8;
    border: 1px solid #d7eaed;
    color: #0f172a;
    border-radius: 18px 18px 18px 4px;
}

.assistant-bubble p {
    margin: 0 0 0.5rem 0;
}

.assistant-bubble p:last-child,
.assistant-bubble ul:last-child,
.assistant-bubble ol:last-child {
    margin-bottom: 0;
}

.assistant-bubble ul,
.assistant-bubble ol {
    margin: 0.25rem 0 0.5rem 1.25rem;
    padding: 0;
}

.assistant-bubble li {
    margin-bottom: 0.25rem;
}

.user-bubble {
    background: linear-gradient(135deg, #0d7a83 0%, #095b62 100%);
    color: #ffffff;
    border-radius: 18px 18px 4px 18px;
    box-shadow: 0 6px 16px rgba(13, 122, 131, 0.20);
}

.prompt-chip {
    background: #ffffff !important;
    color: #0f172a !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 9999px !important;
    transition: all 0.15s ease;
}

.prompt-chip:hover {
    border-color: #0d7a83 !important;
    background: #f0f9fa !important;
}

.teal-cta-btn {
    background: linear-gradient(135deg, #0d7a83 0%, #095b62 100%) !important;
    border-radius: 12px !important;
}

.emergency-btn {
    background: #fff1f2 !important;
    color: #be123c !important;
    border: 1px solid #fecdd3 !important;
    border-radius: 8px !important;
}
"""

QUICK_PROMPTS = [
    "Check mild fever & headache symptoms",
    "Which specialist in Lagos treats chest tightness?",
    "Prepare questions for my cardiology visit",
    "Explain common malaria vs. typhoid symptoms",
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


def _call_gemini_sync(history: list[dict[str, str]], first_name: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in this terminal session.")

    system_prompt = (
        f"You are HealthReach.AI, a helpful, clear clinical assistant supporting user '{first_name}' in Lagos, Nigeria. "
        "Answer questions directly and thoughtfully. Ask brief clarifying questions when helpful, suggest relevant medical specialties "
        "or Lagos care options when appropriate, advise urgent emergency care (112 or 767 in Lagos) for red-flag symptoms, "
        "and keep responses concise and easy to read. Format responses cleanly using short paragraphs and simple bullet points "
        "(avoid excessive '###' headings or symbol clutter)."
    )

    recent = history[-10:]
    while recent and recent[-1]["role"] != "user":
        recent.pop()

    contents: list[types.Content] = []
    for item in recent:
        role = "model" if item["role"] == "assistant" else "user"
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=item["text"])],
            )
        )

    with genai.Client(api_key=api_key) as client:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                max_output_tokens=600,
            ),
        )
        text = (response.text or "").strip()
        if not text:
            raise RuntimeError("Gemini returned an empty response.")
        return text


async def _generate_ai_reply(history: list[dict[str, str]], first_name: str) -> str:
    for attempt in range(2):
        try:
            return await asyncio.to_thread(_call_gemini_sync, history, first_name)
        except Exception as exc:
            print(f"[AI Assistant] Gemini attempt {attempt + 1} failed: {exc}")
            err_text = str(exc).lower()
            is_temporary = attempt == 0 and (
                "503" in err_text or "unavailable" in err_text or "high demand" in err_text
            )
            if is_temporary:
                await asyncio.sleep(1.2)
                continue
            return f"⚠️ Gemini error: {exc}"

    return "⚠️ Gemini did not return a response."


@ui.page("/ai-assistant")
def ai_assistant_page(token: str = "", username: str = "") -> None:
    ui.add_head_html(f"<style>{AI_ASSISTANT_CSS}</style>")
    user = _lookup_user(token, username)

    first_name = user["first_name"] if user else "there"
    display_name = (
        f"{user['first_name']} {user['last_name']}".strip()
        if user
        else "Clinical Guest"
    )
    active_username = user["username"] if user else (username.strip().lower() or "guest")

    messages: list[dict[str, str]] = [
        {
            "role": "assistant",
            "text": (
                f"Hello {first_name}! I'm your HealthReach.AI Clinical Assistant. "
                "Ask me any health question, describe symptoms, or ask about specialists in Lagos."
            ),
            "time": datetime.now().strftime("%I:%M %p"),
        }
    ]
    is_thinking = {"value": False}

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
                    "nav-item-active w-full items-center justify-between px-3 py-2.5 rounded-xl cursor-pointer text-xs font-bold"
                ):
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
                    ui.label(str(appointments_db.get_pending_count(active_username))).classes(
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
                ui.icon("smart_toy", size="22px").style("color: #0d7a83;")
                ui.label("AI Clinical Assistant").classes("font-extrabold text-base tracking-tight text-slate-900")
                ui.label("HIPAA Encrypted").classes(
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

    # Main Chat Workspace
    with ui.column().classes("w-full max-w-4xl mx-auto px-5 py-6 gap-4"):
        with ui.row().classes("w-full items-center justify-between flex-wrap gap-2"):
            with ui.column().classes("gap-0.5"):
                ui.label("Symptom Triage & Care Guidance").classes(
                    "text-xl sm:text-2xl font-extrabold tracking-tight text-slate-900"
                )
                ui.label("Ask clinical questions or get matched with a Lagos specialist in seconds.").classes(
                    "text-xs text-slate-600"
                )

            def clear_chat() -> None:
                messages.clear()
                messages.append(
                    {
                        "role": "assistant",
                        "text": f"Session cleared, {first_name}. How can I support your health today?",
                        "time": datetime.now().strftime("%I:%M %p"),
                    }
                )
                render_messages.refresh()

            ui.button("New Session", icon="refresh", on_click=clear_chat).props("outline no-caps dense").classes(
                "rounded-xl text-xs font-semibold text-slate-700 px-3 py-1.5"
            )

        with ui.card().classes("chat-shell w-full rounded-3xl p-5 gap-4").props("flat"):
            @ui.refreshable
            def render_messages() -> None:
                with ui.scroll_area().classes("w-full h-96 pr-2") as scroll:
                    with ui.column().classes("w-full gap-3"):
                        for msg in messages:
                            if msg["role"] == "assistant":
                                with ui.row().classes("w-full items-start gap-2.5"):
                                    with ui.element("div").classes(
                                        "w-8 h-8 rounded-xl flex items-center justify-center text-white shrink-0 mt-0.5"
                                    ).style("background: linear-gradient(135deg, #0d7a83 0%, #095b62 100%);"):
                                        ui.icon("smart_toy", size="16px")
                                    with ui.column().classes("gap-1 max-w-[80%]"):
                                        with ui.element("div").classes(
                                            "assistant-bubble px-4 py-3 text-xs sm:text-sm leading-relaxed"
                                        ):
                                            ui.markdown(msg["text"]).classes("m-0")
                                        ui.label(f"HealthReach AI • {msg['time']}").classes("text-[10px] text-slate-400 px-1")
                            else:
                                with ui.row().classes("w-full justify-end"):
                                    with ui.column().classes("items-end gap-1 max-w-[80%]"):
                                        with ui.element("div").classes(
                                            "user-bubble px-4 py-3 text-xs sm:text-sm leading-relaxed"
                                        ):
                                            ui.label(msg["text"])
                                        ui.label(f"You • {msg['time']}").classes("text-[10px] text-slate-400 px-1")

                        if is_thinking["value"]:
                            with ui.row().classes("w-full items-center gap-2 px-1"):
                                ui.spinner(size="16px").style("color: #0d7a83;")
                                ui.label("HealthReach AI is thinking...").classes("text-xs text-slate-500")

                    scroll.scroll_to(percent=1.0)

            render_messages()

            with ui.row().classes("w-full items-center gap-2 flex-wrap pt-1"):
                ui.label("SUGGESTED:").classes("text-[10px] font-bold tracking-wider text-slate-400")
                for prompt_text in QUICK_PROMPTS:
                    ui.button(
                        prompt_text,
                        on_click=lambda _, p=prompt_text: send_message(p),
                    ).props("unelevated no-caps dense").classes("prompt-chip text-xs px-3 py-1")

            with ui.row().classes("w-full items-center gap-2 pt-2 border-t border-slate-100"):
                prompt_input = (
                    ui.input(placeholder="Describe your symptoms or ask a medical question...")
                    .props("outlined dense rounded")
                    .classes("flex-1 text-sm bg-slate-50")
                )

                async def send_message(override_text: str | None = None) -> None:
                    if is_thinking["value"]:
                        return
                    text = (override_text if override_text is not None else (prompt_input.value or "")).strip()
                    if not text:
                        return

                    now_str = datetime.now().strftime("%I:%M %p")
                    messages.append({"role": "user", "text": text, "time": now_str})
                    if override_text is None:
                        prompt_input.value = ""
                    is_thinking["value"] = True
                    render_messages.refresh()

                    reply = await _generate_ai_reply(messages, first_name)
                    is_thinking["value"] = False
                    messages.append(
                        {
                            "role": "assistant",
                            "text": reply,
                            "time": datetime.now().strftime("%I:%M %p"),
                        }
                    )
                    render_messages.refresh()

                prompt_input.on("keydown.enter", lambda: send_message())
                ui.button("Send", icon="send", on_click=lambda: send_message()).props("unelevated no-caps").classes(
                    "teal-cta-btn text-white font-semibold text-xs sm:text-sm px-5 py-2.5"
                )

        ui.label(
            "Note: HealthReach.AI provides informational triage guidance and does not replace a licensed clinician's diagnosis. For emergencies in Nigeria, call 112 or 767."
        ).classes("text-[11px] text-slate-500 text-center px-2")