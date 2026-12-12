(function () {
  "use strict";

  /* ---------- Android: escolhe o arquivo certo para o processador ---------- */
  var FILES = {
    "arm64-v8a": "spigaa-arm64-v8a.apk",
    "armeabi-v7a": "spigaa-armeabi-v7a.apk",
    "x86_64": "spigaa-x86_64.apk"
  };
  var btn = document.getElementById("dl-android");

  function fromUA(ua) {
    ua = ua.toLowerCase();
    if (/aarch64|arm64|armv8/.test(ua)) return "arm64-v8a";
    if (/x86_64|x64/.test(ua)) return "x86_64";
    if (/armv7|armeabi|\barm\b/.test(ua)) return "armeabi-v7a";
    return null;
  }

  function detect() {
    var h = navigator.userAgentData;
    if (h && h.getHighEntropyValues) {
      return h.getHighEntropyValues(["architecture", "bitness"]).then(function (v) {
        var a = (v.architecture || "").toLowerCase(), b = v.bitness;
        if (a === "arm") return b === "32" ? "armeabi-v7a" : "arm64-v8a";
        if (a === "x86" && b === "64") return "x86_64";
        return null;
      }).catch(function () { return null; });
    }
    return Promise.resolve(null);
  }

  detect().then(function (abi) {
    abi = abi || fromUA(navigator.userAgent) || "arm64-v8a";
    // a base do endereço vem do HTML (variável DOWNLOAD_BASE_URL, preenchida no deploy)
    if (btn && btn.dataset.base) btn.href = btn.dataset.base + FILES[abi];
  });

  /* ---------- Lista primeiro o sistema do visitante ---------- */
  var s = ((navigator.userAgentData && navigator.userAgentData.platform) || "") + " " + navigator.userAgent;
  s = s.toLowerCase();
  var os = null;
  if (s.indexOf("android") > -1) os = "android";
  else if (s.indexOf("windows") > -1) os = "windows";
  else if (/linux|x11|cros|chrome os/.test(s)) os = "linux";

  if (os) {
    document.querySelectorAll(".dl").forEach(function (card) {
      var h3 = card.querySelector("h3");
      if (h3 && h3.textContent.trim().toLowerCase() === os) card.style.order = "-1";
    });
  }

  /* ---------- Dropdown menus for alternative versions ---------- */
  var toggles = document.querySelectorAll(".dl-toggle");
  var menus = document.querySelectorAll(".dl-menu");

  function closeAllMenus() {
    toggles.forEach(function (t) {
      t.setAttribute("aria-expanded", "false");
    });
    menus.forEach(function (m) {
      m.hidden = true;
    });
  }

  toggles.forEach(function (toggle) {
    var menuId = toggle.getAttribute("aria-controls");
    var menu = document.getElementById(menuId);
    if (!menu) return;

    toggle.addEventListener("click", function (e) {
      e.stopPropagation();
      e.preventDefault();
      var expanded = toggle.getAttribute("aria-expanded") === "true";
      closeAllMenus();
      if (!expanded) {
        toggle.setAttribute("aria-expanded", "true");
        menu.hidden = false;
      }
    });

    menu.addEventListener("click", function (e) {
      if (e.target.tagName === "A") {
        closeAllMenus();
      }
    });
  });

  document.addEventListener("click", closeAllMenus);

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      var expandedToggle = document.querySelector(".dl-toggle[aria-expanded='true']");
      closeAllMenus();
      if (expandedToggle) expandedToggle.focus();
    }
  });
})();
