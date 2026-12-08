"""PhishGuard Streamlit application."""

import html
import json
import streamlit as st

from src import config


def load_site_content() -> dict:
    """Load all UI copy, team info, warning signs, and examples from JSON."""
    return json.loads(config.CONTENT_PATH.read_text(encoding="utf-8"))


def build_theme_variables() -> str:
    """Generate CSS custom properties from src/config.py."""
    c = config.COLORS
    return (
        ":root {"
        f"--bg: {c['bg']};"
        f"--text: {c['text']};"
        f"--muted: {c['muted']};"
        f"--accent: {c['accent']};"
        f"--card: {c['card']};"
        f"--input: {c['input']};"
        f"--border: {c['border']};"
        f"--safe: {c['safe']};"
        f"--phishing: {c['phishing']};"
        f"--active-pill: {c['active_pill']};"
        f"--unsure: {c['unsure']};"
        f"--font-family: '{config.FONT_FAMILY}';"
        f"--max-width: {config.MAX_WIDTH_PX}px;"
        f"--search-width: {config.SEARCH_CARD_WIDTH_PX}px;"
        "}"
    )


def inject_theme_and_background() -> None:
    """Load assets/style.css with config tokens and render animated background."""
    css_text = config.STYLE_PATH.read_text(encoding="utf-8")
    st.html(f"<style>{build_theme_variables()}\n{css_text}</style>")
    st.html(
        """
        <div class="pg-bg-layer" aria-hidden="true">
          <div class="pg-top-beam"></div>
          <div class="pg-dots-field"></div>
          <div class="pg-dots-field pg-dots-field--slow"></div>
        </div>
        """
    )


def init_session_state(default_page: str) -> None:
    """Initialize required Streamlit session state keys."""
    if "page" not in st.session_state:
        st.session_state["page"] = default_page
    if "url_input" not in st.session_state:
        st.session_state["url_input"] = ""
    if "recent_checks" not in st.session_state:
        st.session_state["recent_checks"] = []
    if "phase2_notice" not in st.session_state:
        st.session_state["phase2_notice"] = ""


def set_page(page_name: str) -> None:
    st.session_state["page"] = page_name


def set_example_url(url: str) -> None:
    st.session_state["url_input"] = url
    st.session_state["phase2_notice"] = ""


def render_navigation(app_content: dict) -> None:
    """Render top navigation bar with brand left and pill buttons right."""
    nav_items = app_content["nav"]
    mock_html = ""
    if config.USE_MOCK_MODEL:
        mock_text = html.escape(app_content["mock_badge"])
        mock_html = f'<span class="pg-mock-badge">{mock_text}</span>'

    with st.container(key="pg_nav"):
        left_col, right_col = st.columns([5, 5], vertical_alignment="center")
        with left_col:
            brand_name = html.escape(app_content["name"])
            st.html(
                f"""
                <div class="pg-brand-wrap">
                  <span class="pg-brand-text">{brand_name}</span>
                  {mock_html}
                </div>
                """
            )
        with right_col:
            btn_cols = st.columns(len(nav_items))
            for idx, page_name in enumerate(nav_items):
                is_active = st.session_state["page"] == page_name
                with btn_cols[idx]:
                    st.button(
                        page_name,
                        key=f"nav_{idx}",
                        type="primary" if is_active else "secondary",
                        use_container_width=True,
                        on_click=set_page,
                        args=(page_name,),
                    )


def render_floating_logo() -> None:
    """Render 210px floating glossy sphere with padlock and 3 tilted rings."""
    st.html(
        """
        <div class="pg-logo-stage pg-reveal pg-stagger-1" aria-hidden="true">
          <div class="pg-ring pg-ring--blue"></div>
          <div class="pg-ring pg-ring--teal"></div>
          <div class="pg-ring pg-ring--violet"></div>
          <div class="pg-sphere">
            <svg class="pg-padlock-svg" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M7 10V7.5C7 4.74 9.24 2.5 12 2.5C14.76 2.5 17 4.74 17 7.5V10"
                    stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round"/>
              <rect x="4.5" y="10" width="15" height="11.5" rx="3" fill="#FFFFFF"/>
              <circle cx="12" cy="15.3" r="1.45" fill="#184388"/>
              <path d="M12 16.5V18.5" stroke="#184388" stroke-width="1.8" stroke-linecap="round"/>
            </svg>
          </div>
        </div>
        """
    )


def render_warning_signs_marquee(heading: str, signs: list[dict]) -> None:
    """Render endless scrolling warning sign cards that pause on hover."""
    cards_html = []
    for item in signs * 2:
        title = html.escape(item["title"])
        desc = html.escape(item["description"])
        cards_html.append(
            f"""
            <div class="pg-warning-card">
              <div class="pg-warning-card-title">{title}</div>
              <p class="pg-warning-card-desc">{desc}</p>
            </div>
            """
        )

    st.html(
        f"""
        <div class="pg-reveal pg-stagger-5">
          <h2 class="pg-section-heading">{html.escape(heading)}</h2>
          <div class="pg-marquee-viewport">
            <div class="pg-marquee-track">
              {''.join(cards_html)}
            </div>
          </div>
        </div>
        """
    )


def render_scanner_panel(check_content: dict) -> None:
    """Render 240px radar on the left and Recent checks panel on the right."""
    recent_heading = html.escape(check_content["recent_heading"])
    recent_empty = html.escape(check_content["recent_empty"])
    recent_items = st.session_state.get("recent_checks", [])

    if not recent_items:
        recent_body_html = f'<div class="pg-recent-empty">{recent_empty}</div>'
    else:
        rows = []
        for item in recent_items:
            rows.append(
                f'<div class="pg-recent-row"><span>{html.escape(str(item))}</span></div>'
            )
        recent_body_html = "".join(rows)

    st.html(
        f"""
        <div class="pg-card pg-scanner-panel pg-reveal pg-stagger-4">
          <div class="pg-radar-wrap">
            <div class="pg-radar" aria-hidden="true">
              <div class="pg-radar-ring pg-radar-ring--1"></div>
              <div class="pg-radar-ring pg-radar-ring--2"></div>
              <div class="pg-radar-ring pg-radar-ring--3"></div>
              <div class="pg-radar-crosshair-h"></div>
              <div class="pg-radar-crosshair-v"></div>
              <div class="pg-radar-sweep"></div>
              <div class="pg-radar-dot pg-radar-dot--1"></div>
              <div class="pg-radar-dot pg-radar-dot--2"></div>
              <div class="pg-radar-dot pg-radar-dot--3"></div>
            </div>
          </div>
          <div>
            <div class="pg-recent-title">{recent_heading}</div>
            {recent_body_html}
          </div>
        </div>
        """
    )


def render_check_link_page(site: dict) -> None:
    """Render the Check link page top to bottom."""
    check_content = site["check_link"]

    render_floating_logo()

    st.html(
        f"""
        <div class="pg-hero pg-reveal pg-stagger-2">
          <span class="pg-hero-label">{html.escape(check_content["label"])}</span>
          <h1 class="pg-hero-heading">{html.escape(check_content["heading"])}</h1>
          <p class="pg-hero-subtitle">{html.escape(check_content["subtitle"])}</p>
        </div>
        """
    )

    # Search card (720px)
    with st.container(key="pg_search_card"):
        in_col, btn_col = st.columns([4, 1.3], vertical_alignment="center")
        with in_col:
            st.text_input(
                label=check_content["label"],
                key="url_input",
                placeholder=check_content["input_placeholder"],
                label_visibility="collapsed",
            )
        with btn_col:
            clicked = st.button(
                check_content["button_label"],
                key="check_btn",
                use_container_width=True,
            )

    # Example pills
    examples = check_content["examples"]
    with st.container(key="pg_examples_row"):
        lbl_col, safe_col, bad_col, _spacer = st.columns([1.4, 1.1, 1.3, 2.2], vertical_alignment="center")
        with lbl_col:
            st.html(
                f'<div class="pg-examples-label">{html.escape(check_content["examples_label"])}</div>'
            )
        for col, ex in zip([safe_col, bad_col], examples):
            pill_key = f"ex_{ex['kind']}"
            with col:
                st.button(
                    ex["label"],
                    key=pill_key,
                    use_container_width=True,
                    on_click=set_example_url,
                    args=(ex["url"],),
                )

    if clicked:
        entered = st.session_state["url_input"].strip()
        if not entered:
            st.error("Please enter or paste a link first.")
        else:
            st.info("Design preview active: link prediction connects in Phase 5.")

    render_scanner_panel(check_content)
    render_warning_signs_marquee(
        check_content["warning_signs_heading"],
        check_content["warning_signs"],
    )


def render_placeholder_page(title: str) -> None:
    """Temporary placeholder for pages built in Phase 3."""
    st.html(
        f"""
        <div class="pg-card pg-reveal pg-stagger-1" style="text-align:center; max-width:720px; margin:2rem auto;">
          <h2 style="margin-top:0;">{html.escape(title)}</h2>
          <p style="color: var(--muted); margin-bottom:0;">
            This page design will be built in Phase 3.
          </p>
        </div>
        """
    )


def main() -> None:
    site = load_site_content()
    app_content = site["app"]

    st.set_page_config(
        page_title=app_content["name"],
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    init_session_state(default_page=app_content["nav"][0])
    inject_theme_and_background()
    render_navigation(app_content)

    current_page = st.session_state["page"]
    nav_pages = app_content["nav"]

    if current_page == nav_pages[0]:
        render_check_link_page(site)
    else:
        render_placeholder_page(current_page)


if __name__ == "__main__":
    main()