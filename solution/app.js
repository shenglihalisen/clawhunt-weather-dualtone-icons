/* Celestial Observatory icon system — zero-dependency interactive reference implementation. */
(function () {
  "use strict";
  var SPEC = window.ICON_SPEC;
  var G = SPEC.grid;
  var byId = {};
  SPEC.icons.forEach(function (ic) { byId[ic.id] = ic; });

  var state = {
    q: "",
    group: "全部",
    size: 32,
    stroke: 1.5,
    theme: "dark",
    guides: false,
    selected: SPEC.icons[0].id,
    exportKind: null
  };

  var $ = function (id) { return document.getElementById(id); };
  var grid = $("grid");
  var stage = $("stage");
  var empty = $("empty");

  function roleColor(role) {
    var pal = SPEC.palette[state.theme];
    if (role === "p") return pal.primary;
    if (role === "s") return pal.secondary;
    if (role === "a" || role === "d") return pal.accent;
    return pal.primary;
  }

  function el(tag, attrs) {
    var parts = [];
    Object.keys(attrs).forEach(function (k) { parts.push(k + '="' + attrs[k] + '"'); });
    return "<" + tag + " " + parts.join(" ") + "/>";
  }

  function primMarkup(p, stroke) {
    var col = roleColor(p.r);
    var common = 'stroke="' + col + '" stroke-width="' + stroke + '"';
    var fill = p.r === "d" ? 'fill="' + col + '"' : (p.r === "a" ? 'fill="' + col + '" fill-opacity="0.28"' : 'fill="none"');
    if (p.t === "line") {
      return "<line x1=\"" + p.x1 + "\" y1=\"" + p.y1 + "\" x2=\"" + p.x2 + "\" y2=\"" + p.y2 + "\" " + common + "/>";
    }
    if (p.t === "circle") {
      return "<circle cx=\"" + p.cx + "\" cy=\"" + p.cy + "\" r=\"" + p.rad + "\" " + common + " " + fill + "/>";
    }
    if (p.t === "ellipse") {
      return "<ellipse cx=\"" + p.cx + "\" cy=\"" + p.cy + "\" rx=\"" + p.rx + "\" ry=\"" + p.ry + "\" " + common + " " + fill + "/>";
    }
    if (p.t === "rect") {
      return "<rect x=\"" + p.x + "\" y=\"" + p.y + "\" width=\"" + p.w + "\" height=\"" + p.h + "\" rx=\"" + p.rx + "\" " + common + " " + fill + "/>";
    }
    if (p.t === "path") {
      return "<path d=\"" + p.d + "\" " + common + " " + fill + "/>";
    }
    return "";
  }

  function bodyOf(ic, stroke) {
    return ic.prims.map(function (p) { return primMarkup(p, stroke); }).join("");
  }

  function svgOf(id, opts) {
    opts = opts || {};
    var ic = byId[id];
    if (!ic) return "";
    var stroke = opts.stroke != null ? opts.stroke : state.stroke;
    var size = opts.size != null ? opts.size : state.size;
    var extra = opts.labelled ? ' data-icon="' + ic.id + '" role="img" aria-label="' + ic.name + '"' : "";
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + G + ' ' + G + '" width="' + size +
      '" height="' + size + '" fill="none" stroke-linecap="' + SPEC.linecap +
      '" stroke-linejoin="' + SPEC.linejoin + '"' + extra + ">" + bodyOf(ic, stroke) + "</svg>";
  }

  function guidesMarkup(size) {
    var pal = SPEC.palette[state.theme];
    var mid = G / 2;
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + G + ' ' + G +
      '" width="' + size + '" height="' + size + '" class="guides" aria-hidden="true">' +
      '<rect x="2" y="2" width="20" height="20" fill="none" stroke="' + pal.grid + '" stroke-width="0.25" stroke-dasharray="1 1"/>' +
      '<line x1="' + mid + '" y1="0" x2="' + mid + '" y2="' + G + '" stroke="' + pal.grid + '" stroke-width="0.25"/>' +
      '<line x1="0" y1="' + mid + '" x2="' + G + '" y2="' + mid + '" stroke="' + pal.grid + '" stroke-width="0.25"/>' +
      '<circle cx="' + mid + '" cy="' + mid + '" r="8" fill="none" stroke="' + pal.grid + '" stroke-width="0.25" stroke-dasharray="1 1"/>' +
      '<circle cx="' + mid + '" cy="' + mid + '" r="5" fill="none" stroke="' + pal.grid + '" stroke-width="0.25" stroke-dasharray="0.8 0.8"/>' +
      '</svg>';
  }

  function filtered() {
    var q = state.q.trim().toLowerCase();
    return SPEC.icons.filter(function (ic) {
      if (state.group !== "全部" && ic.group !== state.group) return false;
      if (!q) return true;
      return (ic.id + " " + ic.name + " " + ic.group).toLowerCase().indexOf(q) >= 0;
    });
  }

  function fnv1a(s) {
    var h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    return h.toString(16).padStart(8, "0");
  }

  function aggHash() {
    return fnv1a(SPEC.icons.map(function (ic) {
      return ic.id + ":" + ic.prims.map(function (p) { return JSON.stringify(p); }).join("|");
    }).join(";") + "|" + state.size + "|" + state.stroke + "|" + state.theme + "|" + state.group + "|" + state.q);
  }

  function renderGrid() {
    var list = filtered();
    grid.innerHTML = list.map(function (ic) {
      return '<div class="card' + (ic.id === state.selected ? ' active' : '') + '" data-id="' + ic.id + '" tabindex="0" role="button" aria-label="' + ic.name + '">' +
        '<div class="card-icon">' + svgOf(ic.id) + "</div>" +
        '<div class="card-name">' + ic.name + "</div>" +
        '<div class="card-id">' + ic.id + "</div></div>";
    }).join("");
    empty.hidden = list.length > 0;
    $("count").textContent = "显示 " + list.length + " / " + SPEC.icons.length + " 枚";
    $("spec-line").textContent = G + "×" + G + " · stroke " + state.stroke + " · " + SPEC.linecap + " cap/join · padding " + SPEC.padding;
    $("hash").textContent = "hash " + aggHash();
  }

  function renderInspector() {
    var ic = byId[state.selected];
    if (!ic) return;
    $("detail-name").textContent = ic.name;
    $("detail-meta").textContent = ic.id + " · " + ic.group + " · " + ic.prims.length + " 个几何原语";
    var big = 144;
    stage.innerHTML = '<div style="position:relative;width:' + big + 'px;height:' + big + 'px">' +
      '<div style="position:absolute;inset:0">' + svgOf(ic.id, { size: big }) + "</div>" +
      (state.guides ? '<div style="position:absolute;inset:0">' + guidesMarkup(big) + "</div>" : "") +
      "</div>";
    $("code").textContent = svgOf(ic.id, { size: 24 });
    $("copy-state").textContent = "待复制";
  }

  function render() {
    document.body.setAttribute("data-theme", state.theme);
    renderGrid();
    renderInspector();
  }

  function sprite() {
    return '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">\n' +
      SPEC.icons.map(function (ic) {
        return '  <symbol id="ico-' + ic.id + '" viewBox="0 0 ' + G + ' ' + G + '">' + bodyOf(ic, 1.5) + "</symbol>";
      }).join("\n") + "\n</svg>\n";
  }

  function showExport(kind, text) {
    state.exportKind = kind;
    $("export-title").textContent = kind === "sprite" ? "SVG Sprite（统一 stroke 1.5）" : "图标几何 JSON";
    $("export-out").value = text;
    $("export-panel").hidden = false;
    $("export-panel").scrollIntoView({ behavior: "instant", block: "nearest" });
  }

  function bind() {
    $("q").addEventListener("input", function (e) { state.q = e.target.value; renderGrid(); });
    $("group").addEventListener("change", function (e) { state.group = e.target.value; renderGrid(); });
    $("size").addEventListener("change", function (e) { state.size = Number(e.target.value); render(); });
    $("stroke").addEventListener("change", function (e) { state.stroke = Number(e.target.value); render(); });
    $("theme").addEventListener("change", function (e) { state.theme = e.target.value; render(); });
    $("guides").addEventListener("change", function (e) { state.guides = e.target.checked; renderInspector(); });
    grid.addEventListener("click", function (e) {
      var card = e.target.closest(".card");
      if (!card) return;
      state.selected = card.getAttribute("data-id");
      renderGrid(); renderInspector();
    });
    grid.addEventListener("keydown", function (e) {
      if (e.key !== "Enter" && e.key !== " ") return;
      var card = e.target.closest(".card");
      if (!card) return;
      e.preventDefault();
      state.selected = card.getAttribute("data-id");
      renderGrid(); renderInspector();
    });
    $("btn-copy").addEventListener("click", function () {
      var txt = svgOf(state.selected, { size: 24 });
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(txt).then(function () { $("copy-state").textContent = "已复制"; },
          function () { $("copy-state").textContent = "复制受限于上下文"; });
      } else {
        $("copy-state").textContent = "已生成";
      }
      window.__lastCopied = txt;
    });
    $("btn-sprite").addEventListener("click", function () { showExport("sprite", sprite()); });
    $("btn-json").addEventListener("click", function () {
      showExport("json", JSON.stringify({ system: SPEC.system, version: SPEC.version, grid: G,
        stroke: SPEC.stroke, icons: SPEC.icons }, null, 2));
    });
    $("btn-close-export").addEventListener("click", function () { $("export-panel").hidden = true; });
  }

  window.__app = {
    state: function () { return Object.assign({}, state); },
    svgOf: svgOf,
    sprite: sprite,
    filtered: filtered,
    aggHash: aggHash,
    set: function (k, v) {
      state[k] = v;
      if (k === "q") $("q").value = state.q;
      if (k === "group") $("group").value = state.group;
      if (k === "size") $("size").value = String(state.size);
      if (k === "stroke") $("stroke").value = String(state.stroke);
      if (k === "theme") $("theme").value = state.theme;
      if (k === "guides") $("guides").checked = !!state.guides;
      render();
    },
    select: function (id) { if (byId[id]) { state.selected = id; renderGrid(); renderInspector(); } },
    spec: SPEC
  };

  bind();
  render();
})();
