import base64
import html
import inspect
import io
import json
import mimetypes
import os
import re
import uuid
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from langchain_core.messages import AIMessage, HumanMessage

from main import chatbot

st.set_page_config(
    page_title="AI Chatbot",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded",
)

DOC_EXTS = {"pdf", "docx", "txt", "csv", "md"}
IMAGE_EXTS = {"png", "jpg", "jpeg", "webp"}
ACCEPTED_FILE_TYPES = ["pdf", "docx", "txt", "csv", "md", "png", "jpg", "jpeg", "webp"]

DEFAULT_FILE_PROMPT = "Analyze the attached file(s)."
ROUTER_NODE_NAMES = {"router", "route", "classifier", "intent_router", "decide_route"}
ROUTE_TOKENS = {"normal", "text_to_text", "text_to_image", "web_search", "deep_research"}

MAX_CHARS_PER_FILE = 40_000
MAX_TOTAL_DOC_CHARS = 80_000

FILE_ICONS = {
    "pdf": "📕",
    "docx": "📘",
    "doc": "📘",
    "xlsx": "📗",
    "xls": "📗",
    "csv": "📊",
    "txt": "📄",
    "md": "📝",
    "zip": "🗜️",
}

STAGES = {
    "deep_research": ("stage-research", "🔬 Deep Research — Analyzing multiple sources..."),
    "text_to_image": ("stage-image", "🎨 FLUX.1 — Generating image..."),
    "web_search": ("stage-web", "🌐 Web Search — Gathering live results..."),
    "text_to_text": ("stage-think", "⚡ Thinking..."),
}

DOWNLOAD_IGNORE_SUPPORTED = "on_click" in inspect.signature(st.download_button).parameters

VOICE_MIC_HTML = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
:root { color-scheme: normal; }
html, body {
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
    background: transparent !important;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    color: #F8FAFC;
}

#mini {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}
body.open #mini { display: none; }

#micBtn {
    width: 34px; height: 34px; border-radius: 50%; padding: 0;
    display: flex; align-items: center; justify-content: center;
    background: transparent;
    border: 1px solid transparent;
    color: #38BDF8; cursor: pointer;
    transition: background 0.18s ease, color 0.18s ease, transform 0.18s ease;
}
#micBtn:hover:not(:disabled) {
    background: rgba(56, 189, 248, 0.16);
    color: #FFFFFF;
    transform: scale(1.06);
}
#micBtn:disabled { opacity: 0.35; cursor: not-allowed; }

#overlay {
    position: fixed;
    inset: 0;
    display: none;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 50% 45%, rgba(15, 23, 42, 0.42) 0%, rgba(3, 5, 9, 0.64) 100%);
    backdrop-filter: blur(6px);
    -webkit-backdrop-filter: blur(6px);
    opacity: 0;
    transition: opacity 0.2s ease-out;
}
body.open #overlay {
    display: flex;
    opacity: 1;
}

.close-top {
    position: fixed;
    top: 24px;
    right: 28px;
    width: 40px;
    height: 40px;
    border-radius: 50%;
    background: rgba(15, 23, 42, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.18);
    color: #CBD5E1;
    font-size: 1.15rem;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: background 0.18s ease, border-color 0.18s ease, color 0.18s ease;
}
.close-top:hover {
    background: rgba(248, 113, 113, 0.22);
    border-color: rgba(248, 113, 113, 0.5);
    color: #FFFFFF;
}

.stage {
    position: relative; width: 320px; height: 320px;
    display: flex; align-items: center; justify-content: center;
    will-change: transform;
}

#particleCanvas {
    position: absolute;
    inset: 0;
    width: 320px;
    height: 320px;
    pointer-events: none;
    z-index: 1;
}

.ring, .wave {
    position: absolute; inset: 0; margin: auto; border-radius: 50%; pointer-events: none;
    will-change: transform, opacity;
}
.ring { border: 1px solid rgba(56, 189, 248, 0.24); z-index: 1; }
.r1 { width: 164px; height: 164px; }
.r2 { width: 218px; height: 218px; border-color: rgba(139, 92, 246, 0.2); }
.r3 { width: 274px; height: 274px; border-color: rgba(244, 196, 107, 0.14); }

.wave { width: 126px; height: 126px; border: 2px solid rgba(56, 189, 248, 0.7); opacity: 0; z-index: 1; }
.stage.speaking .wave { animation: ripple 1.5s cubic-bezier(0.16, 1, 0.3, 1) infinite; }
.w2 { border-color: rgba(139, 92, 246, 0.7); }
.w3 { border-color: rgba(244, 196, 107, 0.6); }
.stage.speaking .w2 { animation-delay: 0.45s; }
.stage.speaking .w3 { animation-delay: 0.9s; }

.orb {
    position: relative; z-index: 2; width: 126px; height: 126px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    cursor: pointer;
    background: radial-gradient(circle at 35% 30%, rgba(15, 23, 42, 0.9) 0%, rgba(30, 27, 75, 0.94) 65%, rgba(13, 19, 33, 0.96) 100%);
    border: 2px solid rgba(56, 189, 248, 0.65);
    box-shadow: 0 0 34px rgba(56, 189, 248, 0.4), 0 0 70px rgba(139, 92, 246, 0.25), inset 0 0 20px rgba(56, 189, 248, 0.28);
    will-change: transform;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
    overflow: hidden;
}
.stage.speaking .orb {
    border-color: rgba(56, 189, 248, 0.95);
    box-shadow: 0 0 52px rgba(56, 189, 248, 0.72), 0 0 105px rgba(139, 92, 246, 0.42), inset 0 0 24px rgba(56, 189, 248, 0.42);
}
.stage.pausing .orb {
    border-color: rgba(244, 196, 107, 0.85);
    box-shadow: 0 0 42px rgba(244, 196, 107, 0.45), 0 0 80px rgba(139, 92, 246, 0.3);
}

.eq-bars {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 3.5px;
    height: 60px;
    padding: 0 14px;
}
.eq-bar {
    width: 3.5px;
    height: 54px;
    border-radius: 999px;
    background: linear-gradient(180deg, #38BDF8 0%, #8B5CF6 65%, #F4C46B 100%);
    transform: scaleY(0.1);
    transform-origin: center;
    will-change: transform;
}

#status {
    margin-top: 8px;
    font-size: 1rem;
    font-weight: 500;
    color: #CBD5E1;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.65);
    transition: color 0.2s ease;
}
#status.live { color: #38BDF8; }
#status.pausing { color: #F4C46B; }

#livePreview {
    margin-top: 8px;
    min-height: 24px;
    max-width: 560px;
    text-align: center;
    font-size: 0.98rem;
    color: #F8FAFC;
    font-style: italic;
    padding: 0 14px;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.75);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
#error {
    min-height: 18px;
    margin-top: 6px;
    max-width: 400px;
    text-align: center;
    font-size: 0.84rem;
    color: #F87171;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.75);
}

@keyframes ripple {
    from { transform: scale3d(1, 1, 1); opacity: 0.62; }
    to { transform: scale3d(var(--amp, 2), var(--amp, 2), 1); opacity: 0; }
}
</style>
</head>
<body>

<div id="mini">
    <button id="micBtn" type="button" title="Speak with voice" aria-label="Speak with voice">
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="9" y="2" width="6" height="12" rx="3"></rect>
            <path d="M5 11a7 7 0 0 0 14 0"></path>
            <line x1="12" y1="18" x2="12" y2="22"></line>
        </svg>
    </button>
</div>

<div id="overlay" role="dialog" aria-label="Voice input">
    <button id="topCloseBtn" class="close-top" type="button" title="Close">✕</button>

    <div class="stage" id="stage">
        <canvas id="particleCanvas" width="320" height="320"></canvas>
        <span class="ring r3"></span><span class="ring r2"></span><span class="ring r1"></span>
        <span class="wave w1"></span><span class="wave w2"></span><span class="wave w3"></span>
        <div class="orb" id="orbEl" title="Tap orb to send">
            <div class="eq-bars" id="eqBars">
                <span class="eq-bar"></span><span class="eq-bar"></span><span class="eq-bar"></span>
                <span class="eq-bar"></span><span class="eq-bar"></span><span class="eq-bar"></span>
                <span class="eq-bar"></span><span class="eq-bar"></span><span class="eq-bar"></span>
                <span class="eq-bar"></span><span class="eq-bar"></span><span class="eq-bar"></span>
                <span class="eq-bar"></span><span class="eq-bar"></span><span class="eq-bar"></span>
            </div>
        </div>
    </div>

    <div id="status">Listening…</div>
    <div id="livePreview"></div>
    <div id="error"></div>
</div>

<script>
(function () {
    "use strict";
    var SIZE = 34;
    var IDLE_TIMEOUT_MS = 60000;
    var MAX_SECONDS = 120;
    var CALIB_MS = 350;
    var MIN_THRESHOLD = 0.018;
    var NOISE_MULT = 2.5;
    var HANGOVER_MS = 260;

    var BASE_END_SILENCE_MS = 1250;
    var EXTENDED_END_SILENCE_MS = 1950;
    var CLAUSE_PAUSE_MS = 550;
    var TRAILING_CONNECTORS = /\b(and|or|but|so|because|if|when|that|which|who|to|for|with|in|on|at|the|a|an|my|your|is|are|was|were)$/i;
    var QUESTION_STARTERS = /^(what|when|where|who|whom|whose|why|how|is|are|am|was|were|do|does|did|can|could|will|would|shall|should|have|has|had)\b/i;

    var frame = window.frameElement, args = {}, state = "idle";
    var micBtn = document.getElementById("micBtn");
    var stageEl = document.getElementById("stage"), orbEl = document.getElementById("orbEl");
    var eqBars = Array.from(document.querySelectorAll(".eq-bar"));
    var canvas = document.getElementById("particleCanvas"), ctx = canvas.getContext("2d");
    var statusEl = document.getElementById("status");
    var livePreviewEl = document.getElementById("livePreview");
    var errorEl = document.getElementById("error");
    var topCloseBtn = document.getElementById("topCloseBtn");

    var stream = null, audioCtx = null, analyser = null, recognition = null;
    var buf = null, freqBuf = null, raf = null, startTs = 0, calib = [], floor = 0;
    var lastVoice = 0, hasSpoken = false, speaking = false;
    var committedChunks = [], interimTranscript = "", lastFinalTime = 0;
    var smoothOrbScale = 1, smoothBars = new Float32Array(eqBars.length);
    var particles = [];
    var PARTICLE_COLORS = ["#38BDF8", "#8B5CF6", "#C084FC", "#F4C46B"];

    var spriteCache = {};
    PARTICLE_COLORS.forEach(function (color) {
        var off = document.createElement("canvas");
        off.width = 24;
        off.height = 24;
        var octx = off.getContext("2d");
        var grad = octx.createRadialGradient(12, 12, 0, 12, 12, 11);
        grad.addColorStop(0, "#FFFFFF");
        grad.addColorStop(0.35, color);
        grad.addColorStop(1, "rgba(0,0,0,0)");
        octx.fillStyle = grad;
        octx.beginPath();
        octx.arc(12, 12, 11, 0, Math.PI * 2);
        octx.fill();
        spriteCache[color] = off;
    });

    function post(type, data) {
        window.parent.postMessage(Object.assign({ isStreamlitMessage: true, type: type }, data || {}), "*");
    }
    function setValue(value) {
        post("streamlit:setComponentValue", { value: value, dataType: "json" });
    }

    window.addEventListener("message", function (event) {
        var data = event.data || {};
        if (data.type === "streamlit:render") {
            args = data.args || {};
            micBtn.disabled = !!args.disabled;
            applyLayout();
        }
    });
    post("streamlit:componentReady", { apiVersion: 1 });
    post("streamlit:setFrameHeight", { height: SIZE });

    function setStyle(el, map) {
        for (var k in map) { el.style.setProperty(k, map[k], "important"); }
    }

    function getAbsoluteTop(el, container) {
        var top = 0;
        var cur = el;
        while (cur && cur !== container) {
            top += cur.offsetTop;
            cur = cur.offsetParent;
        }
        return top;
    }

    function enhanceChatUI(mainEl) {
        var wrappers = mainEl.querySelectorAll(".user-prompt-wrap");
        wrappers.forEach(function (wrap) {
            var textEl = wrap.querySelector(".user-prompt-text");
            if (!textEl) return;

            var btn = wrap.querySelector(".user-expand-btn");
            if (!btn) {
                btn = document.createElement("button");
                btn.type = "button";
                btn.className = "user-expand-btn";
                btn.title = "Show more";
                btn.setAttribute("aria-label", "Expand or collapse message");
                btn.innerHTML = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"></polyline></svg>';
                btn.addEventListener("click", function (e) {
                    e.stopPropagation();
                    var expanded = wrap.classList.toggle("expanded");
                    btn.title = expanded ? "Show less" : "Show more";
                });
                wrap.appendChild(btn);
            }

            var isOverflowing = textEl.scrollHeight > 74;
            wrap.classList.toggle("has-overflow", isOverflowing);
            if (!isOverflowing) {
                wrap.classList.remove("expanded");
            }
        });
    }

    function ensureGeminiScrollSystem() {
        var pdoc = window.parent.document;
        var mainEl = pdoc.querySelector('[data-testid="stMain"]');
        var appContainer = pdoc.querySelector('[data-testid="stAppViewContainer"]') || pdoc.body;
        if (!mainEl || !appContainer) return;

        enhanceChatUI(mainEl);

        // Mount veil on stAppViewContainer so z-index sits ABOVE scrolling chat content & BELOW search bar
        var veil = pdoc.getElementById("gemini-scroll-fade-veil");
        if (!veil) {
            veil = pdoc.createElement("div");
            veil.id = "gemini-scroll-fade-veil";
            appContainer.appendChild(veil);
        }

        // Floating scroll-to-bottom button
        var scrollBtn = pdoc.getElementById("gemini-scroll-down-btn");
        if (!scrollBtn) {
            scrollBtn = pdoc.createElement("button");
            scrollBtn.id = "gemini-scroll-down-btn";
            scrollBtn.type = "button";
            scrollBtn.title = "Scroll to bottom";
            scrollBtn.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><polyline points="19 12 12 19 5 12"></polyline></svg>';
            scrollBtn.addEventListener("click", function () {
                mainEl.dataset.geminiLockState = "unlocked";
                mainEl.scrollTo({ top: mainEl.scrollHeight, behavior: "smooth" });
            });
            appContainer.appendChild(scrollBtn);
        }

        // Google Gemini Turn-Anchor Scrolling (works on Query 1, 2, 3...)
        var userMsgs = Array.from(mainEl.querySelectorAll('[data-testid="stChatMessage"]')).filter(function (el) {
            return !!el.querySelector('[data-testid="stChatMessageAvatarUser"]');
        });
        var currentCount = userMsgs.length;
        var prevCount = parseInt(mainEl.dataset.userMsgCount || "0", 10);

        if (currentCount > prevCount) {
            mainEl.dataset.userMsgCount = String(currentCount);
            var latestUserMsg = userMsgs[currentCount - 1];
            if (latestUserMsg) {
                var targetTop = Math.max(0, getAbsoluteTop(latestUserMsg, mainEl) - 24);
                mainEl.dataset.geminiLockState = "locked";
                mainEl.dataset.geminiAnchorTop = String(targetTop);
                mainEl.scrollTo({ top: targetTop, behavior: "smooth" });
            }
        } else if (currentCount < prevCount) {
            mainEl.dataset.userMsgCount = String(currentCount);
            mainEl.dataset.geminiLockState = "unlocked";
        }

        if (!mainEl.dataset.geminiScrollBound) {
            mainEl.dataset.geminiScrollBound = "1";

            var releaseAnchorLock = function () {
                if (mainEl.dataset.geminiLockState === "locked") {
                    mainEl.dataset.geminiLockState = "unlocked";
                }
            };
            mainEl.addEventListener("wheel", releaseAnchorLock, { passive: true });
            mainEl.addEventListener("touchstart", releaseAnchorLock, { passive: true });
            mainEl.addEventListener("pointerdown", function (e) {
                if (e.clientX >= mainEl.getBoundingClientRect().right - 24) {
                    releaseAnchorLock();
                }
            }, { passive: true });
            window.parent.addEventListener("keydown", function (e) {
                if (["ArrowDown", "ArrowUp", "PageDown", "PageUp", "Space", "End", "Home"].indexOf(e.code) !== -1) {
                    releaseAnchorLock();
                }
            }, { passive: true });

            var enforceQuestionAnchor = function () {
                if (mainEl.dataset.geminiLockState === "locked") {
                    var anchor = parseFloat(mainEl.dataset.geminiAnchorTop || "0");
                    if (Math.abs(mainEl.scrollTop - anchor) > 8) {
                        mainEl.scrollTop = anchor;
                    }
                }
                var distFromBottom = mainEl.scrollHeight - mainEl.scrollTop - mainEl.clientHeight;
                var showBtn = distFromBottom > 110;
                scrollBtn.style.opacity = showBtn ? "1" : "0";
                scrollBtn.style.pointerEvents = showBtn ? "auto" : "none";
                scrollBtn.style.transform = showBtn ? "translateX(-50%) translateY(0px)" : "translateX(-50%) translateY(8px)";
            };

            mainEl.addEventListener("scroll", enforceQuestionAnchor, { passive: true });
            var obs = new MutationObserver(function () {
                enhanceChatUI(mainEl);
                requestAnimationFrame(enforceQuestionAnchor);
            });
            obs.observe(mainEl, { childList: true, subtree: true, characterData: true });
            enforceQuestionAnchor();
        }
    }

    function applyLayout() {
        ensureGeminiScrollSystem();
        if (!frame) return;
        var box = frame.closest('[data-testid="stCustomComponentV1"]') ||
                  frame.closest('[data-testid="stElementContainer"]') ||
                  frame.parentElement;

        if (box) {
            setStyle(box, {
                position: "fixed",
                top: "0px",
                left: "0px",
                width: "0px",
                height: "0px",
                margin: "0px",
                padding: "0px",
                overflow: "visible",
                contain: "none",
                transform: "none",
                "z-index": "999999",
                "pointer-events": "none"
            });
        }

        setStyle(frame, {
            "color-scheme": "normal",
            border: "0",
            background: "transparent",
            "background-color": "transparent"
        });

        if (document.body.classList.contains("open")) {
            setStyle(frame, {
                position: "fixed",
                top: "0px",
                left: "0px",
                width: "100vw",
                height: "100vh",
                "z-index": "2147483000",
                "pointer-events": "auto",
                visibility: "visible",
                opacity: "1"
            });
            return;
        }

        var pdoc = window.parent.document;
        var activeInputs = Array.from(pdoc.querySelectorAll('[data-testid="stChatInput"]')).filter(function (el) {
            var bottom = el.closest('[data-testid="stBottom"]');
            return !bottom || bottom.getAttribute("data-stale") !== "true";
        });
        var inputEl = activeInputs[0] || pdoc.querySelector('[data-testid="stChatInput"]');
        if (!inputEl) {
            setStyle(frame, { position: "fixed", width: "1px", height: "1px", visibility: "hidden" });
            return;
        }

        var sendEl = inputEl.querySelector('[data-testid="stChatInputSubmitButton"]') ||
                     inputEl.querySelector('button[kind="primary"]') ||
                     Array.from(inputEl.querySelectorAll("button")).pop();

        var inputRect = inputEl.getBoundingClientRect();
        var top, left;
        if (sendEl) {
            var sr = sendEl.getBoundingClientRect();
            top = sr.top + (sr.height / 2) - (SIZE / 2);
            left = sr.left - SIZE - 6;
        } else {
            top = inputRect.top + (inputRect.height / 2) - (SIZE / 2);
            left = inputRect.right - SIZE * 2 - 14;
        }

        setStyle(frame, {
            position: "fixed",
            top: Math.round(top) + "px",
            left: Math.round(left) + "px",
            width: SIZE + "px",
            height: SIZE + "px",
            "z-index": "999999",
            "pointer-events": "auto",
            visibility: "visible",
            opacity: "1"
        });
    }
    setInterval(applyLayout, 60);
    window.parent.addEventListener("resize", applyLayout);

    function formatPhrase(raw, isNewSentence) {
        var t = raw.trim().replace(/\s+/g, " ");
        if (!t) return "";
        if (isNewSentence) {
            t = t.charAt(0).toUpperCase() + t.slice(1);
        }
        return t;
    }

    function finalizePunctuation(text) {
        var clean = text.trim().replace(/\s+/g, " ");
        if (!clean) return "";
        clean = clean.charAt(0).toUpperCase() + clean.slice(1);
        if (!/[.?!]$/.test(clean)) {
            clean += QUESTION_STARTERS.test(clean) ? "?" : ".";
        }
        return clean;
    }

    function buildFullTranscript() {
        var joined = committedChunks.join(" ").trim();
        if (interimTranscript.trim()) {
            var needsCap = committedChunks.length === 0 || /[.?!]$/.test(joined);
            var formattedInterim = formatPhrase(interimTranscript, needsCap);
            joined = joined ? (joined + " " + formattedInterim) : formattedInterim;
        }
        return joined;
    }

    function resetVisualizer() {
        particles = [];
        smoothOrbScale = 1;
        smoothBars.fill(0.1);
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        orbEl.style.transform = "scale3d(1, 1, 1)";
        eqBars.forEach(function (bar) { bar.style.transform = "scaleY(0.1)"; });
    }

    function spawnParticles(intensity) {
        if (particles.length > 55) return;
        var count = Math.min(3, Math.max(1, Math.floor(intensity * 3)));
        var cx = canvas.width / 2, cy = canvas.height / 2, orbRadius = 63;
        for (var i = 0; i < count; i++) {
            var angle = Math.random() * Math.PI * 2;
            var speed = 1.0 + Math.random() * (1.6 + intensity * 1.4);
            particles.push({
                x: cx + Math.cos(angle) * orbRadius,
                y: cy + Math.sin(angle) * orbRadius,
                vx: Math.cos(angle) * speed,
                vy: Math.sin(angle) * speed,
                size: 8 + Math.random() * 8,
                alpha: 0.92,
                decay: 0.016 + Math.random() * 0.01,
                color: PARTICLE_COLORS[(Math.random() * PARTICLE_COLORS.length) | 0]
            });
        }
    }

    function updateAndDrawParticles() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        for (var i = particles.length - 1; i >= 0; i--) {
            var p = particles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.alpha -= p.decay;
            if (p.alpha <= 0) {
                particles.splice(i, 1);
                continue;
            }
            ctx.globalAlpha = p.alpha;
            var half = p.size * 0.5;
            ctx.drawImage(spriteCache[p.color], p.x - half, p.y - half, p.size, p.size);
        }
        ctx.globalAlpha = 1;
    }

    function updateEqualizer(isSpeaking, rms, now) {
        var targetOrb = isSpeaking ? (1 + Math.min(1, rms / 0.14) * 0.065) : 1;
        smoothOrbScale += (targetOrb - smoothOrbScale) * 0.25;
        orbEl.style.transform = "scale3d(" + smoothOrbScale.toFixed(3) + "," + smoothOrbScale.toFixed(3) + ",1)";

        if (isSpeaking && freqBuf) {
            analyser.getByteFrequencyData(freqBuf);
        }
        var mid = (eqBars.length - 1) * 0.5;
        for (var i = 0; i < eqBars.length; i++) {
            var targetScale;
            if (!isSpeaking || !freqBuf) {
                targetScale = 0.09 + Math.sin(now * 0.0035 + i * 0.55) * 0.025;
            } else {
                var distFromCenter = Math.abs(i - mid);
                var bin = Math.min(freqBuf.length - 1, 2 + Math.round(distFromCenter * 3));
                var val = freqBuf[bin] / 255;
                var centerWeight = 1 - (distFromCenter / (mid + 1)) * 0.45;
                targetScale = Math.min(1, Math.max(0.1, 0.1 + Math.pow(val, 1.15) * 0.9 * centerWeight));
            }
            smoothBars[i] += (targetScale - smoothBars[i]) * 0.32;
            eqBars[i].style.transform = "scaleY(" + smoothBars[i].toFixed(3) + ")";
        }
    }

    function resetUI() {
        stageEl.classList.remove("speaking", "pausing");
        statusEl.textContent = "Listening…";
        statusEl.classList.remove("live", "pausing");
        livePreviewEl.textContent = "";
        errorEl.textContent = "";
        resetVisualizer();
    }

    function closeOverlay() {
        stopStream();
        committedChunks = [];
        interimTranscript = "";
        document.body.classList.remove("open");
        state = "idle";
        resetUI();
        applyLayout();
    }

    function friendly(e) {
        if (e && e.name === "NotAllowedError") return "Microphone permission denied. Allow access in your browser.";
        if (e && e.name === "NotFoundError") return "No microphone found on this device.";
        return (e && e.message) ? e.message : "Could not access microphone.";
    }

    function stopStream() {
        if (raf) { cancelAnimationFrame(raf); raf = null; }
        if (recognition) {
            try { recognition.onend = null; recognition.stop(); } catch (e) {}
            recognition = null;
        }
        if (stream) { stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; }
        if (audioCtx) { try { audioCtx.close(); } catch (e) {} audioCtx = null; }
        analyser = null;
    }

    function getTargetSilenceMs() {
        var currentText = buildFullTranscript();
        if (!currentText) return BASE_END_SILENCE_MS;
        return TRAILING_CONNECTORS.test(currentText) ? EXTENDED_END_SILENCE_MS : BASE_END_SILENCE_MS;
    }

    function tick() {
        if (state !== "recording" || !analyser) return;
        analyser.getFloatTimeDomainData(buf);
        var sum = 0;
        for (var i = 0; i < buf.length; i++) sum += buf[i] * buf[i];
        var rms = Math.sqrt(sum / buf.length);
        var now = performance.now(), elapsed = now - startTs;

        if (elapsed < CALIB_MS) {
            calib.push(rms);
            floor = Math.min(0.03, calib.reduce(function (a, b) { return a + b; }, 0) / calib.length);
        }
        var threshold = Math.max(MIN_THRESHOLD, floor * NOISE_MULT);
        var activelyVoiced = elapsed >= CALIB_MS && rms > threshold;

        if (activelyVoiced) {
            lastVoice = now;
            hasSpoken = true;
        }

        var currentTranscript = buildFullTranscript();
        if (!hasSpoken && !currentTranscript && elapsed >= IDLE_TIMEOUT_MS) {
            closeOverlay();
            return;
        }

        var isSpeaking = elapsed >= CALIB_MS && (now - lastVoice) < HANGOVER_MS;
        if (isSpeaking) {
            var intensity = Math.min(1, rms / 0.15);
            stageEl.style.setProperty("--amp", (1.6 + intensity * 1.1).toFixed(2));
            if (activelyVoiced) spawnParticles(intensity);
        }

        updateEqualizer(isSpeaking, rms, now);
        updateAndDrawParticles();

        if (hasSpoken && currentTranscript && !isSpeaking) {
            var silenceDuration = now - lastVoice;
            var targetSilence = getTargetSilenceMs();

            stageEl.classList.remove("speaking");
            stageEl.classList.add("pausing");
            statusEl.classList.remove("live");
            statusEl.classList.add("pausing");
            statusEl.textContent = "Processing…";

            if (silenceDuration >= targetSilence) {
                finish();
                return;
            }
        } else if (isSpeaking !== speaking || stageEl.classList.contains("pausing")) {
            speaking = isSpeaking;
            stageEl.classList.remove("pausing");
            stageEl.classList.toggle("speaking", speaking);
            statusEl.classList.remove("pausing");
            statusEl.classList.toggle("live", speaking);
            statusEl.textContent = speaking ? "Listening to you…" : "Listening…";
        }

        if (Math.floor(elapsed / 1000) >= MAX_SECONDS) {
            finish();
            return;
        }
        raf = requestAnimationFrame(tick);
    }

    async function startRecording() {
        if (args.disabled) return;
        resetUI();
        document.body.classList.add("open");
        applyLayout();

        var SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRec) {
            errorEl.textContent = "Speech recognition is not supported in this browser. Use Chrome or Edge.";
            setTimeout(closeOverlay, 2500);
            return;
        }

        state = "starting";
        statusEl.textContent = "Starting mic…";

        try {
            if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                throw new Error("Microphone access requires HTTPS or localhost.");
            }
            stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
        } catch (e) {
            errorEl.textContent = friendly(e);
            setTimeout(closeOverlay, 2500);
            return;
        }
        if (state !== "starting") { stopStream(); return; }

        var AudioCtx = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AudioCtx();
        var source = audioCtx.createMediaStreamSource(stream);
        analyser = audioCtx.createAnalyser();
        analyser.fftSize = 512;
        analyser.smoothingTimeConstant = 0.72;
        source.connect(analyser);
        buf = new Float32Array(analyser.fftSize);
        freqBuf = new Uint8Array(analyser.frequencyBinCount);

        committedChunks = [];
        interimTranscript = "";
        lastFinalTime = performance.now();

        recognition = new SpeechRec();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = "en-US";

        recognition.onresult = function (event) {
            var now = performance.now();
            lastVoice = now;
            hasSpoken = true;
            interimTranscript = "";

            for (var i = event.resultIndex; i < event.results.length; ++i) {
                var piece = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    var gap = now - lastFinalTime;
                    var isFirst = committedChunks.length === 0;
                    var prevText = committedChunks.join(" ");
                    var endsWithPunct = /[.?!]$/.test(prevText);

                    if (!isFirst && !endsWithPunct) {
                        if (gap > CLAUSE_PAUSE_MS && !TRAILING_CONNECTORS.test(prevText)) {
                            var lastIdx = committedChunks.length - 1;
                            committedChunks[lastIdx] += QUESTION_STARTERS.test(committedChunks[lastIdx]) ? "?" : ".";
                            endsWithPunct = true;
                        } else if (gap > 320) {
                            committedChunks[committedChunks.length - 1] += ",";
                        }
                    }

                    var formatted = formatPhrase(piece, isFirst || endsWithPunct);
                    if (formatted) {
                        committedChunks.push(formatted);
                        lastFinalTime = now;
                    }
                } else {
                    interimTranscript += piece;
                }
            }

            var combined = buildFullTranscript();
            livePreviewEl.textContent = combined ? "“" + combined + "”" : "";
        };

        recognition.onerror = function (event) {
            if (event.error !== "no-speech" && event.error !== "aborted") {
                errorEl.textContent = "Speech error: " + event.error;
            }
        };

        recognition.onend = function () {
            if (state === "recording" && recognition) {
                try { recognition.start(); } catch (e) {}
            }
        };

        try { recognition.start(); } catch (e) {}

        calib = []; floor = 0; lastVoice = 0; hasSpoken = false; speaking = false;
        startTs = performance.now();
        state = "recording";
        statusEl.textContent = "Listening…";
        raf = requestAnimationFrame(tick);
    }

    function finish() {
        if (state !== "recording") return;
        var rawText = buildFullTranscript();
        var text = finalizePunctuation(rawText);
        if (text) {
            setValue({ id: Date.now() + "-" + Math.random().toString(36).slice(2), text: text });
        }
        closeOverlay();
    }

    micBtn.addEventListener("click", startRecording);
    orbEl.addEventListener("click", function () {
        if (state === "recording") finish();
    });
    topCloseBtn.addEventListener("click", closeOverlay);
    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && document.body.classList.contains("open")) closeOverlay();
    });
})();
</script>
</body>
</html>
"""

COMPONENT_DIR = Path(__file__).resolve().parent / "voice_mic_component"


def declare_voice_component():
    COMPONENT_DIR.mkdir(exist_ok=True)
    target = COMPONENT_DIR / "index.html"
    if not target.exists() or target.read_text(encoding="utf-8") != VOICE_MIC_HTML:
        target.write_text(VOICE_MIC_HTML, encoding="utf-8")
    return components.declare_component("voice_mic", path=str(COMPONENT_DIR))


voice_mic = declare_voice_component()


def inject_custom_css():
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,400&family=JetBrains+Mono:wght@400;500;600&display=swap');

        :root {
            --bg-base: #030509;
            --bg-surface: rgba(10, 15, 26, 0.78);
            --bg-card-user: linear-gradient(135deg, #2563EB 0%, #1D4ED8 100%);
            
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

        html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
            background-color: var(--bg-base) !important;
            color: var(--text-primary);
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
            background-image: 
                radial-gradient(circle at 50% -10%, rgba(56, 189, 248, 0.12) 0%, transparent 60%),
                radial-gradient(circle at 85% 40%, rgba(139, 92, 246, 0.08) 0%, transparent 50%),
                radial-gradient(circle at 15% 75%, rgba(217, 70, 239, 0.05) 0%, transparent 45%),
                linear-gradient(rgba(255, 255, 255, 0.015) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.015) 1px, transparent 1px);
            background-size: 100% 100%, 100% 100%, 100% 100%, 40px 40px, 40px 40px;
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
            padding-bottom: 6.2rem !important;
        }

        /* Gemini Turn-Anchor Room: Allows any new question (Query 1, 2, 3...) to scroll cleanly to the top */
        [data-testid="stMain"]:not(:has(.empty-container)) .block-container::after {
            content: "";
            display: block;
            height: calc(100vh - 260px);
            pointer-events: none;
        }

        /* Progressive bottom scroll blur & fade veil: slowly blurs & fades content behind and below the search bar */
        #gemini-scroll-fade-veil {
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            height: 155px;
            pointer-events: none;
            z-index: 105;
            background: linear-gradient(
                to bottom,
                rgba(3, 5, 9, 0) 0%,
                rgba(3, 5, 9, 0.25) 26%,
                rgba(3, 5, 9, 0.68) 52%,
                rgba(3, 5, 9, 0.94) 72%,
                rgba(3, 5, 9, 0.99) 100%
            );
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            mask-image: linear-gradient(to bottom, transparent 0%, rgba(0, 0, 0, 0.45) 30%, rgba(0, 0, 0, 0.92) 62%, #000000 76%);
            -webkit-mask-image: linear-gradient(to bottom, transparent 0%, rgba(0, 0, 0, 0.45) 30%, rgba(0, 0, 0, 0.92) 62%, #000000 76%);
            transition: opacity 0.35s ease, left 0.25s ease;
        }

        section[data-testid="stSidebar"][aria-expanded="true"] ~ div #gemini-scroll-fade-veil {
            left: 21rem;
        }

        [data-testid="stAppViewContainer"]:has(.empty-container) #gemini-scroll-fade-veil {
            opacity: 0 !important;
        }

        /* Floating scroll-to-bottom button */
        #gemini-scroll-down-btn {
            position: fixed;
            bottom: 98px;
            left: 50%;
            transform: translateX(-50%) translateY(8px);
            width: 34px;
            height: 34px;
            border-radius: 50%;
            background: rgba(15, 23, 42, 0.9);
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
            transition: opacity 0.22s ease, transform 0.22s ease, border-color 0.2s ease, background 0.2s ease;
        }
        #gemini-scroll-down-btn:hover {
            background: rgba(30, 41, 59, 0.96);
            border-color: rgba(56, 189, 248, 0.75);
            color: #FFFFFF;
        }
        section[data-testid="stSidebar"][aria-expanded="true"] ~ div #gemini-scroll-down-btn {
            left: calc(50% + 10.5rem);
        }

        /* Themed Code Blocks & Inline Code Pills inside AI Responses */
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) pre,
        div[data-testid="stCodeBlock"] pre {
            background: linear-gradient(180deg, rgba(10, 16, 30, 0.96) 0%, rgba(6, 10, 20, 0.98) 100%) !important;
            border: 1px solid rgba(56, 189, 248, 0.24) !important;
            border-top: 2px solid rgba(56, 189, 248, 0.55) !important;
            border-radius: 14px !important;
            padding: 16px 18px !important;
            margin: 12px 0 !important;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45), inset 0 0 20px rgba(56, 189, 248, 0.04) !important;
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.88rem !important;
            line-height: 1.65 !important;
            color: #E2E8F0 !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) pre code,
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
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) :not(pre) > code {
            background: rgba(56, 189, 248, 0.12) !important;
            color: #7DD3FC !important;
            border: 1px solid rgba(56, 189, 248, 0.28) !important;
            border-radius: 7px !important;
            padding: 2px 7px !important;
            font-family: 'JetBrains Mono', monospace !important;
            font-size: 0.86em !important;
            font-weight: 500 !important;
        }

        /* Sidebar Styling & Full-Width Theme Buttons */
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
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-violet));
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
            background: linear-gradient(90deg, #FFFFFF 0%, #38BDF8 50%, #C084FC 100%);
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

        section[data-testid="stSidebar"] .st-key-new_chat button {
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.22) 0%, rgba(139, 92, 246, 0.28) 100%) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(56, 189, 248, 0.5) !important;
            border-radius: 14px !important;
            padding: 11px 16px !important;
            font-size: 0.92rem !important;
            font-weight: 600 !important;
            letter-spacing: 0.01em !important;
            justify-content: flex-start !important;
            text-align: left !important;
            box-shadow: 0 4px 20px rgba(56, 189, 248, 0.16), inset 0 0 12px rgba(255, 255, 255, 0.05) !important;
            transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }
        section[data-testid="stSidebar"] .st-key-new_chat button:hover {
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.34) 0%, rgba(139, 92, 246, 0.4) 100%) !important;
            border-color: rgba(56, 189, 248, 0.85) !important;
            box-shadow: 0 6px 24px rgba(56, 189, 248, 0.28) !important;
            transform: translateY(-1px);
        }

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

        section[data-testid="stSidebar"] .st-key-login_dock {
            margin-top: auto !important;
            padding-top: 16px;
            border-top: 1px solid var(--border-subtle);
        }
        section[data-testid="stSidebar"] .st-key-login_dock button {
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.14), rgba(139, 92, 246, 0.2)) !important;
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

        /* Clean Centered Welcome Screen */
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
            background: radial-gradient(circle at 35% 35%, #38BDF8 0%, #8B5CF6 55%, #FF9933 95%);
            box-shadow: 0 0 50px rgba(56, 189, 248, 0.45), 0 0 20px rgba(255, 153, 51, 0.25), inset 0 0 20px rgba(255, 255, 255, 0.8);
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
            background: linear-gradient(110deg, #FFFFFF 0%, #38BDF8 40%, #C084FC 75%, #F4C46B 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .stChatMessage {
            background-color: transparent !important;
            padding: 10px 0px !important;
        }

        /* User Question Bubble: Right-Aligned Blue Pill + User Icon on Far Right */
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
            display: flex !important;
            flex-direction: row-reverse !important;
            justify-content: flex-start !important;
            align-items: flex-start !important;
            margin-left: auto !important;
            margin-right: 0 !important;
            width: fit-content !important;
            max-width: 74% !important;
            gap: 12px !important;
            animation: slideInRight 0.35s cubic-bezier(0.16, 1, 0.3, 1);
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageAvatarUser"] {
            width: 34px !important;
            height: 34px !important;
            min-width: 34px !important;
            border-radius: 9px !important;
            background: rgba(15, 23, 42, 0.85) !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            margin-top: 2px !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) > div:last-child {
            flex: 0 1 auto !important;
            width: fit-content !important;
            max-width: 100% !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) div[data-testid="stChatMessageContent"] {
            background: var(--bg-card-user) !important;
            border: 1px solid rgba(96, 165, 250, 0.35) !important;
            color: #FFFFFF !important;
            padding: 9px 16px !important;
            border-radius: 12px !important;
            box-shadow: 0 4px 16px rgba(37, 99, 235, 0.25) !important;
            width: fit-content !important;
            max-width: 100% !important;
        }

        .user-prompt-wrap {
            position: relative;
            width: 100%;
        }
        .user-prompt-text {
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif !important;
            font-size: 0.96rem !important;
            font-weight: 400 !important;
            line-height: 1.5 !important;
            color: #FFFFFF !important;
            white-space: pre-wrap !important;
            word-break: break-word !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        .user-prompt-wrap.has-overflow:not(.expanded) .user-prompt-text {
            max-height: calc(0.96rem * 1.5 * 3);
            overflow: hidden;
            padding-right: 32px !important;
            mask-image: linear-gradient(to bottom, #000000 58%, rgba(0, 0, 0, 0.15) 100%);
            -webkit-mask-image: linear-gradient(to bottom, #000000 58%, rgba(0, 0, 0, 0.15) 100%);
        }
        .user-prompt-wrap.has-overflow.expanded .user-prompt-text {
            padding-bottom: 24px !important;
        }
        .user-expand-btn {
            display: none;
            position: absolute;
            right: -4px;
            bottom: -2px;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(255, 255, 255, 0.25);
            color: #FFFFFF;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            padding: 0;
            transition: transform 0.2s ease, background 0.18s ease;
        }
        .user-prompt-wrap.has-overflow .user-expand-btn {
            display: flex;
        }
        .user-expand-btn:hover {
            background: rgba(15, 23, 42, 1);
        }
        .user-prompt-wrap.expanded .user-expand-btn svg {
            transform: rotate(180deg);
        }

        /* Assistant Response: Robot Avatar on Top-Left, Clean Borderless Text Below */
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            margin-right: auto !important;
            margin-left: 0 !important;
            width: 100% !important;
            max-width: 92% !important;
            gap: 10px !important;
            padding-top: 4px !important;
            padding-bottom: 16px !important;
            animation: slideInLeft 0.4s cubic-bezier(0.16, 1, 0.3, 1);
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) [data-testid="stChatMessageAvatarAssistant"] {
            width: 34px !important;
            height: 34px !important;
            min-width: 34px !important;
            border-radius: 9px !important;
            background: rgba(15, 23, 42, 0.85) !important;
            border: 1px solid rgba(255, 255, 255, 0.14) !important;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.35) !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) div[data-testid="stChatMessageContent"] {
            background: transparent !important;
            border: none !important;
            backdrop-filter: none !important;
            box-shadow: none !important;
            padding: 0px 4px 0px 28px !important;
            border-radius: 0px !important;
            font-size: 0.98rem !important;
            line-height: 1.72 !important;
            color: #E2E8F0 !important;
        }

        /* Clean Typographic Hierarchy inside AI Responses */
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h1,
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h2 {
            font-size: 1.22rem !important;
            font-weight: 700 !important;
            color: #FFFFFF !important;
            margin-top: 0.4rem !important;
            margin-bottom: 0.55rem !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) h3 {
            font-size: 1.1rem !important;
            font-weight: 600 !important;
            color: #38BDF8 !important;
            margin-top: 1.05rem !important;
            margin-bottom: 0.45rem !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) strong {
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) ul,
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) ol {
            padding-left: 1.35rem !important;
            margin-top: 0.35rem !important;
            margin-bottom: 0.65rem !important;
        }
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) li {
            margin-bottom: 0.32rem !important;
            color: #CBD5E1 !important;
        }

        div[data-testid="stBottom"],
        div[data-testid="stBottom"] > div,
        div[data-testid="stBottom"] > div > div,
        div[data-testid="stBottomBlockContainer"] {
            background: transparent !important;
            background-color: transparent !important;
            box-shadow: none !important;
            border: none !important;
            padding-top: 0px !important;
            padding-bottom: 0px !important;
            margin: 0px !important;
        }

        /* Active Chat: Exactly 1cm (38px) gap below the search bar */
        div[data-testid="stBottom"] {
            bottom: 38px !important;
            z-index: 110 !important;
            transition: bottom 0.42s cubic-bezier(0.16, 1, 0.3, 1) !important;
        }

        /* Default / New Chat: Centered below Welcome to Chatbot */
        [data-testid="stAppViewContainer"]:has(.empty-container) div[data-testid="stBottom"] {
            bottom: calc(50vh - 134px) !important;
        }

        div[data-testid="stBottom"][data-stale="true"],
        div[data-testid="stBottom"] ~ div[data-testid="stBottom"] {
            display: none !important;
        }

        /* Compact single-row Gemini pill bar that expands only for multi-line text */
        div[data-testid="stChatInput"] {
            max-width: 780px !important;
            width: 100% !important;
            margin: 0 auto !important;
            background: rgba(15, 20, 32, 0.94) !important;
            border: 1px solid rgba(56, 189, 248, 0.36) !important;
            border-radius: 28px !important;
            backdrop-filter: blur(24px) !important;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.65), 0 0 18px rgba(56, 189, 248, 0.14) !important;
            padding: 4px 10px !important;
            min-height: 48px !important;
            transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
        }
        div[data-testid="stChatInput"]:focus-within {
            border-color: rgba(56, 189, 248, 0.72) !important;
            box-shadow: 0 10px 36px rgba(0, 0, 0, 0.7), 0 0 22px rgba(56, 189, 248, 0.24) !important;
        }
        div[data-testid="stChatInput"] > div {
            display: flex !important;
            flex-direction: row !important;
            flex-wrap: nowrap !important;
            align-items: flex-end !important;
            background: transparent !important;
            border: none !important;
            gap: 4px !important;
            min-height: 40px !important;
        }
        div[data-testid="stChatInput"] > div:has([data-testid="stChatInputFileUploaderDropzone"] > div),
        div[data-testid="stChatInput"] > div:has([data-testid="stFileUploaderFile"]) {
            flex-wrap: wrap !important;
        }
        div[data-testid="stChatInput"] textarea {
            flex: 1 1 auto !important;
            min-height: 38px !important;
            height: 38px !important;
            max-height: 180px !important;
            padding: 8px 84px 8px 6px !important;
            margin: 0 !important;
            background: transparent !important;
            color: var(--text-primary) !important;
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 0.98rem !important;
            line-height: 1.4 !important;
            resize: none !important;
        }
        div[data-testid="stChatInput"] textarea::placeholder {
            color: var(--text-muted) !important;
        }
        div[data-testid="stChatInput"] button:not([data-testid="stChatInputSubmitButton"]) {
            width: 34px !important;
            height: 34px !important;
            margin-bottom: 2px !important;
            background: transparent !important;
            color: var(--accent-cyan) !important;
            border: none !important;
            border-radius: 50% !important;
            flex-shrink: 0 !important;
        }
        div[data-testid="stChatInput"] button:not([data-testid="stChatInputSubmitButton"]):hover {
            background: rgba(56, 189, 248, 0.14) !important;
            color: #FFFFFF !important;
        }
        div[data-testid="stChatInput"] button[data-testid="stChatInputSubmitButton"] {
            width: 34px !important;
            height: 34px !important;
            margin-bottom: 2px !important;
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-violet)) !important;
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

        .chip-row {
            display: flex;
            flex-wrap: wrap;
            justify-content: flex-end;
            gap: 8px;
            margin-bottom: 8px;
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
        div[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stImage"] {
            display: flex;
            justify-content: flex-end;
        }
        div[data-testid="stChatMessageContent"] [data-testid="stImage"] img {
            border-radius: 12px !important;
            border: 1px solid var(--border-highlight) !important;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.5) !important;
        }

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
            background: linear-gradient(110deg, transparent 30%, rgba(255, 255, 255, 0.14) 50%, transparent 70%);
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
        .stage-research { color: #C4B5FD; border-color: rgba(139, 92, 246, 0.45); background: rgba(139, 92, 246, 0.12); }
        .stage-image { color: var(--accent-gold); border-color: rgba(244, 196, 107, 0.45); background: rgba(244, 196, 107, 0.10); }
        .stage-web { color: var(--accent-cyan); border-color: rgba(56, 189, 248, 0.45); background: rgba(56, 189, 248, 0.10); }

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

        @keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes slideInRight { from { opacity: 0; transform: translateX(18px); } to { opacity: 1; transform: translateX(0); } }
        @keyframes slideInLeft { from { opacity: 0; transform: translateX(-14px); } to { opacity: 1; transform: translateX(0); } }
        @keyframes float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-8px); } }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        @keyframes shimmer { 0% { transform: translateX(-100%); } 100% { transform: translateX(100%); } }
        @keyframes pulseDot { 0%, 100% { opacity: 0.45; transform: scale(0.85); } 50% { opacity: 1; transform: scale(1.15); } }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


def generate_thread_id():
    return str(uuid.uuid4())


def activate_thread(thread_id):
    st.session_state["thread_id"] = thread_id
    st.session_state["message_history"] = st.session_state["thread_histories"].setdefault(thread_id, [])


def reset_chat():
    st.session_state["is_generating"] = False
    st.session_state["pending"] = None
    activate_thread(generate_thread_id())


def init_state():
    defaults = {
        "thread_histories": {},
        "chat_threads": [],
        "chat_titles": {},
        "is_generating": False,
        "pending": None,
        "last_voice_id": None,
        "user": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if "thread_id" not in st.session_state:
        st.session_state["thread_id"] = generate_thread_id()
    if "message_history" not in st.session_state:
        activate_thread(st.session_state["thread_id"])


def format_size(num_bytes):
    if num_bytes < 1024 * 1024:
        return f"{max(num_bytes / 1024, 0.1):.1f} KB"
    return f"{num_bytes / (1024 * 1024):.1f} MB"


def file_ext(name):
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def to_data_uri(data, mime):
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def decode_data_uri(src):
    if not isinstance(src, str):
        return None, None
    match = re.match(r"data:([\w/+.\-]+);base64,(.+)", src, re.DOTALL)
    if not match:
        return None, None
    try:
        return base64.b64decode(re.sub(r"\s+", "", match.group(2))), match.group(1)
    except Exception:
        return None, None


def extract_pdf(data):
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and int(reader.decrypt("")) == 0:
        raise ValueError("the PDF is password-protected")
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(f"--- Page {number} ---\n{text}")
    return "\n\n".join(pages)


def extract_docx(data):
    from docx import Document

    document = Document(io.BytesIO(data))
    return "\n".join(p.text.strip() for p in document.paragraphs if p.text.strip())


def extract_text(ext, data):
    if ext == "pdf":
        return extract_pdf(data)
    if ext == "docx":
        return extract_docx(data)
    return data.decode("utf-8-sig", errors="replace")


def process_uploads(files):
    attachments, doc_blocks, image_uris, warnings = [], [], [], []
    budget = MAX_TOTAL_DOC_CHARS

    for upload in files:
        name = upload.name
        ext = file_ext(name)
        data = upload.getvalue()
        size = len(data)

        if ext in IMAGE_EXTS:
            mime = upload.type if (upload.type or "").startswith("image/") else None
            mime = mime or mimetypes.guess_type(name)[0] or f"image/{'jpeg' if ext == 'jpg' else ext}"
            image_uris.append(to_data_uri(data, mime))
            attachments.append(
                {"name": name, "ext": ext, "size": size, "kind": "image", "mime": mime, "bytes": data}
            )
            continue

        if ext in DOC_EXTS:
            try:
                text = extract_text(ext, data).strip()
                if not text:
                    text = "(No extractable text was found in this file.)"
                    warnings.append(f"No readable text found in {name}.")
            except Exception as exc:
                text = f"(Text could not be extracted from this file: {exc})"
                warnings.append(f"Couldn't read {name}: {exc}")

            limit = min(MAX_CHARS_PER_FILE, max(budget, 0))
            if len(text) > limit:
                text = text[:limit].rstrip() + "\n...[truncated]"
                warnings.append(f"{name} was truncated to fit the context limit.")
            budget -= len(text)

            doc_blocks.append(f"[Attached File: {name}]\n{text}")
            attachments.append({"name": name, "ext": ext, "size": size, "kind": "doc", "mime": upload.type or ""})
            continue

        warnings.append(f"Skipped unsupported file: {name}")

    return attachments, doc_blocks, image_uris, warnings


def build_message_parts(prompt_text, doc_blocks, image_uris, attachments):
    full_text = prompt_text
    if doc_blocks:
        full_text += "\n\n" + "\n\n".join(doc_blocks)

    kwargs = {"attachments": [{"name": a["name"], "type": a["ext"], "size": a["size"]} for a in attachments]}
    if image_uris:
        kwargs["image_data_uris"] = image_uris
    return full_text, kwargs


def parse_submission(value):
    if isinstance(value, str):
        return value.strip(), []
    text = getattr(value, "text", None)
    files = getattr(value, "files", None)
    if isinstance(value, dict):
        text = value.get("text") if text is None else text
        files = value.get("files") if files is None else files
    return (text or "").strip(), list(files or [])


def clean_title(text):
    title = re.sub(r"[*_`$\[\]#>]", "", text.replace("\n", " ")).strip()
    return (title[:22] + "...") if len(title) > 22 else (title or "New Chat")


def normalize_generated_file(obj):
    if not isinstance(obj, dict):
        return None
    name = obj.get("name") or obj.get("file_name") or "generated-file"
    raw = obj.get("data") or obj.get("bytes")
    if raw is None:
        return None
    if isinstance(raw, (bytes, bytearray)):
        data = bytes(raw)
    elif isinstance(raw, str):
        decoded, _ = decode_data_uri(raw)
        data = decoded if decoded is not None else raw.encode("utf-8")
    else:
        return None
    mime = obj.get("mime") or mimetypes.guess_type(name)[0] or "application/octet-stream"
    return {"name": name, "mime": mime, "bytes": data}


def extract_generated_files(message):
    raw = message.additional_kwargs.get("generated_file") or message.additional_kwargs.get("generated_files")
    if raw is None:
        return []
    items = raw if isinstance(raw, (list, tuple)) else [raw]
    return [f for item in items if (f := normalize_generated_file(item))]


def is_router_token(text):
    return isinstance(text, str) and text.strip().lower() in ROUTE_TOKENS


def content_to_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(p if isinstance(p, str) else p.get("text", "") for p in content if isinstance(p, (str, dict)))
    return ""


def extract_image_src(message):
    data_uri = message.additional_kwargs.get("data_uri")
    if data_uri:
        return data_uri
    content = message.content
    if isinstance(content, str) and content.startswith("![Generated Image]"):
        match = re.match(r"!\[[^\]]*\]\(([^)\s]+)\)", content)
        if match:
            return match.group(1)
    return None


def stage_html(key):
    css_class, label = STAGES[key]
    return f'<div class="stage-pill {css_class}"><span class="stage-dot"></span><span>{html.escape(label)}</span></div>'


def stream_reply(human_message, config, stage_placeholder, text_placeholder):
    text_chunks = []
    image_src = None
    files = []
    stage = None

    def show_stage(key):
        nonlocal stage
        if key in STAGES and key != stage:
            stage = key
            stage_placeholder.markdown(stage_html(key), unsafe_allow_html=True)

    show_stage("text_to_text")

    for mode, payload in chatbot.stream(
        {"messages": [human_message]},
        config=config,
        stream_mode=["messages", "updates"],
    ):
        if mode == "updates" and isinstance(payload, dict):
            for node_name, update in payload.items():
                if str(node_name).lower() in ROUTER_NODE_NAMES and isinstance(update, dict):
                    route = str(update.get("route", "")).strip().lower()
                    if route in STAGES:
                        show_stage(route)
            continue

        if mode != "messages":
            continue

        chunk, metadata = payload
        inner = str(metadata.get("langgraph_node", "")).lower()
        if inner in ROUTER_NODE_NAMES:
            continue
        if inner in STAGES:
            show_stage(inner)

        if not isinstance(chunk, AIMessage):
            continue

        files.extend(extract_generated_files(chunk))
        src = extract_image_src(chunk)
        if src:
            image_src = src
            continue

        text = content_to_text(chunk.content)
        if not text or (not text_chunks and is_router_token(text)):
            continue

        if not text_chunks and stage == "text_to_text":
            stage_placeholder.empty()
            stage = None

        text_chunks.append(text)
        text_placeholder.markdown("".join(text_chunks) + "▌")

    full_text = "".join(text_chunks)
    if is_router_token(full_text):
        full_text = ""

    if not image_src and not files and not full_text.strip():
        state = chatbot.get_state(config)
        for message in reversed(state.values.get("messages", [])):
            if isinstance(message, HumanMessage):
                break
            if isinstance(message, AIMessage):
                files.extend(extract_generated_files(message))
                src = extract_image_src(message)
                if src:
                    image_src = src
                    break
                text = content_to_text(message.content)
                if text.strip() and not is_router_token(text):
                    full_text = text
                    break

    stage_placeholder.empty()
    text_placeholder.markdown(full_text) if full_text else text_placeholder.empty()

    return {
        "role": "assistant",
        "type": "image" if image_src else "text",
        "content": full_text,
        "image_src": image_src,
        "files": files,
    }


def download_button(label, data, file_name, mime, key):
    kwargs = {"label": label, "data": data, "file_name": file_name, "mime": mime, "key": key}
    if DOWNLOAD_IGNORE_SUPPORTED:
        kwargs["on_click"] = "ignore"
    st.download_button(**kwargs)


def render_user_message(message):
    with st.chat_message("user", avatar="👤"):
        attachments = message.get("attachments") or []
        images = [a for a in attachments if a.get("kind") == "image"]
        docs = [a for a in attachments if a.get("kind") == "doc"]

        if images:
            st.image([a["bytes"] for a in images], width=180)
        if docs:
            chips = "".join(
                f'<div class="file-chip"><span>{FILE_ICONS.get(a.get("ext", ""), "📎")}</span>'
                f'<span>{html.escape(a["name"])}</span>'
                f'<span class="chip-size">{a.get("ext", "").upper()} · {format_size(a["size"])}</span></div>'
                for a in docs
            )
            st.markdown(f'<div class="chip-row">{chips}</div>', unsafe_allow_html=True)
        if message.get("content"):
            escaped_text = html.escape(message["content"])
            st.markdown(
                f'<div class="user-prompt-wrap"><div class="user-prompt-text">{escaped_text}</div></div>',
                unsafe_allow_html=True,
            )


def render_assistant_message(message, key):
    with st.chat_message("assistant", avatar="🤖"):
        if message.get("content"):
            st.markdown(message["content"])
        if message.get("image_src"):
            data, mime = decode_data_uri(message["image_src"])
            st.markdown('<div class="generated-image-container">', unsafe_allow_html=True)
            st.image(data if data else message["image_src"], caption="FLUX.1-schnell Render", width=540)
            st.markdown("</div>", unsafe_allow_html=True)
            if data:
                ext = (mime or "image/png").split("/")[-1].replace("jpeg", "jpg")
                download_button("⬇ Download Image", data, f"generated-image.{ext}", mime or "image/png", f"{key}_img")
        for idx, item in enumerate(message.get("files") or []):
            ext = file_ext(item["name"])
            icon = FILE_ICONS.get(ext, "📁")
            st.markdown(
                f'<div class="ai-file-card"><span>{icon}</span>'
                f'<span><strong>{html.escape(item["name"])}</strong> '
                f'<span class="chip-size">({ext.upper() or "FILE"} · {format_size(len(item["bytes"]))})</span></span></div>',
                unsafe_allow_html=True,
            )
            download_button(f"⬇ Download {item['name']}", item["bytes"], item["name"], item["mime"], f"{key}_f_{idx}")


def render_welcome():
    st.markdown(
        """
        <div class="empty-container">
            <div class="orb-wrapper">
                <div class="orb-ring"></div>
                <div class="orb-core"></div>
            </div>
            <div class="welcome-heading">
                Welcome to <span class="welcome-brand">Chatbot</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.dialog("Account Login")
def login_dialog():
    user = st.session_state.get("user")
    if user:
        st.markdown(f"Signed in as **{html.escape(str(user.get('email', 'user')))}**")
        if st.button("Log out", key="logout_btn"):
            st.session_state["user"] = None
            st.rerun()
        return

    email = st.text_input("Email", key="login_email", placeholder="you@example.com")
    password = st.text_input("Password", key="login_password", type="password")
    if st.button("Sign in", key="login_submit", type="primary"):
        if email and password:
            st.session_state["user"] = {"email": email}
            st.rerun()
        else:
            st.warning("Enter your email and password.")


def render_sidebar():
    generating = st.session_state["is_generating"]

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="brand-core"></div>
            <div>
                <div class="brand-text-title">Chatbot</div>
                <div class="brand-text-sub">AI Assistant</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.button("+ New Conversation", key="new_chat", on_click=reset_chat, disabled=generating)

    st.sidebar.markdown(
        "<div style='margin-top: 22px; margin-bottom: 10px; font-size: 0.72rem; font-weight: 700; color: #64748B; letter-spacing: 0.1em; text-transform: uppercase;'>Conversation History</div>",
        unsafe_allow_html=True,
    )

    for thread_id in reversed(st.session_state["chat_threads"]):
        title = st.session_state["chat_titles"].get(thread_id, "New Chat")
        prefix = "🔹 " if thread_id == st.session_state["thread_id"] else "💬 "
        st.sidebar.button(
            f"{prefix}{title}",
            key=f"thread_{thread_id}",
            on_click=activate_thread,
            args=(thread_id,),
            disabled=generating,
        )

    user = st.session_state.get("user")
    login_label = f"👤 {user['email']}" if user else "🔐 Login"
    with st.sidebar.container(key="login_dock"):
        if st.button(login_label, key="login_btn", disabled=generating):
            login_dialog()


def queue_message(text, upload_files, warnings):
    attachments, doc_blocks, image_uris, file_warnings = process_uploads(upload_files)
    warnings = list(warnings) + file_warnings
    clean_msg = text.strip()

    if not clean_msg and not attachments:
        for w in warnings:
            st.toast(w, icon="⚠️")
        return

    prompt_text = clean_msg or DEFAULT_FILE_PROMPT
    content, kwargs = build_message_parts(prompt_text, doc_blocks, image_uris, attachments)

    thread_id = st.session_state["thread_id"]
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)
    if thread_id not in st.session_state["chat_titles"]:
        fallback = attachments[0]["name"] if attachments else "Voice question"
        st.session_state["chat_titles"][thread_id] = clean_title(clean_msg or fallback)

    st.session_state["message_history"].append(
        {
            "role": "user",
            "type": "text",
            "content": clean_msg,
            "attachments": list(attachments),
            "llm_content": content,
            "llm_kwargs": kwargs,
        }
    )
    st.session_state["pending"] = {
        "thread_id": thread_id,
        "content": content,
        "kwargs": kwargs,
        "warnings": warnings,
    }
    st.session_state["is_generating"] = True
    st.rerun()


init_state()
inject_custom_css()
render_sidebar()

voice_value = voice_mic(disabled=st.session_state["is_generating"], key="voice_mic", default=None)

if st.session_state["message_history"]:
    for idx, msg in enumerate(st.session_state["message_history"]):
        if msg["role"] == "user":
            render_user_message(msg)
        else:
            render_assistant_message(msg, key=f"dl_{st.session_state['thread_id']}_{idx}")
else:
    render_welcome()

user_input = st.chat_input(
    "Thinking..." if st.session_state["is_generating"] else "Ask anything...",
    key="main_chat_input",
    accept_file="multiple",
    file_type=ACCEPTED_FILE_TYPES,
    disabled=st.session_state["is_generating"],
)

if user_input:
    text, files = parse_submission(user_input)
    if text or files:
        queue_message(text, files, [])

if isinstance(voice_value, dict) and voice_value.get("id"):
    if voice_value["id"] != st.session_state["last_voice_id"]:
        st.session_state["last_voice_id"] = voice_value["id"]
        if not st.session_state["is_generating"]:
            spoken_text = (voice_value.get("text") or "").strip()
            if spoken_text:
                queue_message(spoken_text, [], [])

if st.session_state["is_generating"]:
    pending = st.session_state.get("pending")
    if pending:
        for w in pending["warnings"]:
            st.toast(w, icon="⚠️")
        config = {"configurable": {"thread_id": pending["thread_id"]}}
        human_msg = HumanMessage(content=pending["content"], additional_kwargs=pending["kwargs"])

        with st.chat_message("assistant", avatar="🤖"):
            stage_ph = st.empty()
            text_ph = st.empty()
            try:
                reply = stream_reply(human_msg, config, stage_ph, text_ph)
            except Exception as exc:
                stage_ph.empty()
                reply = {
                    "role": "assistant",
                    "type": "text",
                    "content": f"⚠️ `{type(exc).__name__}: {exc}`",
                    "image_src": None,
                    "files": [],
                }
            finally:
                st.session_state["is_generating"] = False
                st.session_state["pending"] = None

        st.session_state["thread_histories"].setdefault(pending["thread_id"], []).append(reply)
    else:
        st.session_state["is_generating"] = False
    st.rerun()