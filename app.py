
"""PhishGuard Streamlit application."""

import html
import json
import time

import streamlit as st

from src import config
from src.validation import validate_url
from src.llm_warning import EXPLAIN, generate_warning
from src.predict import predict_url


SAFE_EXPLAIN = {
    "having_IP_Address": "uses a regular website name instead of a raw IP address",
    "URL_Length": "the link length looks normal",
    "Shortining_Service": "uses a full link rather than a URL shortener",
    "having_At_Symbol": "no '@' redirect symbol found",
    "double_slash_redirecting": "no unexpected '//' redirect found",
    "Prefix_Suffix": "no suspicious dash in the main domain name",
    "having_Sub_Domain": "normal number of domain parts",
    "SSLfinal_State": "uses a secure https connection",
    "port": "uses a standard web port",
    "HTTPS_token": "does not misuse 'https' inside the domain name",
}


def load_site_content() -> dict:
    """Load all UI copy, team info, warning signs, and examples."""
    return json.loads(
        config.CONTENT_PATH.read_text(encoding="utf-8")
    )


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
    """Load CSS and render the animated background."""
    css_text = config.STYLE_PATH.read_text(encoding="utf-8")

    st.html(
        f"<style>{build_theme_variables()}\n{css_text}</style>"
    )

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

    if "last_result" not in st.session_state:
        st.session_state["last_result"] = None


def set_page(page_name: str) -> None:
    st.session_state["page"] = page_name


def set_example_url(url: str) -> None:
    st.session_state["url_input"] = url


def _is_mock_active() -> bool:
    return predict_url.__module__ == "src.mock_predict"


def _display_kind(verdict: str, confidence: float) -> str:
    """Determine the verdict that should be displayed to the user."""

    if float(confidence) < config.LOW_CONFIDENCE:
        return "unsure"

    if verdict == "Phishing":
        return "phishing"

    return "safe"


def _warning_verdict(verdict: str, confidence: float) -> str:
    """Make the warning generator use the displayed verdict."""

    kind = _display_kind(verdict, confidence)

    if kind == "unsure":
        return "Not sure"

    if kind == "phishing":
        return "Phishing"

    return "Safe"


def render_navigation(app_content: dict) -> None:
    """Render the top navigation bar."""

    nav_items = app_content["nav"]
    mock_html = ""

    if _is_mock_active():
        mock_text = html.escape(app_content["mock_badge"])
        mock_html = f'<span class="pg-mock-badge">{mock_text}</span>'

    with st.container(key="pg_nav"):

        left_col, right_col = st.columns(
            [5, 5],
            vertical_alignment="center"
        )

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
    """Render the floating logo."""

    st.html(
        """
        <div class="pg-logo-stage">
          <div class="pg-logo-3d">
            <div class="pg-sphere">
              <div class="pg-padlock" aria-hidden="true">
                <div class="pg-padlock-shackle"></div>
                <div class="pg-padlock-body">
                  <div class="pg-padlock-keyhole"></div>
                </div>
              </div>
            </div>
            <div class="pg-ring pg-ring--blue"></div>
            <div class="pg-ring pg-ring--teal"></div>
            <div class="pg-ring pg-ring--violet"></div>
          </div>
        </div>
        """
    )


def render_result_card(result: dict, site: dict) -> None:
    """Render prediction results and warning details."""

    check_content = site["check_link"]

    kind = _display_kind(
        result["verdict"],
        result["confidence"]
    )

    if kind == "unsure":

        verdict_display = check_content["verdict_labels"]["unsure"]

        banner_note = (
            "PhishGuard is not sure about this link. "
            "Treat it as risky and check with the sender another way."
        )

    elif kind == "phishing":

        verdict_display = (
            f"Likely PHISHING ({result['confidence']:.0%} confident)"
        )

        banner_note = ""

    else:

        verdict_display = (
            f"Looks SAFE ({result['confidence']:.0%} confident)"
        )

        banner_note = ""

    confidence_pct = (
        f"{round(float(result['confidence']) * 100)}%"
    )

    mock_pill = ""

    if _is_mock_active():

        mock_pill = (
            f'<span class="pg-mock-badge">'
            f'{html.escape(site["app"]["mock_badge"])}</span>'
        )

    fallback_note = ""

    if result.get("warning_source") == "fallback":

        fallback_note = (
            '<div style="color:var(--muted); '
            'font-size:0.82rem; margin-bottom:0.85rem;">'
            "Warning generated from a built-in template."
            "</div>"
        )

    banner_html = ""

    if banner_note:

        banner_html = (
            '<div style="color:var(--accent); '
            'font-size:0.92rem; margin-bottom:0.85rem;">'
            f"{html.escape(banner_note)}</div>"
        )

    feature_chips = []

    for feat in result.get("top_features", [])[:3]:

        name = str(feat.get("name", "Unknown feature"))

        try:
            val = int(feat.get("value", 1))
        except (TypeError, ValueError):
            val = 1

        if val != 1:

            status = "Suspicious"
            reason = EXPLAIN.get(name, name)

        else:

            status = "Normal"
            reason = SAFE_EXPLAIN.get(
                name,
                "No suspicious sign found"
            )

        feature_chips.append(
            f"""
            <div class="pg-feature-chip">
              <div style="font-weight:700; margin-bottom:0.2rem;">
                {html.escape(name)} ({status})
              </div>
              <div style="font-size:0.8rem; color:var(--muted);">
                {html.escape(reason)}
              </div>
            </div>
            """
        )

    st.html(
        f"""
        <div class="pg-card pg-result-card pg-result-card--{kind}">

          <div class="pg-result-header">

            <div class="pg-result-badges">

              <span class="pg-verdict-pill pg-verdict-pill--{kind}">
                {html.escape(verdict_display)}
              </span>

              {mock_pill}

            </div>

            <div class="pg-confidence-box">

              {html.escape(check_content["confidence_label"])}:
              <strong>{confidence_pct}</strong>

              &middot; Checked in {result["elapsed"]:.1f} s

            </div>

          </div>

          {banner_html}

          <div class="pg-checked-url">
            {html.escape(result["url"])}
          </div>

          <div class="pg-result-section-label">
            {html.escape(check_content["warning_label"])}
          </div>

          <p class="pg-warning-text">
            {html.escape(result["warning"])}
          </p>

          {fallback_note}

          <div class="pg-result-section-label">
            {html.escape(check_content["features_label"])}
          </div>

          <div class="pg-features-grid">
            {''.join(feature_chips)}
          </div>

        </div>
        """
    )

    with st.expander("Technical details"):

        warning_source = result.get(
            "warning_source",
            "Unknown"
        )

        warning_error = result.get("warning_error")

        st.write(
            "**Warning source:**",
            warning_source
        )

        if warning_source == "fallback":

            st.warning(
                "Gemini did not generate this warning. "
                "PhishGuard used its built-in warning template."
            )

            if warning_error:

                st.error("Gemini diagnostic error:")
                st.code(str(warning_error))

            else:

                st.info(
                    "No Gemini error message was recorded."
                )

        elif warning_source == "gemini":

            st.success(
                "Warning generated successfully by Gemini."
            )

        else:

            st.info(
                "Warning source could not be identified."
            )

        st.write("**URL features:**")
        st.json(result.get("features", {}))

        st.write("**Top three features:**")
        st.json(result.get("top_features", []))

        st.caption(
            f"Total response time: {result['elapsed']:.1f} seconds"
        )


def render_warning_signs_marquee(
    heading: str,
    signs: list[dict]
) -> None:
    """Render the scrolling warning sign cards."""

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

          <h2 class="pg-section-heading">
            {html.escape(heading)}
          </h2>

          <div class="pg-marquee-viewport">

            <div class="pg-marquee-track">
              {''.join(cards_html)}
            </div>

          </div>

        </div>
        """
    )


def render_scanner_panel(check_content: dict) -> None:
    """Render radar and recent checks panel."""

    recent_heading = html.escape(
        check_content["recent_heading"]
    )

    recent_empty = html.escape(
        check_content["recent_empty"]
    )

    recent_items = st.session_state.get(
        "recent_checks",
        []
    )

    if not recent_items:

        recent_body_html = (
            f'<div class="pg-recent-empty">{recent_empty}</div>'
        )

    else:

        rows = []

        for idx, item in enumerate(recent_items):

            kind = item["kind"]

            verdict_text = (
                check_content["verdict_labels"].get(
                    kind,
                    item["verdict"]
                )
            )

            conf_pct = (
                f"{round(float(item['confidence']) * 100)}%"
            )

            url_escaped = html.escape(item["url"])

            delay = 0.06 * idx

            rows.append(
                f"""
                <div class="pg-recent-row"
                     style="animation-delay: {delay:.2f}s;">

                  <span class="pg-recent-url" title="{url_escaped}">
                    {url_escaped}
                  </span>

                  <div class="pg-recent-meta">

                    <span class="pg-recent-conf">
                      {conf_pct}
                    </span>

                    <span class="pg-recent-badge pg-recent-badge--{kind}">
                      {html.escape(verdict_text)}
                    </span>

                  </div>

                </div>
                """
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

            <div class="pg-recent-title">
              {recent_heading}
            </div>

            {recent_body_html}

          </div>

        </div>
        """
    )


def render_check_link_page(site: dict) -> None:
    """Render the Check link page."""

    check_content = site["check_link"]

    render_floating_logo()

    st.html(
        f"""
        <div class="pg-hero pg-reveal pg-stagger-2">

          <span class="pg-hero-label">
            {html.escape(check_content["label"])}
          </span>

          <h1 class="pg-hero-heading">
            {html.escape(check_content["heading"])}
          </h1>

          <p class="pg-hero-subtitle">
            {html.escape(check_content["subtitle"])}
          </p>

        </div>
        """
    )

    with st.container(key="pg_search_card"):

        in_col, btn_col = st.columns(
            [4, 1.3],
            vertical_alignment="center"
        )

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

    examples = check_content["examples"]

    with st.container(key="pg_examples_row"):

        lbl_col, safe_col, bad_col, _spacer = st.columns(
            [1.4, 1.1, 1.3, 2.2],
            vertical_alignment="center"
        )

        with lbl_col:

            st.html(
                f'<div class="pg-examples-label">'
                f'{html.escape(check_content["examples_label"])}</div>'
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

    st.html(
        '<p style="text-align:center; color:var(--muted); '
        'font-size:0.85rem; margin:-1.25rem auto 1.75rem;">'
        "Results can be wrong. Do not use PhishGuard for financial "
        "or legal decisions."
        "</p>"
    )

    if clicked:

        ok, cleaned_url, err_msg = validate_url(
            st.session_state["url_input"]
        )

        if not ok:

            st.error(err_msg)

        else:

            t0 = time.perf_counter()

            with st.spinner(check_content["spinner_text"]):

                prediction = predict_url(cleaned_url)

                if not prediction["ok"]:

                    st.error(prediction["error"])

                else:

                    # Ensure the warning matches the displayed verdict.
                    warning_verdict = _warning_verdict(
                        prediction["verdict"],
                        prediction["confidence"],
                    )

                    warn = generate_warning(
                        cleaned_url,
                        warning_verdict,
                        prediction["confidence"],
                        prediction["top_features"],
                        use_cache=False,
                    )

                    elapsed = time.perf_counter() - t0

                    result = {
                        "url": prediction["url"],
                        "verdict": prediction["verdict"],
                        "confidence": prediction["confidence"],
                        "phishing_probability": prediction["phishing_probability"],
                        "features": prediction["features"],
                        "top_features": prediction["top_features"],
                        "warning": warn["text"],
                        "warning_source": warn["source"],
                        "warning_error": warn.get("error"),
                        "elapsed": elapsed,
                    }

                    st.session_state["last_result"] = result

                    kind = _display_kind(
                        result["verdict"],
                        result["confidence"]
                    )

                    history = [
                        row
                        for row in st.session_state["recent_checks"]
                        if row["url"] != result["url"]
                    ]

                    history.insert(
                        0,
                        {
                            "url": result["url"],
                            "verdict": (
                                "Not sure"
                                if kind == "unsure"
                                else result["verdict"]
                            ),
                            "confidence": result["confidence"],
                            "kind": kind,
                        },
                    )

                    st.session_state["recent_checks"] = (
                        history[:config.RECENT_CHECKS_LIMIT]
                    )

    if st.session_state.get("last_result"):

        render_result_card(
            st.session_state["last_result"],
            site
        )

    render_scanner_panel(check_content)

    render_warning_signs_marquee(
        check_content["warning_signs_heading"],
        check_content["warning_signs"],
    )


def render_how_it_works_page(site: dict) -> None:
    """Render the How it works page."""

    how = site["how_it_works"]

    heading = html.escape(how["heading"])
    intro = html.escape(how["intro"])

    step_cards = []

    for idx, step in enumerate(how["steps"]):

        side_cls = (
            "pg-step-card--left"
            if idx % 2 == 0
            else "pg-step-card--right"
        )

        delay_sec = 0.12 * (idx + 1)

        num = html.escape(step["number"])
        title = html.escape(step["title"])
        desc = html.escape(step["description"])

        step_cards.append(
            f"""
            <div class="pg-card pg-step-card {side_cls}"
                 style="animation-delay: {delay_sec:.2f}s;">

              <div class="pg-step-num">{num}</div>

              <div>

                <h3 class="pg-step-title">{title}</h3>

                <p class="pg-step-desc">{desc}</p>

              </div>

            </div>
            """
        )

    st.html(
        f"""
        <div class="pg-split-hero pg-reveal pg-stagger-1">

          <div>

            <h1 class="pg-page-title">{heading}</h1>

            <p class="pg-page-intro">{intro}</p>

          </div>

          <div class="pg-browser-stage" aria-hidden="true">

            <div class="pg-browser-assembly">

              <div class="pg-browser-layer pg-browser-layer--back2"></div>
              <div class="pg-browser-layer pg-browser-layer--back1"></div>

              <div class="pg-browser-window">

                <div class="pg-browser-topbar">

                  <div class="pg-browser-dots">
                    <span></span><span></span><span></span>
                  </div>

                  <div class="pg-browser-urlbar">
                    <div class="pg-browser-urlbar-fill"></div>
                  </div>

                </div>

                <div class="pg-browser-bars">
                  <div class="pg-text-bar pg-text-bar--w90"></div>
                  <div class="pg-text-bar pg-text-bar--w70"></div>
                  <div class="pg-text-bar pg-text-bar--w82"></div>
                  <div class="pg-text-bar pg-text-bar--w55"></div>
                  <div class="pg-text-bar pg-text-bar--w64"></div>
                </div>

                <div class="pg-scan-beam"></div>

              </div>

              <div class="pg-floating-tick">
                <span class="pg-tick-mark" aria-hidden="true"></span>
              </div>

            </div>

          </div>

        </div>

        <div class="pg-steps-stack">
          {''.join(step_cards)}
        </div>
        """
    )


def render_about_page(site: dict) -> None:
    """Render the About page."""

    about = site["about"]

    heading = html.escape(about["heading"])
    description = html.escape(about["description"])
    team_heading = html.escape(about["team_heading"])

    info_cards = []

    for idx, card in enumerate(about["cards"]):

        stagger = f"pg-stagger-{min(idx + 2, 5)}"

        info_cards.append(
            f"""
            <div class="pg-card pg-reveal {stagger}">

              <h3 class="pg-about-card-title">
                {html.escape(card["title"])}
              </h3>

              <p class="pg-about-card-desc">
                {html.escape(card["description"])}
              </p>

            </div>
            """
        )

    team_cards = []

    for idx, member in enumerate(about["team"]):

        side_cls = (
            "pg-team-card--left"
            if idx % 2 == 0
            else "pg-team-card--right"
        )

        initials = html.escape(member["initials"])
        name = html.escape(member["name"])
        role = html.escape(member["role"])

        team_cards.append(
            f"""
            <div class="pg-card pg-team-card {side_cls}">

              <div class="pg-team-avatar">{initials}</div>

              <div>

                <h3 class="pg-team-name">{name}</h3>

                <p class="pg-team-role">{role}</p>

              </div>

            </div>
            """
        )

    st.html(
        f"""
        <div class="pg-about-hero pg-reveal pg-stagger-1">

          <div class="pg-globe-stage" aria-hidden="true">

            <div class="pg-globe">

              <div class="pg-globe-core"></div>

              <div class="pg-globe-ring pg-globe-ring--meridian-1"></div>
              <div class="pg-globe-ring pg-globe-ring--meridian-2"></div>
              <div class="pg-globe-ring pg-globe-ring--meridian-3"></div>
              <div class="pg-globe-ring pg-globe-ring--meridian-4"></div>
              <div class="pg-globe-ring pg-globe-ring--equator"></div>
              <div class="pg-globe-ring pg-globe-ring--lat-top"></div>
              <div class="pg-globe-ring pg-globe-ring--lat-bottom"></div>

            </div>

          </div>

          <div>

            <h1 class="pg-page-title">{heading}</h1>

            <p class="pg-page-intro">{description}</p>

          </div>

        </div>

        <div class="pg-about-cards">
          {''.join(info_cards)}
        </div>

        <div class="pg-reveal pg-stagger-4">

          <h2 class="pg-section-heading">{team_heading}</h2>

          <div class="pg-team-grid">
            {''.join(team_cards)}
          </div>

        </div>
        """
    )


def main() -> None:
    """Run the PhishGuard application."""

    site = load_site_content()

    app_content = site["app"]

    st.set_page_config(
        page_title=app_content["name"],
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    init_session_state(
        default_page=app_content["nav"][0]
    )

    inject_theme_and_background()

    render_navigation(app_content)

    current_page = st.session_state["page"]

    nav_pages = app_content["nav"]

    if current_page == nav_pages[0]:

        render_check_link_page(site)

    elif current_page == nav_pages[1]:

        render_how_it_works_page(site)

    else:

        render_about_page(site)


if __name__ == "__main__":
    main()
