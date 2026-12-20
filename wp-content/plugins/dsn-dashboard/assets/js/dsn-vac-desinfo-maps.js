/**
 * Mapas coropléticos cobertura × desinformação (Leaflet).
 * Clique no estado filtra KPIs e mensagens; seletor vacina/período atualiza cobertura.
 */
(function () {
  var cfg = window.dsnVacDesinfo || {};
  var COLORS = (cfg.colorScale && cfg.colorScale.colors) || [
    "#ffffcc",
    "#ffeda0",
    "#fed976",
    "#feb24c",
    "#fd8d3c",
    "#fc4e2a",
    "#e31a1c",
    "#b10026",
  ];

  function fmtPct(n) {
    if (n === null || n === undefined || Number.isNaN(Number(n))) return "—";
    return Number(n).toLocaleString("pt-BR", {
      minimumFractionDigits: 1,
      maximumFractionDigits: 1,
    }) + "%";
  }

  function periodLabel(periodId, kind) {
    if (kind === "dose") {
      var m = String(periodId).match(/^(\d+)_doses$/);
      return m ? m[1] + " doses" : String(periodId);
    }
    return String(periodId);
  }

  function colorFor(value, min, max) {
    if (value === null || value === undefined || Number.isNaN(Number(value))) {
      return "#d9d9d9";
    }
    if (max <= min) return COLORS[Math.floor(COLORS.length / 2)];
    var t = (Number(value) - min) / (max - min);
    t = Math.max(0, Math.min(1, t));
    var idx = Math.min(COLORS.length - 1, Math.floor(t * (COLORS.length - 1)));
    return COLORS[idx];
  }

  function extent(values) {
    var nums = values.filter(function (v) {
      return v !== null && v !== undefined && !Number.isNaN(Number(v));
    }).map(Number);
    if (!nums.length) return { min: 0, max: 1 };
    return { min: Math.min.apply(null, nums), max: Math.max.apply(null, nums) };
  }

  function fetchJson(url) {
    return fetch(url, { credentials: "same-origin" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status + " " + url);
      return r.json();
    });
  }

  function VacDesinfoApp(root) {
    this.root = root;
    this.data = null;
    this.geo = null;
    this.selectedUf = null;
    this.vaccine = null;
    this.period = null;
    this.mapCoverage = null;
    this.mapMisinfo = null;
    this.layerCoverage = null;
    this.layerMisinfo = null;
    this._geoReady = false;
    this._charts = [];
  };

  var COLOR_SIM = "#269126";
  var COLOR_NAO = "#8FCB86";

  VacDesinfoApp.prototype.init = function () {
    var self = this;
    if (typeof L === "undefined") {
      console.error("[dsn-vacmap] Leaflet não carregou");
      return;
    }
    Promise.all([fetchJson(cfg.dataUrl), fetchJson(cfg.geoUrl)])
      .then(function (pair) {
        self.data = pair[0];
        self.geo = pair[1];
        if (self.data.color_scale && self.data.color_scale.colors) {
          COLORS = self.data.color_scale.colors;
        }
        self.vaccine = (self.data.defaults && self.data.defaults.vaccine) || "influenza";
        self.period = (self.data.defaults && self.data.defaults.period) || "2024";
        self.buildSelectors();
        self.bindClearFilter();
        self.buildMaps();
        self.renderLegends();
        self.buildAggregateCharts();
        self.refresh();
        self.root.setAttribute("data-ready", "1");
        self.root.dispatchEvent(new CustomEvent("dsn-vacmap-ready", { bubbles: true }));
      })
      .catch(function (err) {
        console.error("[dsn-vacmap]", err);
        self.root.setAttribute("data-ready", "error");
      });
  };

  VacDesinfoApp.prototype._destroyCharts = function () {
    (this._charts || []).forEach(function (ch) {
      try {
        ch.destroy();
      } catch (e) {}
    });
    this._charts = [];
  };

  var LABEL_SHORT = {
    "Segurança, eficácia e eventos adversos pós-vacinação": "Segurança / EAPV",
    "Óbito associado à vacinação": "Óbito associado",
    "Obrigatoriedade da vacinação": "Obrigatoriedade",
    "Alteração genética": "Alteração genética",
    "Não foi possível identificar": "Não identificada",
    "Mensagem/interpretação não identificável/classificavel.": "Não classificável",
    "Mensagem/interpretação não identificável/classificavel": "Não classificável",
    "Mensagem tendenciosa": "Tendenciosa",
    "Completamente falso": "Complet. falso",
    "Completamente verdadeiro": "Complet. verdadeiro",
    "Predominantemente falso": "Predom. falso",
    "Predominantemente verdadeiro": "Predom. verdadeiro",
    "Vacinas em geral": "Vacinas em geral",
  };

  function shortLabel(label) {
    if (!label) return "";
    if (LABEL_SHORT[label]) return LABEL_SHORT[label];
    if (label.length <= 28) return label;
    return label.slice(0, 26).trim() + "…";
  }

  VacDesinfoApp.prototype._groupedBarConfig = function (rows) {
    var fullLabels = rows.map(function (r) {
      return r.label;
    });
    var labels = fullLabels.map(shortLabel);
    var sim = rows.map(function (r) {
      return r.sim_pct == null ? 0 : Number(r.sim_pct);
    });
    var nao = rows.map(function (r) {
      return r.nao_pct == null ? 0 : Number(r.nao_pct);
    });
    return {
      type: "bar",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Com desinformação (%)",
            data: sim,
            backgroundColor: COLOR_SIM,
            borderWidth: 0,
            barPercentage: 0.9,
            categoryPercentage: 0.8,
          },
          {
            label: "Sem desinformação (%)",
            data: nao,
            backgroundColor: COLOR_NAO,
            borderWidth: 0,
            barPercentage: 0.9,
            categoryPercentage: 0.8,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        layout: {
          padding: { top: 2, right: 10, bottom: 2, left: 2 },
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title: function (items) {
                if (!items.length) return "";
                var i = items[0].dataIndex;
                return fullLabels[i] || items[0].label || "";
              },
              label: function (ctx) {
                var v = ctx.parsed.x;
                return (
                  ctx.dataset.label +
                  ": " +
                  Number(v).toLocaleString("pt-BR", {
                    minimumFractionDigits: 1,
                    maximumFractionDigits: 1,
                  }) +
                  "%"
                );
              },
            },
          },
        },
        scales: {
          x: {
            title: { display: true, text: "Proporção (%)", font: { size: 11 } },
            beginAtZero: true,
            max: 100,
            ticks: { font: { size: 10 } },
            grid: { color: "rgba(0,0,0,0.06)" },
          },
          // Sem title no Y: o título rotacionado desalinhava os rótulos das barras.
          y: {
            type: "category",
            labels: labels,
            offset: true,
            reverse: false,
            title: { display: false },
            ticks: {
              font: { size: 11 },
              autoSkip: false,
              padding: 6,
            },
            grid: { display: false },
            border: { display: false },
          },
        },
      },
    };
  };

  VacDesinfoApp.prototype.buildAggregateCharts = function () {
    if (typeof Chart === "undefined") {
      console.warn("[dsn-vacmap] Chart.js não carregou — gráficos agregados omitidos");
      return;
    }
    this._destroyCharts();
    var agg = (this.data && this.data.aggregates) || {};
    var specs = [
      { id: "dsn-vacmap-chart-topics", rows: agg.topics || [] },
      { id: "dsn-vacmap-chart-vaccines", rows: agg.vaccines_mentioned || [] },
      { id: "dsn-vacmap-chart-classification", rows: agg.classification || [] },
      { id: "dsn-vacmap-chart-stance", rows: agg.stance || [] },
    ];
    var self = this;
    var maxRows = specs.reduce(function (n, s) {
      return Math.max(n, (s.rows && s.rows.length) || 0);
    }, 0);
    // Altura uniforme dos canvases (cards iguais); ~34px/categoria + eixo X.
    var uniformH = Math.max(260, maxRows * 34 + 48);
    specs.forEach(function (spec) {
      var canvas = self.root.querySelector("#" + spec.id);
      if (!canvas || !spec.rows.length) return;
      var wrap = canvas.closest(".dsn-vacmap__chart-wrap");
      if (wrap) {
        wrap.style.height = uniformH + "px";
        wrap.style.minHeight = uniformH + "px";
      }
      var cfg = self._groupedBarConfig(spec.rows);
      var chart = new Chart(canvas.getContext("2d"), cfg);
      self._charts.push(chart);
      // Garante realinhamento após o layout flex/grid assentar.
      requestAnimationFrame(function () {
        try {
          chart.resize();
        } catch (e) {}
      });
    });
  };

  VacDesinfoApp.prototype.seriesById = function (id) {
    var list = (this.data && this.data.series) || [];
    for (var i = 0; i < list.length; i++) {
      if (list[i].id === id) return list[i];
    }
    return null;
  };

  VacDesinfoApp.prototype.buildSelectors = function () {
    var self = this;
    var vacSel = this.root.querySelector("#dsn-vacmap-vaccine");
    var perSel = this.root.querySelector("#dsn-vacmap-period");
    vacSel.innerHTML = "";
    (this.data.series || []).forEach(function (s) {
      var opt = document.createElement("option");
      opt.value = s.id;
      opt.textContent = s.label;
      if (s.id === self.vaccine) opt.selected = true;
      vacSel.appendChild(opt);
    });

    function fillPeriods() {
      var series = self.seriesById(self.vaccine);
      perSel.innerHTML = "";
      if (!series) return;
      series.periods.forEach(function (p) {
        var opt = document.createElement("option");
        opt.value = p;
        opt.textContent = periodLabel(p, series.kind);
        if (p === self.period) opt.selected = true;
        perSel.appendChild(opt);
      });
      if (!series.periods.includes(self.period)) {
        self.period = series.periods[series.periods.length - 1] || series.periods[0];
        perSel.value = self.period;
      }
    }

    fillPeriods();

    vacSel.addEventListener("change", function () {
      self.vaccine = vacSel.value;
      var series = self.seriesById(self.vaccine);
      if (series && series.kind === "year" && series.periods.includes("2024")) {
        self.period = "2024";
      } else if (series && series.periods.length) {
        self.period = series.periods[series.periods.length - 1];
      }
      fillPeriods();
      self.refresh();
    });

    perSel.addEventListener("change", function () {
      self.period = perSel.value;
      self.refresh();
    });
  };

  VacDesinfoApp.prototype.coverageValue = function (uf) {
    var st = this.data.states[uf];
    if (!st || !st.coverage) return null;
    var byVac = st.coverage[this.vaccine];
    if (!byVac) return null;
    var v = byVac[this.period];
    return v === undefined ? null : v;
  };

  VacDesinfoApp.prototype.misinfoValue = function (uf) {
    var st = this.data.states[uf];
    if (!st) return 0;
    return Number(st.misinfo_share_pct) || 0;
  };

  VacDesinfoApp.prototype.buildMaps = function () {
    var self = this;
    var common = {
      zoomControl: false,
      attributionControl: false,
      dragging: true,
      scrollWheelZoom: false,
      doubleClickZoom: true,
      boxZoom: false,
    };

    this.mapCoverage = L.map("dsn-vacmap-coverage", common);
    this.mapMisinfo = L.map("dsn-vacmap-misinfo", common);

    this.layerCoverage = L.geoJSON(this.geo, {
      style: function (feat) {
        return self.styleFeature(feat, "coverage");
      },
      onEachFeature: function (feat, layer) {
        self.bindFeature(feat, layer, "coverage");
      },
    }).addTo(this.mapCoverage);

    this.layerMisinfo = L.geoJSON(this.geo, {
      style: function (feat) {
        return self.styleFeature(feat, "misinfo");
      },
      onEachFeature: function (feat, layer) {
        self.bindFeature(feat, layer, "misinfo");
      },
    }).addTo(this.mapMisinfo);

    var bounds = this.layerCoverage.getBounds();
    this.mapCoverage.fitBounds(bounds, { padding: [8, 8] });
    this.mapMisinfo.fitBounds(bounds, { padding: [8, 8] });
    this._geoReady = true;

    // Recalcular tamanho quando o slide do Swiper ficar visível
    setTimeout(function () {
      self.invalidate();
    }, 80);
  };

  VacDesinfoApp.prototype.styleFeature = function (feat, kind) {
    var uf = feat.properties.sigla;
    var selected = this.selectedUf === uf;
    var values;
    var val;
    if (kind === "coverage") {
      values = Object.keys(this.data.states).map(function (k) {
        return this.coverageValue(k);
      }, this);
      val = this.coverageValue(uf);
    } else {
      values = Object.keys(this.data.states).map(function (k) {
        return this.misinfoValue(k);
      }, this);
      val = this.misinfoValue(uf);
    }
    var ext = extent(values);
    return {
      fillColor: colorFor(val, ext.min, ext.max),
      weight: selected ? 2.5 : 1,
      color: selected ? "#1d2544" : "#ffffff",
      fillOpacity: 0.92,
      opacity: 1,
    };
  };

  VacDesinfoApp.prototype.bindFeature = function (feat, layer, kind) {
    var self = this;
    var uf = feat.properties.sigla;
    var name = feat.properties.name;
    layer.bindTooltip(function () {
      var v =
        kind === "coverage"
          ? fmtPct(self.coverageValue(uf))
          : fmtPct(self.misinfoValue(uf));
      var label =
        kind === "coverage" ? "Cobertura" : "Proporção desinformação";
      return (
        "<strong>" +
        name +
        " (" +
        uf +
        ")</strong><br>" +
        label +
        ": " +
        v
      );
    }, { sticky: true, className: "dsn-vacmap-tip", opacity: 1 });

    layer.on({
      click: function () {
        self.selectedUf = self.selectedUf === uf ? null : uf;
        self.refresh();
      },
      mouseover: function (e) {
        e.target.setStyle({ weight: 2, color: "#005c00" });
      },
      mouseout: function (e) {
        if (kind === "coverage") self.layerCoverage.resetStyle(e.target);
        else self.layerMisinfo.resetStyle(e.target);
        self.restyleSelection();
      },
    });
  };

  VacDesinfoApp.prototype.restyleSelection = function () {
    var self = this;
    if (!this.layerCoverage || !this.layerMisinfo) return;
    this.layerCoverage.eachLayer(function (layer) {
      layer.setStyle(self.styleFeature(layer.feature, "coverage"));
    });
    this.layerMisinfo.eachLayer(function (layer) {
      layer.setStyle(self.styleFeature(layer.feature, "misinfo"));
    });
  };

  VacDesinfoApp.prototype.renderLegends = function () {
    var colors = COLORS;
    ["#dsn-vacmap-legend-coverage", "#dsn-vacmap-legend-misinfo"].forEach(function (sel) {
      var el = document.querySelector(sel);
      if (!el) return;
      var bar =
        '<span class="dsn-vacmap__legend-bar">' +
        colors
          .map(function (c) {
            return '<span class="dsn-vacmap__legend-swatch" style="background:' + c + '"></span>';
          })
          .join("") +
        "</span>";
      el.innerHTML = "Baixa " + bar + " Alta";
    });
  };

  VacDesinfoApp.prototype.refresh = function () {
    this.restyleSelection();
    this.updateFilterLabel();
    this.updateKpis();
    this.updateMessages();
    this.invalidate();
  };

  VacDesinfoApp.prototype.bindClearFilter = function () {
    var self = this;
    var btn = this.root.querySelector("#dsn-vacmap-clear");
    if (!btn || btn._dsnBound) return;
    btn._dsnBound = true;
    btn.addEventListener("click", function () {
      if (!self.selectedUf) return;
      self.selectedUf = null;
      self.refresh();
    });
  };

  VacDesinfoApp.prototype.updateFilterLabel = function () {
    var el = this.root.querySelector(".dsn-vacmap__filter-label");
    var btn = this.root.querySelector("#dsn-vacmap-clear");
    if (el) {
      if (!this.selectedUf) {
        el.textContent = "Brasil (todos)";
      } else {
        var st = this.data.states[this.selectedUf];
        el.textContent =
          (st ? st.name : this.selectedUf) + " (" + this.selectedUf + ")";
      }
    }
    if (btn) {
      btn.disabled = !this.selectedUf;
    }
  };

  VacDesinfoApp.prototype.updateKpis = function () {
    var covEl = this.root.querySelector("#dsn-vacmap-kpi-coverage");
    var covNote = this.root.querySelector("#dsn-vacmap-kpi-coverage-note");
    var misEl = this.root.querySelector("#dsn-vacmap-kpi-misinfo");
    var misNote = this.root.querySelector("#dsn-vacmap-kpi-misinfo-note");
    var title = this.root.querySelector(".dsn-vacmap__kpi-title");
    var goal = (this.data.meta && this.data.meta.goal_coverage_pct) || 80;

    var uf = this.selectedUf;
    var coverage;
    var share;
    var count;

    if (uf) {
      coverage = this.coverageValue(uf);
      share = this.misinfoValue(uf);
      count = this.data.states[uf].misinfo_count;
      if (title) {
        title.textContent =
          "Indicadores de " + this.data.states[uf].name + " (" + uf + ")";
      }
    } else {
      // Média nacional da série selecionada (somente UFs com valor)
      var vals = Object.keys(this.data.states)
        .map(function (k) {
          return this.coverageValue(k);
        }, this)
        .filter(function (v) {
          return v !== null && v !== undefined;
        });
      coverage = vals.length
        ? vals.reduce(function (a, b) {
            return a + b;
          }, 0) / vals.length
        : null;
      share = 100;
      count = (this.data.meta && this.data.meta.total_messages) || 0;
      if (title) title.textContent = "Indicadores — Brasil (média / total parcial)";
    }

    covEl.textContent = fmtPct(coverage);
    covEl.classList.toggle("is-below", coverage !== null && coverage < goal);
    if (uf) {
      covNote.textContent =
        coverage !== null && coverage < goal
          ? "Abaixo da meta de referência (" + goal + "%)"
          : coverage !== null
            ? "Meta de referência: " + goal + "%"
            : "Sem dado de cobertura para esta série";
    } else {
      covNote.textContent = "Média simples das UFs na série selecionada · meta " + goal + "%";
    }

    if (uf) {
      misEl.textContent = fmtPct(share);
      misNote.textContent =
        count +
        " mensagem(ns) · " +
        fmtPct(share) +
        " do total parcial nacional";
    } else {
      misEl.textContent = String(count);
      misNote.textContent =
        "Total parcial de mensagens nos estados já preenchidos no documento";
    }
  };

  VacDesinfoApp.prototype.updateMessages = function () {
    var list = this.root.querySelector("#dsn-vacmap-messages");
    var empty = this.root.querySelector("#dsn-vacmap-messages-empty");
    var title = this.root.querySelector(".dsn-vacmap__messages-title");
    list.innerHTML = "";

    var msgs = [];
    if (this.selectedUf) {
      msgs = this.data.states[this.selectedUf].messages || [];
      if (title) {
        title.textContent =
          "Mensagens de desinformação coletadas (" +
          this.data.states[this.selectedUf].name +
          " — " +
          this.selectedUf +
          ")";
      }
    } else {
      // Todas as mensagens disponíveis (parciais)
      Object.keys(this.data.states).forEach(function (uf) {
        (this.data.states[uf].messages || []).forEach(function (m) {
          msgs.push(
            Object.assign({}, m, {
              uf: uf,
              ufName: this.data.states[uf].name,
            })
          );
        }, this);
      }, this);
      if (title) title.textContent = "Mensagens de desinformação coletadas (estados disponíveis)";
    }

    if (!msgs.length) {
      empty.hidden = false;
      return;
    }
    empty.hidden = true;

    msgs.forEach(function (m) {
      var li = document.createElement("li");
      li.className = "dsn-vacmap__msg";
      var meta = m.vaccine ? "Vacina em destaque: " + m.vaccine : "";
      if (m.ufName) {
        meta = (meta ? meta + " · " : "") + m.ufName + " (" + m.uf + ")";
      }
      li.innerHTML =
        '<span class="dsn-vacmap__msg-icon" aria-hidden="true"></span>' +
        '<div><p class="dsn-vacmap__msg-text"></p>' +
        (meta ? '<p class="dsn-vacmap__msg-meta"></p>' : "") +
        "</div>";
      li.querySelector(".dsn-vacmap__msg-text").textContent = m.text;
      var metaEl = li.querySelector(".dsn-vacmap__msg-meta");
      if (metaEl) metaEl.textContent = meta;
      list.appendChild(li);
    });
  };

  VacDesinfoApp.prototype.invalidate = function () {
    if (this.mapCoverage) this.mapCoverage.invalidateSize();
    if (this.mapMisinfo) this.mapMisinfo.invalidateSize();
  };

  function boot() {
    document.querySelectorAll("[data-dsn-vacmap]").forEach(function (root) {
      if (root._dsnVacApp) return;
      var app = new VacDesinfoApp(root);
      root._dsnVacApp = app;
      app.init();
    });
  }

  document.addEventListener("DOMContentLoaded", boot);

  // Swiper: quando o slide com mapas fica ativo, recalcular tamanho
  document.addEventListener("dsn-axis-show", function () {
    document.querySelectorAll("[data-dsn-vacmap]").forEach(function (root) {
      if (root._dsnVacApp) root._dsnVacApp.invalidate();
    });
  });

  // Expor para o carrossel chamar no slideChange
  window.dsnVacDesinfoRefresh = function () {
    document.querySelectorAll("[data-dsn-vacmap]").forEach(function (root) {
      if (root._dsnVacApp) root._dsnVacApp.invalidate();
      else boot();
    });
  };
})();
