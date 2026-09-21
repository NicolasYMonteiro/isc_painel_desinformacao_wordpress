/**
 * MOD-CAROUSEL — Swiper + estados + mosaico (TASK-008 / 008b / 016 / 017)
 */
(function () {
  function initDashboard(root) {
    var initial = Math.max(0, (parseInt(root.getAttribute("data-initial-slide"), 10) || 1) - 1);
    var speed = (window.dsnDash && window.dsnDash.transitionMs) || 280;

    var isInstitutional = root.getAttribute('data-dsn-layout') === 'institutional'
      || root.classList.contains('dsn-dashboard--institutional');

    var swiper = new Swiper(root.querySelector(".dsn-swiper"), {
      slidesPerView: 1,
      speed: speed,
      autoHeight: !isInstitutional,
      keyboard: { enabled: true },
      navigation: {
        nextEl: root.querySelector(".swiper-button-next"),
        prevEl: root.querySelector(".swiper-button-prev"),
      },
      pagination: {
        el: root.querySelector(".swiper-pagination"),
        clickable: true,
      },
      initialSlide: initial,
      watchOverflow: true,
      on: {
        init: function (sw) {
          updateCarouselStatus(root, sw);
          fitAllMosaicEmbeds(root);
        },
        slideChange: function (sw) {
          updateCarouselStatus(root, sw);
          fitAllMosaicEmbeds(root);
        },
        resize: function () {
          fitAllMosaicEmbeds(root);
        },
      },
    });

    root.querySelectorAll(".dsn-slide").forEach(function (slide) {
      wireSlide(slide);
    });

    if (isInstitutional) {
      window.addEventListener("resize", function () {
        fitAllMosaicEmbeds(root);
      });
      if (typeof ResizeObserver !== "undefined") {
        root.querySelectorAll(".dsn-embed-frame--mosaic").forEach(function (wrap) {
          var ro = new ResizeObserver(function () {
            var iframe = wrap.querySelector(".dsn-embed-iframe");
            if (iframe) fitMosaicEmbed(iframe);
          });
          ro.observe(wrap);
        });
      }
    }

    return swiper;
  }

  /** Altura “natural” do dashboard Kibana mosaico (painel multi-viz). */
  var MOSAIC_EMBED_NATURAL_H = 820;

  function fitAllMosaicEmbeds(root) {
    root.querySelectorAll(".dsn-embed-frame--mosaic .dsn-embed-iframe").forEach(fitMosaicEmbed);
  }

  /**
   * Escala o iframe para caber no frame sem barra de scroll interna (Kibana body ~800px).
   * Amplia o viewport interno (width/height / scale) e aplica transform scale.
   */
  function fitMosaicEmbed(iframe) {
    var wrap = iframe.closest(".dsn-embed-frame--mosaic");
    if (!wrap) return;
    var availW = wrap.clientWidth;
    var availH = wrap.clientHeight;
    if (availW < 40 || availH < 40) return;

    var naturalH = MOSAIC_EMBED_NATURAL_H;
    var scale = Math.min(1, availH / naturalH);
    if (scale <= 0) return;

    iframe.style.position = "absolute";
    iframe.style.top = "0";
    iframe.style.left = "0";
    iframe.style.width = Math.round(availW / scale) + "px";
    iframe.style.height = Math.round(availH / scale) + "px";
    iframe.style.minHeight = "0";
    iframe.style.transform = "scale(" + scale + ")";
    iframe.style.transformOrigin = "top left";
    iframe.setAttribute("scrolling", "no");
    iframe.style.overflow = "hidden";
  }

  function updateCarouselStatus(root, sw) {
    var pos = root.querySelector(".dsn-carousel-status__pos");
    if (pos && sw) {
      pos.textContent = String((sw.realIndex || 0) + 1);
    }
  }

  function wireSlide(slide) {
    var state = slide.getAttribute("data-state") || "loading";
    if (state === "empty") {
      return;
    }

    if (slide.getAttribute("data-layout") === "institutional") {
      if (slide.querySelector(".dsn-embed-iframe")) {
        wireMosaicSlide(slide);
      } else {
        setState(slide, "ready");
      }
      return;
    }

    if (slide.getAttribute("data-layout") === "mosaic") {
      wireMosaicSlide(slide);
      return;
    }

    var iframe = slide.querySelector(".dsn-embed-iframe");
    var loading = slide.querySelector(".dsn-state--loading");
    var error = slide.querySelector(".dsn-state--error");

    if (!iframe) {
      setState(slide, "empty");
      return;
    }

    wireIframe(slide, iframe, loading, error);
  }

  function wireMosaicSlide(slide) {
    var iframes = slide.querySelectorAll(".dsn-embed-iframe");
    if (!iframes.length) {
      setState(slide, "empty");
      return;
    }

    setState(slide, "loading");
    var pending = iframes.length;
    var failed = 0;

    function settleOne(ok) {
      if (!ok) failed += 1;
      pending -= 1;
      if (pending > 0) return;
      setState(slide, failed === iframes.length ? "error" : "ready");
      slide.querySelectorAll(".dsn-state--loading").forEach(function (el) {
        el.hidden = true;
      });
      if (failed === iframes.length) {
        slide.querySelectorAll(".dsn-state--error").forEach(function (el) {
          el.hidden = false;
        });
      } else {
        iframes.forEach(fitMosaicEmbed);
        requestAnimationFrame(function () {
          iframes.forEach(fitMosaicEmbed);
        });
      }
    }

    iframes.forEach(function (iframe) {
      var wrap = iframe.closest(".embed-wrapper") || iframe.parentElement;
      var loading = wrap && wrap.querySelector(".dsn-state--loading");
      var error = wrap && wrap.querySelector(".dsn-state--error");
      if (loading) loading.hidden = false;
      fitMosaicEmbed(iframe);

      var done = false;
      function ok() {
        if (done) return;
        done = true;
        if (loading) loading.hidden = true;
        fitMosaicEmbed(iframe);
        settleOne(true);
      }
      function bad() {
        if (done) return;
        done = true;
        if (loading) loading.hidden = true;
        if (error) error.hidden = false;
        settleOne(false);
      }

      iframe.addEventListener("load", ok);
      iframe.addEventListener("error", bad);
      setTimeout(ok, 12000);
    });

    // KPIs nativos já no DOM ⇒ shell útil imediato
    if (slide.querySelector(".dsn-kpi")) {
      slide.setAttribute("data-kpis-ready", "1");
    }

    if (/dsn_force_error=1/.test(window.location.search)) {
      setState(slide, "error");
    }
  }

  function wireIframe(slide, iframe, loading, error) {
    setState(slide, "loading");
    if (loading) loading.hidden = false;

    var settled = false;

    function markReady() {
      if (settled) return;
      settled = true;
      setState(slide, "ready");
      if (loading) loading.hidden = true;
      if (error) error.hidden = true;
    }

    function markError() {
      if (settled) return;
      settled = true;
      setState(slide, "error");
      if (loading) loading.hidden = true;
      if (error) error.hidden = false;
      iframe.style.display = "none";
    }

    iframe.addEventListener("load", markReady);
    iframe.addEventListener("error", markError);

    try {
      if (iframe.contentDocument && iframe.contentDocument.readyState === "complete") {
        markReady();
      }
    } catch (e) {
      /* cross-origin */
    }
    setTimeout(markReady, 12000);

    if (/dsn_force_error=1/.test(window.location.search)) {
      markError();
    }
  }

  function setState(slide, state) {
    slide.setAttribute("data-state", state);
  }

  document.addEventListener("DOMContentLoaded", function () {
    /* BUG-003: chrome do tema WP fica display:none no dashboard — aria-hidden evita axe serious em <ul> aninhados */
    if (document.body.classList.contains("dsn-no-scroll")) {
      document
        .querySelectorAll(
          ".wp-site-blocks > header, .wp-site-blocks > footer, header.wp-block-template-part, footer.wp-block-template-part, .entry-header, #wpadminbar"
        )
        .forEach(function (el) {
          el.setAttribute("aria-hidden", "true");
          el.setAttribute("inert", "");
        });
    }
    document.querySelectorAll(".dsn-dashboard").forEach(initDashboard);
  });
})();
