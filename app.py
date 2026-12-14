import hashlib
import os
import secrets
from nicegui import app as nicegui_app, ui
import ai_assistant  # Registers /ai-assistant route
import appointments  # Registers /appointments route
import appointments_db
import dashboard  # Registers /dashboard route
import db
import doctors  # Registers /doctors route
import hospitals  # Registers /hospitals route
import knowledge_hub  # Registers /knowledge-hub route

CUSTOM_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body {
    max-width: 100%;
    overflow-x: hidden;
    -webkit-text-size-adjust: 100%;
}

body {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    background: linear-gradient(135deg, #e8f6fa 0%, #f4fbfd 48%, #e2f3f6 100%);
    min-height: 100vh;
}

.ambient-orb-1 {
    position: fixed;
    top: 12%;
    left: 24%;
    width: 340px;
    height: 340px;
    border-radius: 9999px;
    background: radial-gradient(circle, rgba(56, 189, 248, 0.36) 0%, rgba(56, 189, 248, 0) 70%);
    filter: blur(45px);
    pointer-events: none;
    z-index: 0;
}

.ambient-orb-2 {
    position: fixed;
    bottom: 10%;
    right: 22%;
    width: 380px;
    height: 380px;
    border-radius: 9999px;
    background: radial-gradient(circle, rgba(20, 184, 166, 0.30) 0%, rgba(20, 184, 166, 0) 70%);
    filter: blur(50px);
    pointer-events: none;
    z-index: 0;
}

.glass-card {
    position: relative;
    z-index: 1;
    background: rgba(255, 255, 255, 0.58) !important;
    backdrop-filter: blur(22px) saturate(160%);
    -webkit-backdrop-filter: blur(22px) saturate(160%);
    border: 1px solid rgba(255, 255, 255, 0.88) !important;
    box-shadow:
        0 24px 60px rgba(11, 107, 115, 0.12),
        0 4px 16px rgba(15, 23, 42, 0.04),
        inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
}

.glass-tabs {
    background: rgba(226, 241, 245, 0.65);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.75);
}

.glass-tab-active {
    background: rgba(255, 255, 255, 0.95) !important;
    color: #0f172a !important;
    box-shadow: 0 2px 10px rgba(11, 107, 115, 0.10);
}

.glass-input .q-field__control {
    background: rgba(255, 255, 255, 0.68) !important;
    backdrop-filter: blur(12px);
    border-radius: 11px !important;
    transition: all 0.2s ease;
}

.glass-input .q-field__control:before {
    border-color: rgba(148, 163, 184, 0.32) !important;
}

.glass-input.q-field--focused .q-field__control {
    background: rgba(255, 255, 255, 0.92) !important;
    box-shadow: 0 0 0 3px rgba(11, 107, 115, 0.14);
}

.otp-input input {
    text-align: center !important;
    letter-spacing: 0.45em !important;
    font-size: 1.15rem !important;
    font-weight: 700 !important;
}

.primary-teal-btn {
    background: linear-gradient(135deg, #0d7a83 0%, #095b62 100%) !important;
    box-shadow: 0 10px 24px rgba(11, 107, 115, 0.26);
    border-radius: 11px !important;
    transition: transform 0.15s ease, box-shadow 0.2s ease;
}

.primary-teal-btn:hover {
    transform: translateY(-1px);
    box-shadow: 0 14px 28px rgba(11, 107, 115, 0.34);
}

.hipaa-pill {
    background: rgba(236, 253, 245, 0.72);
    border: 1px solid rgba(167, 243, 208, 0.8);
    border-radius: 9999px;
    padding: 5px 12px;
}

/* Mobile-only adjustments (desktop layout above 768px stays unchanged) */
@media (max-width: 768px) {
    .ambient-orb-1,
    .ambient-orb-2 {
        width: 220px;
        height: 220px;
    }

    .q-page,
    .nicegui-content {
        padding-left: 10px !important;
        padding-right: 10px !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    .glass-card {
        padding: 18px !important;
        border-radius: 20px !important;
        backdrop-filter: blur(12px) saturate(140%);
        -webkit-backdrop-filter: blur(12px) saturate(140%);
    }

    input, textarea, select, .q-field__native {
        font-size: 16px !important;
    }

    .otp-input input {
        letter-spacing: 0.25em !important;
        font-size: 1.05rem !important;
    }

    .ai-message,
    .chat-bubble,
    .q-markdown {
        overflow-wrap: anywhere;
        word-break: break-word;
        max-width: 100% !important;
    }

    .mobile-stack {
        flex-direction: column !important;
        align-items: stretch !important;
        gap: 12px !important;
    }

    .mobile-stack > * {
        width: 100% !important;
        max-width: 100% !important;
    }
}
"""


def is_valid_email(email: str) -> bool:
    parts = email.split("@")
    return len(parts) == 2 and bool(parts[0]) and "." in parts[1]


def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    )
    return salt, digest.hex()


def setup_page_shell() -> None:
    ui.add_head_html(f"<style>{CUSTOM_CSS}</style>")
    ui.element("div").classes("ambient-orb-1")
    ui.element("div").classes("ambient-orb-2")

    with ui.row().classes("relative z-10 items-center justify-between w-full px-4 sm:px-6 py-3 sm:py-4"):
        with ui.row().classes("items-center gap-2"):
            with ui.element("div").classes(
                "w-8 h-8 rounded-lg flex items-center justify-center text-white"
            ).style("background: linear-gradient(135deg, #0d7a83, #095b62); box-shadow: 0 4px 12px rgba(11, 107, 115, 0.28);"):
                ui.icon("shield", size="17px")
            ui.label("HealthReach.AI").classes("font-bold text-sm sm:text-base tracking-tight text-slate-900")

        with ui.row().classes("items-center gap-1.5 px-2.5 sm:px-3 py-1 rounded-full").style(
            "background: rgba(255,255,255,0.6); border: 1px solid rgba(255,255,255,0.85);"
        ):
            ui.element("div").classes("w-2 h-2 rounded-full bg-emerald-500")
            ui.label("Clinical Portal v1.0").classes("text-[11px] sm:text-xs font-medium text-slate-600")


def render_card_top(title: str, subtitle: str) -> None:
    with ui.column().classes("items-center text-center w-full gap-1 mb-5"):
        with ui.element("div").classes(
            "w-11 h-11 rounded-xl flex items-center justify-center text-white mb-1.5"
        ).style("background: linear-gradient(135deg, #0d7a83, #095b62); box-shadow: 0 8px 20px rgba(11, 107, 115, 0.28);"):
            ui.icon("shield", size="22px")
        ui.label(title).classes("text-xl font-bold tracking-tight text-slate-900")
        ui.label(subtitle).classes("text-xs text-slate-500")


def render_hipaa_footer() -> None:
    with ui.row().classes("w-full justify-center mt-5"):
        with ui.row().classes("hipaa-pill items-center gap-1.5"):
            ui.icon("verified_user", size="14px").classes("text-emerald-700")
            ui.label("HIPAA-Compliant & 256-Bit Encrypted").classes(
                "text-[11px] font-semibold text-emerald-800"
            )


def make_password_field(placeholder: str, extra_classes: str = "w-full mb-4") -> ui.input:
    state = {"visible": False}

    field = (
        ui.input(placeholder=placeholder)
        .props("outlined dense type=password")
        .classes(f"glass-input {extra_classes}")
    )
    with field.add_slot("prepend"):
        ui.icon("lock_outline", size="18px").classes("text-slate-400")
    with field.add_slot("append"):
        eye_btn = ui.button(icon="visibility_off").props("flat round dense size=sm color=grey-7")

    def toggle() -> None:
        state["visible"] = not state["visible"]
        if state["visible"]:
            field.props("type=text")
            eye_btn.props("icon=visibility")
        else:
            field.props("type=password")
            eye_btn.props("icon=visibility_off")

    eye_btn.on("click", toggle)
    return field


@ui.page("/")
def login_page() -> None:
    setup_page_shell()

    with ui.column().classes("relative z-10 w-full items-center justify-center flex-grow px-3 sm:px-4 py-4 sm:py-6"):
        with ui.card().classes("glass-card w-full max-w-sm p-6 sm:p-7 rounded-3xl"):
            render_card_top("Welcome back", "Sign in to access your clinical workspace")

            with ui.row().classes("glass-tabs w-full p-1 rounded-xl gap-1 mb-5"):
                ui.button("Sign In").props("flat no-caps unelevated").classes(
                    "glass-tab-active flex-1 rounded-lg text-xs font-semibold py-1.5"
                )
                ui.button(
                    "Create Account",
                    on_click=lambda: ui.navigate.to("/signup"),
                ).props("flat no-caps unelevated").classes(
                    "flex-1 rounded-lg text-xs font-semibold text-slate-600 py-1.5"
                )

            ui.label("Email address").classes("text-xs font-semibold text-slate-700 mb-1")
            email_input = (
                ui.input(placeholder="name@clinic.org")
                .props("outlined dense type=email")
                .classes("glass-input w-full mb-3.5")
            )
            with email_input.add_slot("prepend"):
                ui.icon("mail_outline", size="18px").classes("text-slate-400")

            with ui.row().classes("w-full items-center justify-between mb-1"):
                ui.label("Password").classes("text-xs font-semibold text-slate-700")
                ui.link("Forgot password?", "/forgot-password").classes(
                    "text-xs no-underline font-semibold"
                ).style("color: #0b6b73;")

            password_input = make_password_field("••••••••", "w-full mb-4")

            status_label = ui.label("").classes("text-xs text-center w-full min-h-4 mb-2")

            submit_btn = (
                ui.button("Sign In  →")
                .props("no-caps unelevated")
                .classes("primary-teal-btn w-full py-2.5 text-white font-semibold text-sm")
            )

            render_hipaa_footer()

    def handle_login() -> None:
        email = (email_input.value or "").strip().lower()
        password = password_input.value or ""

        if not is_valid_email(email):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Please enter a valid email address."
            return

        user = db.get_user_by_email(email)
        if not user:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Account not found. Check your email or create an account."
            return

        _, candidate_hash = hash_password(password, user["salt"])
        if not secrets.compare_digest(candidate_hash, user["password_hash"]):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Invalid password."
            return

        token = secrets.token_urlsafe(24)
        db.create_session(token, user["username"])
        status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 font-semibold")
        status_label.style("color: #0b6b73;")
        status_label.text = f"Signed in as {user['first_name']} {user['last_name']}! Opening dashboard..."
        ui.timer(
            0.7,
            lambda: ui.navigate.to(f"/dashboard?token={token}&username={user['username']}"),
            once=True,
        )

    submit_btn.on("click", handle_login)


@ui.page("/signup")
def signup_page() -> None:
    setup_page_shell()

    with ui.column().classes("relative z-10 w-full items-center justify-center flex-grow px-3 sm:px-4 py-4 sm:py-6"):
        with ui.card().classes("glass-card w-full max-w-sm p-6 sm:p-7 rounded-3xl"):
            render_card_top("Create your account", "Set up your HealthReach.AI clinical profile")

            with ui.row().classes("glass-tabs w-full p-1 rounded-xl gap-1 mb-5"):
                ui.button(
                    "Sign In",
                    on_click=lambda: ui.navigate.to("/"),
                ).props("flat no-caps unelevated").classes(
                    "flex-1 rounded-lg text-xs font-semibold text-slate-600 py-1.5"
                )
                ui.button("Create Account").props("flat no-caps unelevated").classes(
                    "glass-tab-active flex-1 rounded-lg text-xs font-semibold py-1.5"
                )

            with ui.row().classes("w-full gap-2.5 mb-3 mobile-stack"):
                with ui.column().classes("flex-1 gap-1"):
                    ui.label("First name").classes("text-xs font-semibold text-slate-700")
                    first_name_input = (
                        ui.input(placeholder="Jane")
                        .props("outlined dense")
                        .classes("glass-input w-full")
                    )

                with ui.column().classes("flex-1 gap-1"):
                    ui.label("Last name").classes("text-xs font-semibold text-slate-700")
                    last_name_input = (
                        ui.input(placeholder="Doe")
                        .props("outlined dense")
                        .classes("glass-input w-full")
                    )

            ui.label("Email address").classes("text-xs font-semibold text-slate-700 mb-1")
            email_input = (
                ui.input(placeholder="name@clinic.org")
                .props("outlined dense type=email")
                .classes("glass-input w-full mb-3")
            )
            with email_input.add_slot("prepend"):
                ui.icon("mail_outline", size="18px").classes("text-slate-400")

            ui.label("Username").classes("text-xs font-semibold text-slate-700 mb-1")
            username_input = (
                ui.input(placeholder="jane_doe")
                .props("outlined dense")
                .classes("glass-input w-full mb-3")
            )
            with username_input.add_slot("prepend"):
                ui.icon("alternate_email", size="18px").classes("text-slate-400")

            ui.label("Password").classes("text-xs font-semibold text-slate-700 mb-1")

            password_input = make_password_field("At least 8 characters", "w-full mb-4")

            status_label = ui.label("").classes("text-xs text-center w-full min-h-4 mb-2")

            continue_btn = (
                ui.button("Continue to Confirm Password  →")
                .props("no-caps unelevated")
                .classes("primary-teal-btn w-full py-2.5 text-white font-semibold text-sm")
            )

            render_hipaa_footer()

    def handle_signup_continue() -> None:
        first_name = (first_name_input.value or "").strip()
        last_name = (last_name_input.value or "").strip()
        email = (email_input.value or "").strip().lower()
        username = (username_input.value or "").strip().lower()
        password = password_input.value or ""

        if not first_name or not last_name:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Please enter both first name and last name."
            return

        if not is_valid_email(email):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Please enter a valid email address."
            return

        if db.email_exists(email):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "An account with this email already exists."
            return

        if len(username) < 3 or " " in username:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Username must be at least 3 characters with no spaces."
            return

        if db.username_exists(username):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "That username is already taken."
            return

        if len(password) < 8:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Password must be at least 8 characters."
            return

        salt, pw_hash = hash_password(password)
        db.save_pending_account(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            salt=salt,
            password_hash=pw_hash,
        )
        ui.navigate.to(f"/confirm-password?username={username}")

    continue_btn.on("click", handle_signup_continue)


@ui.page("/confirm-password")
def confirm_password_page(username: str = "") -> None:
    setup_page_shell()

    available_usernames = db.list_confirmable_usernames(username)

    with ui.column().classes("relative z-10 w-full items-center justify-center flex-grow px-3 sm:px-4 py-4 sm:py-6"):
        with ui.card().classes("glass-card w-full max-w-sm p-6 sm:p-7 rounded-3xl"):
            render_card_top("Confirm your password", "Verify your credentials to finish setup")

            ui.label("Selected username").classes("text-xs font-semibold text-slate-700 mb-1")
            if available_usernames:
                username_select = (
                    ui.select(available_usernames, value=available_usernames[0])
                    .props("outlined dense")
                    .classes("glass-input w-full mb-3.5")
                )
            else:
                username_select = (
                    ui.input(placeholder="Enter username")
                    .props("outlined dense")
                    .classes("glass-input w-full mb-3.5")
                )

            ui.label("Confirm password").classes("text-xs font-semibold text-slate-700 mb-1")
            confirm_input = make_password_field("Re-enter password", "w-full mb-4")

            status_label = ui.label("").classes("text-xs text-center w-full min-h-4 mb-2")

            confirm_btn = (
                ui.button("Continue to Dashboard")
                .props("no-caps unelevated")
                .classes("primary-teal-btn w-full py-2.5 text-white font-semibold text-sm")
            )

            ui.link("← Back to Sign In", "/").classes(
                "text-xs text-center w-full mt-3.5 no-underline font-semibold"
            ).style("color: #0b6b73;")

            render_hipaa_footer()

    def handle_confirm() -> None:
        selected_user = (username_select.value or "").strip().lower()
        confirmed_password = confirm_input.value or ""

        if not selected_user:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Please select or enter a username."
            return

        account = db.get_account_for_confirmation(selected_user)
        if not account:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "No pending account found for that username. Create an account first."
            return

        _, candidate_hash = hash_password(confirmed_password, account["salt"])
        if not secrets.compare_digest(candidate_hash, account["password_hash"]):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Passwords do not match. Please try again."
            return

        db.finalize_account(selected_user)
        session_token = secrets.token_urlsafe(24)
        db.create_session(session_token, selected_user)
        status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 font-semibold")
        status_label.style("color: #0b6b73;")
        status_label.text = f"Welcome, @{selected_user}! Opening dashboard..."
        ui.timer(
            0.8,
            lambda: ui.navigate.to(f"/dashboard?token={session_token}&username={selected_user}"),
            once=True,
        )

    confirm_btn.on("click", handle_confirm)


@ui.page("/forgot-password")
def forgot_password_page() -> None:
    setup_page_shell()
    state = {"sent_email": ""}

    with ui.column().classes("relative z-10 w-full items-center justify-center flex-grow px-3 sm:px-4 py-4 sm:py-6"):
        with ui.card().classes("glass-card w-full max-w-sm p-6 sm:p-7 rounded-3xl"):
            render_card_top("Reset your password", "We'll send a 4-digit verification code to your email")

            ui.label("Account email address").classes("text-xs font-semibold text-slate-700 mb-1")
            email_input = (
                ui.input(placeholder="name@clinic.org")
                .props("outlined dense type=email")
                .classes("glass-input w-full mb-3")
            )
            with email_input.add_slot("prepend"):
                ui.icon("mail_outline", size="18px").classes("text-slate-400")

            send_otp_btn = (
                ui.button("Send 4-Digit OTP")
                .props("no-caps unelevated")
                .classes("primary-teal-btn w-full py-2.5 text-white font-semibold text-sm mb-3")
            )

            otp_section = ui.column().classes("w-full gap-1")
            otp_section.set_visibility(False)

            with otp_section:
                demo_banner = ui.label("").classes(
                    "text-xs text-center w-full px-3 py-2 rounded-lg mb-2 font-medium"
                ).style(
                    "background: rgba(11, 107, 115, 0.10); color: #0b6b73; "
                    "border: 1px solid rgba(11, 107, 115, 0.22);"
                )

                with ui.row().classes("w-full items-center justify-between mb-1"):
                    ui.label("4-Digit OTP Code").classes("text-xs font-semibold text-slate-700")
                    resend_link = (
                        ui.link("Resend code", "#")
                        .classes("text-xs no-underline font-semibold")
                        .style("color: #0b6b73;")
                    )

                otp_input = (
                    ui.input(placeholder="••••")
                    .props("outlined dense maxlength=4")
                    .classes("glass-input otp-input w-full mb-3")
                )

                verify_btn = (
                    ui.button("Verify Code  →")
                    .props("no-caps unelevated")
                    .classes("primary-teal-btn w-full py-2.5 text-white font-semibold text-sm")
                )

            status_label = ui.label("").classes("text-xs text-center w-full min-h-4 mt-2 mb-1")

            ui.link("← Back to Sign In", "/").classes(
                "text-xs text-center w-full mt-3 no-underline font-semibold"
            ).style("color: #0b6b73;")

            render_hipaa_footer()

    def issue_otp() -> None:
        email = (email_input.value or "").strip().lower()
        if not is_valid_email(email):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mt-2 mb-1 text-red-600 font-medium")
            status_label.text = "Please enter a valid email address."
            return

        if not db.get_user_by_email(email):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mt-2 mb-1 text-red-600 font-medium")
            status_label.text = "No account found with that email address."
            return

        code = f"{secrets.randbelow(10000):04d}"
        db.save_otp(email, code)
        state["sent_email"] = email

        otp_section.set_visibility(True)
        send_otp_btn.set_visibility(False)
        demo_banner.text = f"4-digit OTP sent to {email} (Test Code: {code})"
        status_label.classes(replace="text-xs text-center w-full min-h-4 mt-2 mb-1 font-medium")
        status_label.style("color: #0b6b73;")
        status_label.text = "Enter the 4-digit code above to continue."

    def handle_resend(e) -> None:
        issue_otp()

    def handle_verify_otp() -> None:
        email = state["sent_email"] or (email_input.value or "").strip().lower()
        entered_code = (otp_input.value or "").strip()
        stored_code = db.get_otp(email)

        if not stored_code:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mt-2 mb-1 text-red-600 font-medium")
            status_label.text = "Please request a 4-digit OTP first."
            return

        if len(entered_code) != 4 or not secrets.compare_digest(entered_code, stored_code):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mt-2 mb-1 text-red-600 font-medium")
            status_label.text = "Invalid 4-digit code. Please check and try again."
            return

        db.delete_otp(email)
        ui.navigate.to(f"/reset-password?email={email}")

    send_otp_btn.on("click", issue_otp)
    resend_link.on("click", handle_resend)
    verify_btn.on("click", handle_verify_otp)


@ui.page("/reset-password")
def reset_password_page(email: str = "") -> None:
    setup_page_shell()
    target_email = email.strip().lower()

    with ui.column().classes("relative z-10 w-full items-center justify-center flex-grow px-3 sm:px-4 py-4 sm:py-6"):
        with ui.card().classes("glass-card w-full max-w-sm p-6 sm:p-7 rounded-3xl"):
            render_card_top("Create new password", "Choose a strong password for your account")

            if target_email:
                ui.label(f"Resetting password for {target_email}").classes(
                    "text-xs text-center w-full mb-3 font-medium text-slate-600"
                )

            ui.label("New password").classes("text-xs font-semibold text-slate-700 mb-1")
            new_password_input = make_password_field("At least 8 characters", "w-full mb-3.5")

            ui.label("Confirm new password").classes("text-xs font-semibold text-slate-700 mb-1")
            confirm_password_input = make_password_field("Re-enter new password", "w-full mb-4")

            status_label = ui.label("").classes("text-xs text-center w-full min-h-4 mb-2")

            reset_btn = (
                ui.button("Reset Password")
                .props("no-caps unelevated")
                .classes("primary-teal-btn w-full py-2.5 text-white font-semibold text-sm")
            )

            ui.link("← Back to Sign In", "/").classes(
                "text-xs text-center w-full mt-3.5 no-underline font-semibold"
            ).style("color: #0b6b73;")

            render_hipaa_footer()

    def handle_reset() -> None:
        if not target_email or not db.get_user_by_email(target_email):
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Invalid or expired reset request. Please try Forgot Password again."
            return

        new_pw = new_password_input.value or ""
        confirm_pw = confirm_password_input.value or ""

        if len(new_pw) < 8:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "New password must be at least 8 characters."
            return

        if new_pw != confirm_pw:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Passwords do not match."
            return

        salt, pw_hash = hash_password(new_pw)
        updated = db.update_password_by_email(target_email, salt, pw_hash)
        if not updated:
            status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 text-red-600 font-medium")
            status_label.text = "Could not update password. Please try again."
            return

        status_label.classes(replace="text-xs text-center w-full min-h-4 mb-2 font-semibold")
        status_label.style("color: #0b6b73;")
        status_label.text = "Password updated! Redirecting to Sign In..."
        ui.timer(1.0, lambda: ui.navigate.to("/"), once=True)

    reset_btn.on("click", handle_reset)


db.init_db()
appointments_db.init_appointments_table()
app = nicegui_app

if __name__ in {"__main__", "__mp_main__"}:
    port = int(os.environ.get("PORT", "8080"))
    ui.run(title="HealthReach.AI", port=port, reload=False)