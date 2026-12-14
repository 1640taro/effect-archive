(function () {
    const ID = "G-C48B3TRGYF";
    const KEY = "kintokido_analytics_consent";

    function loadAnalytics() {
        if (window.kintokidoAnalyticsLoaded) return;
        window.kintokidoAnalyticsLoaded = true;

        window.dataLayer = window.dataLayer || [];

        window.gtag = function () {
            window.dataLayer.push(arguments);
        };

        gtag("js", new Date());

        gtag("config", ID, {
            allow_google_signals: false,
            allow_ad_personalization_signals: false
        });

        const script = document.createElement("script");
        script.async = true;
        script.src =
            "https://www.googletagmanager.com/gtag/js?id=" + ID;

        document.head.appendChild(script);
    }

    function preference() {
        try {
            return localStorage.getItem(KEY);
        } catch (_) {
            return null;
        }
    }

    function choose(value) {
        try {
            localStorage.setItem(KEY, value);
        } catch (_) {}

        if (value === "accepted") {
            loadAnalytics();
        } else {
            window["ga-disable-" + ID] = true;
        }

        location.reload();
    }

    function showConsent() {
        if (document.getElementById("analytics-consent")) return;

        const panel = document.createElement("div");
        panel.id = "analytics-consent";

        panel.style.cssText =
            "position:fixed;bottom:16px;left:16px;right:16px;" +
            "max-width:520px;z-index:9999;background:#1b1b1b;" +
            "color:#f5f5f5;border:1px solid #444;" +
            "padding:18px;border-radius:10px;font:13px Arial;" +
            "line-height:1.6;box-shadow:0 4px 20px #0008;";

        panel.innerHTML = `
            <strong>Analytics preferences</strong>
            <p>We use Google Analytics to understand
            how visitors explore this archive.
            Analytics is optional.</p>
            <p><a href="/privacy.html"
            style="color:#a3e635">Privacy information</a></p>
            <button id="analytics-accept"
            style="padding:8px 16px;cursor:pointer">
            Accept analytics</button>
            <button id="analytics-decline"
            style="padding:8px 16px;cursor:pointer">
            Decline</button>
        `;

        document.body.appendChild(panel);

        document.getElementById("analytics-accept")
            .onclick = () => choose("accepted");

        document.getElementById("analytics-decline")
            .onclick = () => choose("declined");
    }

    function init() {
        if (preference() === "accepted") {
            loadAnalytics();
        } else if (!preference()) {
            showConsent();
        }

        const settings = document.createElement("button");

        settings.textContent = "Privacy settings";

        settings.style.cssText =
            "display:block;margin:16px auto;padding:6px;" +
            "background:transparent;border:0;color:#999;" +
            "font-size:11px;cursor:pointer;";

        settings.onclick = showConsent;

        document.body.appendChild(settings);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", init);
    } else {
        init();
    }
})();
