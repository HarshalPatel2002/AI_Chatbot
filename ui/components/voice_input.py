from pathlib import Path

import streamlit.components.v1 as components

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

    function ensureGeminiScrollSystem() {
        var pdoc = window.parent.document;
        var mainEl = pdoc.querySelector('[data-testid="stMain"]');
        if (!mainEl) return;

        // 1. Progressive bottom scroll blur & fade veil
        var veil = pdoc.getElementById("gemini-scroll-fade-veil");
        if (!veil) {
            veil = pdoc.createElement("div");
            veil.id = "gemini-scroll-fade-veil";
            mainEl.appendChild(veil);
        }

        // 2. Floating scroll-to-bottom button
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
            mainEl.appendChild(scrollBtn);
        }

        // 3. Google Gemini Turn-Anchor Scrolling (works on Query 1, 2, 3...)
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

            // Unlock immediately when user manually scrolls (wheel, touch, scrollbar, or arrow/page keys)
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

            // Override Streamlit's automatic scroll-to-bottom while locked to the current question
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

        // Auto-size textarea smoothly so at least 4-5 lines are always visible without cramped scrolling
        var ta = inputEl.querySelector("textarea");
        if (ta) {
            var lineH = 22;
            var minH = 40;
            var maxH = 154; // ~6 lines visible
            ta.style.setProperty("height", "auto", "important");
            var targetH = Math.min(maxH, Math.max(minH, ta.scrollHeight));
            ta.style.setProperty("height", targetH + "px", "important");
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


COMPONENT_DIR = Path(__file__).resolve().parent.parent / "voice_mic_component"

def declare_voice_component():
    COMPONENT_DIR.mkdir(exist_ok=True)
    target = COMPONENT_DIR / "index.html"
    if not target.exists() or target.read_text(encoding="utf-8") != VOICE_MIC_HTML:
        target.write_text(VOICE_MIC_HTML, encoding="utf-8")
    return components.declare_component("voice_mic", path=str(COMPONENT_DIR))


voice_mic = declare_voice_component()
