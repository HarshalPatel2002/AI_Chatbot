
import streamlit as st


def inject_custom_css():
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600&display=swap');

        /* ==========================================
           1. DESIGN TOKENS
        ========================================== */

        :root {
            --bg-base: #030509;
            --bg-surface: rgba(10, 15, 26, 0.78);

            --accent-cyan: #38BDF8;
            --accent-blue: #6366F1;
            --accent-violet: #8B5CF6;
            --accent-purple: #D946EF;
            --accent-saffron: #FF9933;
            --accent-gold: #F4C46B;

            --border-glow: rgba(56, 189, 248, 0.25);
            --border-subtle: rgba(255, 255, 255, 0.08);
            --border-highlight: rgba(139, 92, 246, 0.35);

            --text-primary: #F8FAFC;
            --text-secondary: #94A3B8;
            --text-muted: #64748B;
        }

        /* ==========================================
           2. GLOBAL BACKGROUND
        ========================================== */

        html,
        body,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background-color: var(--bg-base) !important;
            color: var(--text-primary);
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;

            background-image:
                radial-gradient(circle at 50% -10%, rgba(56, 189, 248, 0.12) 0%, transparent 60%),
                radial-gradient(circle at 85% 40%, rgba(139, 92, 246, 0.08) 0%, transparent 50%),
                radial-gradient(circle at 15% 75%, rgba(217, 70, 239, 0.05) 0%, transparent 45%),
                linear-gradient(rgba(255, 255, 255, 0.015) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.015) 1px, transparent 1px);

            background-size:
                100% 100%,
                100% 100%,
                100% 100%,
                40px 40px,
                40px 40px;

            background-attachment: fixed;
        }

        header[data-testid="stHeader"] {
            background: transparent !important;
        }

        footer {
            visibility: hidden;
        }

        .block-container {
            max-width: 900px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 8.5rem !important;
        }

        /* ==========================================
           3. CHAT SCROLL LAYOUT
        ========================================== */

        [data-testid="stMain"]:not(:has(.empty-container)) .block-container::after {
            content: "";
            display: block;
            height: calc(100vh - 260px);
            pointer-events: none;
        }

        #gemini-scroll-fade-veil {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            height: 124px;
            pointer-events: none;
            z-index: 105;

            /* Top zone smoothly blurs/fades scrolling text; bottom 42px (1cm below searchbar) is 100% solid opaque so ZERO text is visible */
            background: linear-gradient(
                to bottom,
                rgba(3, 5, 9, 0) 0%,
                rgba(3, 5, 9, 0.65) 36%,
                rgba(3, 5, 9, 0.98) 62%,
                #030509 66%,
                #030509 100%
            );

            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);

            transition: opacity 0.35s ease;
        }

        /* Dedicated 100% solid opaque 1cm bottom cover strip below the search bar */
        #gemini-scroll-fade-veil::after {
            content: "";
            position: fixed;
            bottom: 0;
            left: inherit;
            right: 0;
            height: 40px;
            background-color: #030509 !important;
            background-image:
                radial-gradient(circle at 15% 75%, rgba(217, 70, 239, 0.05) 0%, transparent 45%),
                linear-gradient(rgba(255, 255, 255, 0.015) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.015) 1px, transparent 1px) !important;
            background-size: 100% 100%, 40px 40px, 40px 40px !important;
            background-attachment: fixed !important;
            pointer-events: none;
        }

        section[data-testid="stSidebar"][aria-expanded="true"] ~ div #gemini-scroll-fade-veil {
            left: 21rem;
        }

        [data-testid="stMain"]:has(.empty-container) #gemini-scroll-fade-veil {
            opacity: 0 !important;
        }

        #gemini-scroll-down-btn {
            position: fixed;
            bottom: 96px;
            left: 50%;
            transform: translateX(-50%) translateY(8px);

            width: 34px;
            height: 34px;
            border-radius: 50%;

            background: rgba(15, 23, 42, 0.88);
            border: 1px solid rgba(56, 189, 248, 0.35);
            color: #E2E8F0;

            display: flex;
            align-items: center;
            justify-content: center;

            cursor: pointer;
            z-index: 120;
            opacity: 0;
            pointer-events: none;

            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);

            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.55);

            transition:
                opacity 0.22s ease,
                transform 0.22s ease,
                border-color 0.2s ease,
                background 0.2s ease;
        }

        #gemini-scroll-down-btn:hover {
            background: rgba(30, 41, 59, 0.96);
            border-color: rgba(56, 189, 248, 0.75);
            color: #FFFFFF;
        }

        section[data-testid="stSidebar"][aria-expanded="true"] ~ div #gemini-scroll-down-btn {
            left: calc(50% + 10.5rem);
        }

        /* ==========================================
           4. CHAT MESSAGE ALIGNMENT
           USER      = RIGHT
           ASSISTANT = LEFT
        ========================================== */

        /* Common message row */
        div[data-testid="stChatMessage"] {
            display: flex !important;
            width: 100% !important;
            max-width: 100% !important;

            align-items: flex-start !important;
            gap: 10px !important;

            padding: 10px 16px !important;
            box-sizing: border-box !important;

            background: transparent !important;
        }

        /* Common message content */
        div[data-testid="stChatMessage"] > div[data-testid="stChatMessageContent"] {
            flex: 0 1 auto !important;
            width: auto !important;
            max-width: 75% !important;
            min-width: 0 !important;

            margin: 0 !important;
            padding: 0 !important;

            background: transparent !important;
            border: none !important;
            box-shadow: none !important;

            text-align: left !important;
            overflow-wrap: anywhere !important;
        }

        /* Assistant message stays LEFT */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]
        ) {
            flex-direction: row !important;
            justify-content: flex-start !important;
        }

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]
        ) > div[data-testid="stChatMessageContent"] {
            margin-left: 0 !important;
            margin-right: auto !important;
        }

        /* User message moves RIGHT */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) {
            flex-direction: row-reverse !important;
            justify-content: flex-start !important;
        }

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) > div[data-testid="stChatMessageContent"] {
            width: fit-content !important;
            max-width: 72% !important;
            margin-left: auto !important;
            margin-right: 0 !important;
        }

        /* ==========================================
           5. USER MESSAGE — CLEAN BLUE BUBBLE
        ========================================== */

        /* Remove unwanted backgrounds from user wrappers */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stChatMessageContent"],

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stVerticalBlock"],

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stElementContainer"],

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) .stMarkdown,

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stMarkdown"] > div {
            background: transparent !important;
            background-color: transparent !important;
            background-image: none !important;

            border: none !important;
            box-shadow: none !important;
        }

        /* Make user message containers compact */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stVerticalBlock"],
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stElementContainer"],
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) .stMarkdown {
            width: fit-content !important;
            max-width: 100% !important;
            min-width: 0 !important;
        }

        /* Actual blue bubble */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stMarkdownContainer"]:has(> p) {
            display: inline-block !important;

            width: fit-content !important;
            max-width: 100% !important;

            padding: 10px 16px !important;

            background: #2563EB !important;
            background-color: #2563EB !important;

            border: none !important;
            border-radius: 18px 18px 4px 18px !important;

            box-shadow: none !important;
            box-sizing: border-box !important;

            overflow-wrap: anywhere !important;
        }

        /* User bubble text */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stMarkdownContainer"] p {
            color: #FFFFFF !important;

            background: transparent !important;
            border: none !important;
            box-shadow: none !important;

            margin: 0 !important;
            padding: 0 !important;

            line-height: 1.6 !important;
        }

        /* Keep assistant message background transparent */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from assistant"]
        ) [data-testid="stChatMessageContent"] {
            background: transparent !important;
        }

        /* Mobile chat layout */
        @media (max-width: 768px) {
            div[data-testid="stChatMessage"] {
                padding: 8px 6px !important;
            }

            div[data-testid="stChatMessage"] > div[data-testid="stChatMessageContent"] {
                max-width: 88% !important;
            }

            div[data-testid="stChatMessage"]:has(
                > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
            ) > div[data-testid="stChatMessageContent"] {
                max-width: 85% !important;
            }
        }

        /* ==========================================
           6. CODE BLOCKS
        ========================================== */

        div[data-testid="stChatMessageContent"] pre,
        div[data-testid="stCodeBlock"] pre {
            background: linear-gradient(
                180deg,
                rgba(10, 16, 30, 0.96) 0%,
                rgba(6, 10, 20, 0.98) 100%
            ) !important;

            border: 1px solid rgba(56, 189, 248, 0.24) !important;
            border-top: 2px solid rgba(56, 189, 248, 0.55) !important;

            border-radius: 14px !important;
            padding: 16px 18px !important;
            margin: 12px 0 !important;

            box-shadow:
                0 10px 30px rgba(0, 0, 0, 0.45),
                inset 0 0 20px rgba(56, 189, 248, 0.04) !important;

            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.88rem !important;
            line-height: 1.65 !important;
            color: #E2E8F0 !important;
        }

        div[data-testid="stChatMessageContent"] pre code,
        div[data-testid="stCodeBlock"] pre code {
            background: transparent !important;
            border: none !important;
            padding: 0 !important;
            color: inherit !important;
            font-family: 'JetBrains Mono', monospace !important;
        }

        div[data-testid="stCodeBlock"] {
            background: transparent !important;
            border-radius: 14px !important;
        }

        div[data-testid="stCodeBlock"] button {
            background: rgba(15, 23, 42, 0.8) !important;
            border: 1px solid rgba(56, 189, 248, 0.3) !important;
            color: #38BDF8 !important;
            border-radius: 8px !important;
        }

        div[data-testid="stCodeBlock"] button:hover {
            background: rgba(56, 189, 248, 0.18) !important;
            color: #FFFFFF !important;
        }

        /* Inline code */
        div[data-testid="stChatMessageContent"] :not(pre) > code {
            background: rgba(56, 189, 248, 0.12) !important;
            color: #7DD3FC !important;
            border: 1px solid rgba(56, 189, 248, 0.28) !important;

            border-radius: 7px !important;
            padding: 2px 7px !important;

            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.86em !important;
            font-weight: 500 !important;
        }

        /* ==========================================
           7. SIDEBAR
        ========================================== */

        section[data-testid="stSidebar"] {
            background-color: var(--bg-surface) !important;
            border-right: 1px solid var(--border-subtle) !important;

            backdrop-filter: blur(20px) !important;
            box-shadow: 10px 0 40px rgba(0, 0, 0, 0.6);

            z-index: 150 !important;
        }

        section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            display: flex;
            flex-direction: column;
            min-height: 92vh;
        }

        .sidebar-brand {
            display: flex;
            align-items: center;
            gap: 14px;

            padding: 10px 4px 20px 4px;

            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 20px;
        }

        .brand-core {
            position: relative;
            width: 42px;
            height: 42px;

            border-radius: 12px;

            background: linear-gradient(
                135deg,
                var(--accent-cyan),
                var(--accent-violet)
            );

            display: flex;
            align-items: center;
            justify-content: center;

            box-shadow: 0 0 20px rgba(56, 189, 248, 0.4);
        }

        .brand-core::after {
            content: "💬";
            font-size: 20px;
        }

        .brand-text-title {
            font-size: 1.25rem;
            font-weight: 700;
            letter-spacing: 0.06em;

            background: linear-gradient(
                90deg,
                #FFFFFF 0%,
                #38BDF8 50%,
                #C084FC 100%
            );

            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .brand-text-sub {
            font-size: 0.72rem;
            color: var(--text-muted);
            letter-spacing: 0.08em;
            text-transform: uppercase;
            font-weight: 500;
        }

        section[data-testid="stSidebar"] .stElementContainer:has(.stButton),
        section[data-testid="stSidebar"] .stButton,
        section[data-testid="stSidebar"] .stButton > button {
            width: 100% !important;
            max-width: 100% !important;
        }

        /* New conversation button */
        section[data-testid="stSidebar"] .st-key-new_chat button {
            background: linear-gradient(
                135deg,
                rgba(56, 189, 248, 0.22) 0%,
                rgba(139, 92, 246, 0.28) 100%
            ) !important;

            color: #FFFFFF !important;
            border: 1px solid rgba(56, 189, 248, 0.5) !important;

            border-radius: 14px !important;
            padding: 11px 16px !important;

            font-size: 0.92rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.01em !important;

            justify-content: flex-start !important;
            text-align: left !important;

            box-shadow:
                0 4px 20px rgba(56, 189, 248, 0.16),
                inset 0 0 12px rgba(255, 255, 255, 0.05) !important;

            transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }

        section[data-testid="stSidebar"] .st-key-new_chat button:hover {
            background: linear-gradient(
                135deg,
                rgba(56, 189, 248, 0.34) 0%,
                rgba(139, 92, 246, 0.4) 100%
            ) !important;

            border-color: rgba(56, 189, 248, 0.85) !important;
            box-shadow: 0 6px 24px rgba(56, 189, 248, 0.28) !important;

            transform: translateY(-1px);
        }

        /* Conversation history */
        section[data-testid="stSidebar"] [class*="st-key-thread_"] button {
            background: rgba(15, 23, 42, 0.65) !important;
            color: #E2E8F0 !important;

            border: 1px solid rgba(56, 189, 248, 0.14) !important;
            border-radius: 12px !important;

            padding: 10px 14px !important;
            margin-bottom: 4px !important;

            font-size: 0.88rem !important;
            font-weight: 500 !important;

            justify-content: flex-start !important;
            text-align: left !important;

            overflow: hidden !important;
            text-overflow: ellipsis !important;
            white-space: nowrap !important;

            transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }

        section[data-testid="stSidebar"] [class*="st-key-thread_"] button p {
            color: #E2E8F0 !important;
            margin: 0 !important;

            overflow: hidden !important;
            text-overflow: ellipsis !important;
            white-space: nowrap !important;
        }

        section[data-testid="stSidebar"] [class*="st-key-thread_"] button:hover {
            background: rgba(56, 189, 248, 0.12) !important;
            border-color: rgba(56, 189, 248, 0.42) !important;
            color: #FFFFFF !important;

            transform: translateX(3px);
            box-shadow: 0 4px 16px rgba(56, 189, 248, 0.12) !important;
        }

        section[data-testid="stSidebar"] [class*="st-key-thread_"] button:hover p {
            color: #FFFFFF !important;
        }

        /* Modern themed delete icon button matching conversation cards */
        section[data-testid="stSidebar"] [class*="st-key-del_"] button {
            background: rgba(15, 23, 42, 0.65) !important;
            color: #94A3B8 !important;

            border: 1px solid rgba(56, 189, 248, 0.14) !important;
            border-radius: 12px !important;

            padding: 10px 0 !important;
            min-height: 42px !important;
            margin-bottom: 4px !important;

            display: flex !important;
            align-items: center !important;
            justify-content: center !important;

            transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }

        section[data-testid="stSidebar"] [class*="st-key-del_"] button span[data-testid="stIconMaterial"] {
            font-size: 1.15rem !important;
            color: #94A3B8 !important;
            transition: color 0.2s ease, transform 0.2s ease !important;
        }

        section[data-testid="stSidebar"] [class*="st-key-del_"] button:hover {
            background: rgba(239, 68, 68, 0.14) !important;
            border-color: rgba(248, 113, 113, 0.48) !important;
            color: #F87171 !important;
            box-shadow: 0 4px 16px rgba(239, 68, 68, 0.18) !important;
        }

        section[data-testid="stSidebar"] [class*="st-key-del_"] button:hover span[data-testid="stIconMaterial"] {
            color: #F87171 !important;
            transform: scale(1.08);
        }

        /* Login dock */
        section[data-testid="stSidebar"] .st-key-login_dock {
            margin-top: auto !important;
            padding-top: 16px;
            border-top: 1px solid var(--border-subtle);
        }

        section[data-testid="stSidebar"] .st-key-login_dock button {
            background: linear-gradient(
                135deg,
                rgba(56, 189, 248, 0.14),
                rgba(139, 92, 246, 0.2)
            ) !important;

            color: #F8FAFC !important;
            border: 1px solid rgba(56, 189, 248, 0.38) !important;

            border-radius: 14px !important;
            padding: 10px 14px !important;

            font-weight: 600 !important;
            justify-content: center !important;
            text-align: center !important;
        }

        section[data-testid="stSidebar"] .st-key-login_dock button:hover {
            border-color: rgba(139, 92, 246, 0.75) !important;
            box-shadow: 0 6px 24px rgba(139, 92, 246, 0.25) !important;
        }

        /* ==========================================
           8. WELCOME SCREEN
        ========================================== */

        .empty-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;

            text-align: center;

            padding-top: calc(35vh - 150px);
            padding-bottom: 20px;

            animation: fadeIn 0.65s ease-out;
        }

        .orb-wrapper {
            position: relative;

            width: 96px;
            height: 96px;

            margin-bottom: 22px;

            display: flex;
            align-items: center;
            justify-content: center;
        }

        .orb-core {
            width: 58px;
            height: 58px;

            border-radius: 50%;

            background: radial-gradient(
                circle at 35% 35%,
                #38BDF8 0%,
                #8B5CF6 55%,
                #FF9933 95%
            );

            box-shadow:
                0 0 50px rgba(56, 189, 248, 0.45),
                0 0 20px rgba(255, 153, 51, 0.25),
                inset 0 0 20px rgba(255, 255, 255, 0.8);

            animation: float 4s ease-in-out infinite;
        }

        .orb-ring {
            position: absolute;

            width: 92px;
            height: 92px;

            border-radius: 50%;

            border: 1.5px solid rgba(56, 189, 248, 0.35);
            border-top-color: rgba(244, 196, 107, 0.5);
            border-bottom-color: rgba(217, 70, 239, 0.35);

            animation: spin 12s linear infinite;
        }

        .welcome-heading {
            font-size: 2.35rem;
            font-weight: 700;

            margin: 0;

            color: #F8FAFC;
            letter-spacing: -0.02em;
        }

        .welcome-brand {
            background: linear-gradient(
                110deg,
                #FFFFFF 0%,
                #38BDF8 40%,
                #C084FC 75%,
                #F4C46B 100%
            );

            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        /* ==========================================
           9. ASSISTANT IDENTITY
        ========================================== */

        .ai-identity-tag {
            display: inline-flex;
            align-items: center;
            gap: 8px;

            font-size: 0.75rem;
            font-weight: 600;

            color: var(--accent-cyan);
            letter-spacing: 0.08em;
            text-transform: uppercase;

            margin-bottom: 10px;
        }

        .status-dot {
            width: 7px;
            height: 7px;

            border-radius: 50%;

            background-color: var(--accent-cyan);
            box-shadow: 0 0 10px var(--accent-cyan);
        }

        /* ==========================================
           10. CHAT INPUT AREA
        ========================================== */

        div[data-testid="stBottom"],
        div[data-testid="stBottom"] > div,
        div[data-testid="stBottom"] > div > div,
        div[data-testid="stBottomBlockContainer"] {
            background: transparent !important;
            background-color: transparent !important;

            box-shadow: none !important;
            border: none !important;

            padding-top: 0 !important;
            padding-bottom: 0 !important;
            margin: 0 !important;
        }

        div[data-testid="stBottom"] {
            bottom: 38px !important;
            top: auto !important;
            z-index: 110 !important;

            transition: bottom 0.42s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }

        /* Welcome / first-query screen: stay centered in the middle when empty;
           when user uploads files/images, drop smoothly down to bottom: 38px so it never overlaps the welcome title */
        [data-testid="stAppViewContainer"]:has(.empty-container) div[data-testid="stBottom"]:not(
            :has([data-testid="stFileUploaderFile"])
        ):not(
            :has([data-testid="stChatInputFileUploaderDropzone"] [data-testid="stFileUploaderFile"])
        ):not(
            :has(img)
        ) {
            bottom: calc(50vh - 134px) !important;
        }

        div[data-testid="stBottom"][data-stale="true"],
        div[data-testid="stBottom"] ~ div[data-testid="stBottom"] {
            display: none !important;
        }

        /* Chat input pill (Gemini-style stacked attachments above + controls below) */
        div[data-testid="stChatInput"] {
            max-width: 780px !important;
            width: 100% !important;

            margin: 0 auto !important;

            background: rgba(15, 20, 32, 0.94) !important;

            border: 1px solid rgba(56, 189, 248, 0.36) !important;
            border-radius: 28px !important;

            backdrop-filter: blur(24px) !important;

            box-shadow:
                0 8px 32px rgba(0, 0, 0, 0.65),
                0 0 18px rgba(56, 189, 248, 0.14) !important;

            padding: 6px 12px !important;
            min-height: 50px !important;

            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }

        div[data-testid="stChatInput"]:focus-within {
            border-color: rgba(56, 189, 248, 0.72) !important;

            box-shadow:
                0 10px 36px rgba(0, 0, 0, 0.7),
                0 0 22px rgba(56, 189, 248, 0.24) !important;
        }

        /* Base single-row layout when no files are attached */
        div[data-testid="stChatInput"] > div {
            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;

            align-items: flex-end !important;

            background: transparent !important;
            border: none !important;

            gap: 6px !important;
            min-height: 40px !important;
            width: 100% !important;
        }

        /* When files/images are attached: place attachment tray cleanly ON TOP (order: -1, width: 100%)
           and keep [+], textarea, [mic], and [send] on the bottom row */
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]),
        div[data-testid="stChatInput"] > div:has([data-testid="stChatInputFileUploaderDropzone"] [data-testid="stFileUploaderFile"]),
        div[data-testid="stChatInput"] > div:has(img) {
            flex-wrap: wrap !important;
            align-items: flex-end !important;
            padding-top: 4px !important;
        }

        /* Force attachment container / file list to occupy full top width above the input row */
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) > div:has([data-testid="stFileUploaderFile"]),
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) [data-testid="stFileUploaderFileList"],
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) section[data-testid="stFileUploaderDropzone"],
        div[data-testid="stChatInput"] > div:has(img) > div:has(img) {
            order: -1 !important;
            flex: 0 0 100% !important;
            width: 100% !important;
            max-width: 100% !important;

            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            align-items: center !important;
            gap: 10px !important;

            background: transparent !important;
            overflow-x: auto !important;
            overflow-y: hidden !important;
            scrollbar-width: thin !important;
            scrollbar-color: rgba(56, 189, 248, 0.35) transparent !important;

            padding: 4px 4px 8px 4px !important;
            margin-bottom: 2px !important;
            border-bottom: none !important;
        }

        /* Remove any dark inner wrapper backgrounds inside stChatInput so cards blend smoothly */
        div[data-testid="stChatInput"] [data-testid="stChatInputFileUploaderDropzone"],
        div[data-testid="stChatInput"] [data-testid="stChatInputFileUploaderDropzone"] > div,
        div[data-testid="stChatInput"] [data-testid="stFileUploaderFileList"] > div {
            background: transparent !important;
            background-color: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }

        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) > div:has([data-testid="stFileUploaderFile"])::-webkit-scrollbar,
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) [data-testid="stFileUploaderFileList"]::-webkit-scrollbar {
            height: 4px !important;
        }

        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) > div:has([data-testid="stFileUploaderFile"])::-webkit-scrollbar-thumb,
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) [data-testid="stFileUploaderFileList"]::-webkit-scrollbar-thumb {
            background: rgba(56, 189, 248, 0.35) !important;
            border-radius: 999px !important;
        }

        /* Individual uploaded file/image card inside the top tray (blended frosted glass card) */
        div[data-testid="stChatInput"] [data-testid="stFileUploaderFile"] {
            position: relative !important;
            flex: 0 0 auto !important;
            display: inline-flex !important;
            align-items: center !important;
            gap: 8px !important;

            min-width: 124px !important;
            max-width: 195px !important;
            height: 52px !important;
            padding: 6px 28px 6px 8px !important;

            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(56, 189, 248, 0.2) !important;
            border-radius: 14px !important;
            box-shadow: none !important;
            margin: 0 !important;
            transition: background 0.18s ease, border-color 0.18s ease !important;
        }

        div[data-testid="stChatInput"] [data-testid="stFileUploaderFile"]:hover {
            background: rgba(255, 255, 255, 0.08) !important;
            border-color: rgba(56, 189, 248, 0.4) !important;
        }

        div[data-testid="stChatInput"] [data-testid="stFileUploaderFile"] img {
            width: 38px !important;
            height: 38px !important;
            object-fit: cover !important;
            border-radius: 8px !important;
            flex-shrink: 0 !important;
        }

        div[data-testid="stChatInput"] [data-testid="stFileUploaderFileData"] {
            display: flex !important;
            flex-direction: column !important;
            min-width: 0 !important;
            overflow: hidden !important;
        }

        div[data-testid="stChatInput"] [data-testid="stFileUploaderFileName"] {
            font-size: 0.8rem !important;
            font-weight: 600 !important;
            color: #F8FAFC !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
        }

        div[data-testid="stChatInput"] [data-testid="stFileUploaderFile"] small {
            font-size: 0.68rem !important;
            color: #94A3B8 !important;
        }

        /* Delete ('x') button pinned neatly on top-right of each file card */
        div[data-testid="stChatInput"] [data-testid="stFileUploaderDeleteBtn"],
        div[data-testid="stChatInput"] [data-testid="stFileUploaderFile"] button {
            position: absolute !important;
            top: 4px !important;
            right: 4px !important;
            width: 20px !important;
            height: 20px !important;
            min-width: 20px !important;
            min-height: 20px !important;
            padding: 0 !important;
            margin: 0 !important;
            background: rgba(15, 23, 42, 0.85) !important;
            color: #CBD5E1 !important;
            border-radius: 50% !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }

        div[data-testid="stChatInput"] [data-testid="stFileUploaderDeleteBtn"]:hover,
        div[data-testid="stChatInput"] [data-testid="stFileUploaderFile"] button:hover {
            background: rgba(239, 68, 68, 0.85) !important;
            color: #FFFFFF !important;
        }

        /* Bottom row textarea: stays full remaining width below the attachment tray, showing at least 4+ lines comfortably */
        div[data-testid="stChatInput"] textarea {
            flex: 1 1 0% !important;
            min-width: 140px !important;

            min-height: 40px !important;
            max-height: 220px !important;

            padding: 8px 46px 8px 6px !important;
            margin: 0 !important;

            background: transparent !important;
            color: var(--text-primary) !important;

            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 0.98rem !important;
            line-height: 1.45 !important;

            overflow-y: auto !important;
            resize: none !important;
        }

        div[data-testid="stChatInput"] textarea::placeholder {
            color: var(--text-muted) !important;
        }

        /* Plus (+) upload button on bottom-left */
        div[data-testid="stChatInput"] button:not(
            [data-testid="stChatInputSubmitButton"]
        ):not([data-testid="stFileUploaderDeleteBtn"]) {
            width: 34px !important;
            height: 34px !important;

            margin-bottom: 2px !important;

            background: transparent !important;
            color: var(--accent-cyan) !important;

            border: none !important;
            border-radius: 50% !important;

            flex-shrink: 0 !important;
        }

        div[data-testid="stChatInput"] button:not(
            [data-testid="stChatInputSubmitButton"]
        ):not([data-testid="stFileUploaderDeleteBtn"]):hover {
            background: rgba(56, 189, 248, 0.14) !important;
            color: #FFFFFF !important;
        }

        /* Submit arrow button on bottom-right */
        div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"] {
            width: 34px !important;
            height: 34px !important;

            margin-bottom: 2px !important;

            background: linear-gradient(
                135deg,
                var(--accent-cyan),
                var(--accent-violet)
            ) !important;

            color: #FFFFFF !important;
            border-radius: 50% !important;

            box-shadow: 0 0 14px rgba(56, 189, 248, 0.35) !important;

            flex-shrink: 0 !important;
        }

        div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"]:disabled {
            background: rgba(255, 255, 255, 0.08) !important;
            color: var(--text-muted) !important;
            box-shadow: none !important;
        }

        /* ==========================================
           11. ATTACHMENTS AND FILES
        ========================================== */

        /* Align user vertical block to the right so attachments sit cleanly above the blue question bubble without overlap */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stVerticalBlock"] {
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-end !important;
            gap: 12px !important;
        }

        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stElementContainer"],
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) .stMarkdown,
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stMarkdown"] {
            display: block !important;
            position: relative !important;
            margin: 0 !important;
            padding: 0 !important;
            height: auto !important;
            min-height: 0 !important;
            overflow: visible !important;
        }

        .user-media-grid {
            display: flex !important;
            flex-wrap: wrap !important;
            justify-content: flex-end !important;
            gap: 8px !important;
            max-width: 100% !important;
            margin: 0 0 6px 0 !important;
            padding: 0 !important;
            position: relative !important;
            z-index: 2 !important;
        }

        .user-media-card {
            width: 112px;
            height: 112px;
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(56, 189, 248, 0.28);
            background: rgba(15, 23, 42, 0.85);
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
            flex-shrink: 0;
        }

        .user-media-card img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            display: block;
        }

        .user-doc-card {
            width: 112px;
            height: 112px;
            border-radius: 14px;
            padding: 10px;
            box-sizing: border-box;
            background: rgba(30, 35, 48, 0.92);
            border: 1px solid rgba(255, 255, 255, 0.12);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
            flex-shrink: 0;
        }

        .user-doc-ext {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #CBD5E1;
            text-transform: uppercase;
        }

        .user-doc-name {
            font-size: 0.78rem;
            font-weight: 500;
            color: #F8FAFC;
            line-height: 1.25;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            word-break: break-word;
        }

        .chip-row {
            display: flex;
            flex-wrap: wrap;
            justify-content: flex-end;

            gap: 8px;
            margin-bottom: 4px;
        }

        .file-chip {
            display: inline-flex;
            align-items: center;
            gap: 8px;

            padding: 6px 12px;

            background: rgba(13, 19, 33, 0.85);
            border: 1px solid var(--border-highlight);
            border-radius: 12px;

            font-size: 0.82rem;
            color: var(--text-primary);
        }

        .chip-size {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.7rem;
            color: var(--accent-gold);
        }

        .ai-file-card {
            display: inline-flex;
            align-items: center;
            gap: 10px;

            padding: 10px 14px;
            margin: 8px 0 4px 0;

            background: rgba(13, 19, 33, 0.85);
            border: 1px solid var(--border-glow);
            border-radius: 12px;

            font-size: 0.86rem;
        }

        /* User image alignment */
        div[data-testid="stChatMessage"]:has(
            > div[data-testid="stChatMessageContent"][aria-label="Chat message from user"]
        ) [data-testid="stImage"] {
            display: flex;
            justify-content: flex-end;
        }

        div[data-testid="stChatMessageContent"] [data-testid="stImage"] img {
            border-radius: 12px !important;

            border: 1px solid var(--border-highlight) !important;

            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.5) !important;
        }

        /* ==========================================
           12. AI PROCESSING STAGE
        ========================================== */

        .stage-pill {
            display: inline-flex;
            align-items: center;
            gap: 10px;

            padding: 8px 16px;
            margin-bottom: 12px;

            border-radius: 999px;

            border: 1px solid var(--border-glow);
            background: rgba(56, 189, 248, 0.08);

            color: #BAE6FD;

            font-size: 0.82rem;
            font-weight: 600;

            position: relative;
            overflow: hidden;
        }

        .stage-pill::after {
            content: "";
            position: absolute;
            inset: 0;

            background: linear-gradient(
                110deg,
                transparent 30%,
                rgba(255, 255, 255, 0.14) 50%,
                transparent 70%
            );

            animation: shimmer 1.8s infinite;
        }

        .stage-dot {
            width: 8px;
            height: 8px;

            border-radius: 50%;

            background: currentColor;
            box-shadow: 0 0 10px currentColor;

            animation: pulseDot 1.2s ease-in-out infinite;
        }

        .stage-research {
            color: #C4B5FD;
            border-color: rgba(139, 92, 246, 0.45);
            background: rgba(139, 92, 246, 0.12);
        }

        .stage-image {
            color: var(--accent-gold);
            border-color: rgba(244, 196, 107, 0.45);
            background: rgba(244, 196, 107, 0.10);
        }

        .stage-web {
            color: var(--accent-cyan);
            border-color: rgba(56, 189, 248, 0.45);
            background: rgba(56, 189, 248, 0.10);
        }

        /* ==========================================
           13. DOWNLOAD BUTTONS
        ========================================== */

        [data-testid="stDownloadButton"] button {
            background: rgba(244, 196, 107, 0.08) !important;
            color: var(--accent-gold) !important;

            border: 1px solid rgba(244, 196, 107, 0.4) !important;
            border-radius: 999px !important;

            font-size: 0.84rem !important;
            font-weight: 600 !important;

            margin-top: 6px !important;
        }

        [data-testid="stDownloadButton"] button:hover {
            background: rgba(244, 196, 107, 0.16) !important;
            box-shadow: 0 4px 18px rgba(244, 196, 107, 0.2) !important;
        }

        /* ==========================================
           14. ANIMATIONS
        ========================================== */

        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(8px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes slideInRight {
            from {
                opacity: 0;
                transform: translateX(18px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }

        @keyframes slideInLeft {
            from {
                opacity: 0;
                transform: translateX(-14px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }

        @keyframes float {
            0%, 100% {
                transform: translateY(0);
            }
            50% {
                transform: translateY(-8px);
            }
        }

        @keyframes spin {
            from {
                transform: rotate(0deg);
            }
            to {
                transform: rotate(360deg);
            }
        }

        @keyframes shimmer {
            0% {
                transform: translateX(-100%);
            }
            100% {
                transform: translateX(100%);
            }
        }

        @keyframes pulseDot {
            0%, 100% {
                opacity: 0.45;
                transform: scale(0.85);
            }
            50% {
                opacity: 1;
                transform: scale(1.15);
            }
        }

    </style>
    """

    st.markdown(css, unsafe_allow_html=True)
