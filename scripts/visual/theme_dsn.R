# DSN-DASH — tema ggplot2 claro (TASK-V11 / RNF-005 / RNF-007)
# Uso: source("theme_dsn.R")  |  no container: /srv/shiny-server/dsn/theme_dsn.R
#
# PROIBIDO: theme_gray(), fundos escuros, panel cinza default.

DSN_PRIMARY <- "#269126"
DSN_LINE <- "#005C00"
DSN_ACCENT <- "#4DA34D"
DSN_SUCCESS <- "#168821"
DSN_WARNING <- "#FF8C00"
DSN_DANGER <- "#E52207"
DSN_INK <- "#333333"
DSN_INK_SOFT <- "#555555"
DSN_GRID <- "#F0F0F0"
DSN_AXIS <- "#CCCCCC"
DSN_BG <- "#FFFFFF"

#' Paleta de séries DSGov (até 4 categorias)
dsn_palette <- function(n = 4) {
  # Mesma família do host / Vega multi-série (DSGov)
  cols <- c("#005C00", "#269126", "#4DA34D", "#8FCB86", "#C8E6C4")
  rep(cols, length.out = max(1L, as.integer(n)))
}

#' Tema institucional claro — fundo branco, eixos legíveis
theme_dsn <- function(base_size = 13, base_family = "sans") {
  # Rawline pode não existir no container; sans = fallback seguro
  ggplot2::theme_minimal(base_size = base_size, base_family = base_family) +
    ggplot2::theme(
      plot.background = ggplot2::element_rect(fill = DSN_BG, color = NA),
      panel.background = ggplot2::element_rect(fill = DSN_BG, color = NA),
      panel.grid.major = ggplot2::element_line(color = DSN_GRID, linewidth = 0.4),
      panel.grid.minor = ggplot2::element_blank(),
      axis.line = ggplot2::element_line(color = DSN_AXIS, linewidth = 0.4),
      axis.ticks = ggplot2::element_line(color = DSN_AXIS),
      axis.title = ggplot2::element_text(color = DSN_INK, face = "bold", size = base_size),
      axis.text = ggplot2::element_text(color = DSN_INK_SOFT, size = base_size - 1),
      plot.title = ggplot2::element_text(
        color = DSN_INK,
        face = "bold",
        size = base_size + 2,
        hjust = 0,
        margin = ggplot2::margin(b = 8)
      ),
      plot.subtitle = ggplot2::element_text(color = DSN_INK_SOFT, size = base_size - 1, hjust = 0),
      legend.background = ggplot2::element_rect(fill = DSN_BG, color = NA),
      legend.title = ggplot2::element_text(color = DSN_INK, face = "bold"),
      legend.text = ggplot2::element_text(color = DSN_INK_SOFT),
      strip.background = ggplot2::element_rect(fill = DSN_BG, color = DSN_AXIS),
      strip.text = ggplot2::element_text(color = DSN_INK, face = "bold")
    )
}

#' Formata inteiro com separador de milhar
dsn_fmt <- function(x) {
  format(round(as.numeric(x)), big.mark = ",", scientific = FALSE, trim = TRUE)
}

#' Labels compactos de eixo (evita sobreposição em cards estreitos)
dsn_fmt_axis <- function(x) {
  x <- as.numeric(x)
  ifelse(
    is.na(x),
    "",
    ifelse(
      abs(x) >= 1e6,
      paste0(format(round(x / 1e6, 1), nsmall = 0, trim = TRUE), "M"),
      ifelse(
        abs(x) >= 1e3,
        paste0(format(round(x / 1e3), nsmall = 0, trim = TRUE), "k"),
        as.character(round(x))
      )
    )
  )
}
