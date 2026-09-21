# MOD-SHINY — ggplot2 + theme_dsn (TASK-V11 tema claro)
library(shiny)
library(ggplot2)

source("/srv/shiny-server/dsn/theme_dsn.R", local = TRUE)

seed_path <- "/data/seed/shiny_seed.csv"

load_raw <- function() {
  if (file.exists(seed_path)) {
    raw <- read.csv(seed_path, stringsAsFactors = FALSE)
    if (all(c("platform", "engagement_count") %in% names(raw))) {
      return(raw)
    }
  }
  set.seed(42)
  platforms <- c("WhatsApp", "Facebook", "Instagram", "YouTube")
  themes <- c("eleicao", "vacinas", "economia", "saude")
  years <- 2021:2024
  n <- 800
  data.frame(
    platform = sample(platforms, n, replace = TRUE),
    theme = sample(themes, n, replace = TRUE),
    engagement_count = as.integer(runif(n, 80, 420)),
    year = sample(years, n, replace = TRUE),
    stringsAsFactors = FALSE
  )
}

agg_platform <- function(df) {
  out <- aggregate(engagement_count ~ platform, data = df, FUN = sum)
  out <- out[order(out$engagement_count, decreasing = TRUE), ]
  out$platform <- factor(out$platform, levels = rev(out$platform))
  out
}

agg_yearly <- function(df) {
  if (!"year" %in% names(df)) {
    return(data.frame(year = integer(), mencoes = numeric()))
  }
  out <- aggregate(engagement_count ~ year, data = df, FUN = sum)
  names(out)[names(out) == "engagement_count"] <- "mencoes"
  out <- out[order(out$year), ]
  out$year <- as.integer(out$year)
  out
}

agg_theme <- function(df, top_n = 8) {
  if (!"theme" %in% names(df)) {
    return(data.frame(theme = character(), mencoes = numeric()))
  }
  out <- aggregate(engagement_count ~ theme, data = df, FUN = sum)
  names(out)[names(out) == "engagement_count"] <- "mencoes"
  out <- out[order(out$mencoes, decreasing = TRUE), ]
  if (nrow(out) > top_n) {
    out <- out[seq_len(top_n), ]
  }
  out$theme <- factor(out$theme, levels = out$theme)
  out
}

plot_platform_bars <- function(df) {
  agg <- agg_platform(df)
  ggplot(agg, aes(x = engagement_count, y = platform)) +
    geom_col(fill = DSN_PRIMARY, width = 0.72) +
    geom_text(
      aes(label = dsn_fmt(engagement_count)),
      hjust = -0.1,
      color = DSN_INK,
      size = 3.8,
      fontface = "bold"
    ) +
    scale_x_continuous(
      expand = expansion(mult = c(0, 0.22)),
      labels = dsn_fmt
    ) +
    coord_cartesian(clip = "off") +
    labs(
      title = "Por plataforma",
      subtitle = "Engajamento (soma)",
      x = "Menções",
      y = "Plataforma"
    ) +
    theme_dsn() +
    theme(plot.margin = margin(8, 28, 8, 8))
}

plot_yearly_line <- function(df) {
  agg <- agg_yearly(df)
  if (!nrow(agg)) {
    return(
      ggplot() +
        annotate("text", x = 0.5, y = 0.5, label = "Sem série anual", color = DSN_INK_SOFT) +
        theme_dsn() +
        labs(title = "Evolução anual", x = "Ano", y = "Menções")
    )
  }
  ggplot(agg, aes(x = year, y = mencoes)) +
    geom_line(color = DSN_PRIMARY, linewidth = 1.1) +
    geom_point(color = DSN_PRIMARY, size = 3.2) +
    geom_text(
      aes(label = dsn_fmt(mencoes)),
      vjust = -1,
      size = 3.6,
      color = DSN_INK,
      fontface = "bold"
    ) +
    scale_x_continuous(breaks = agg$year) +
    scale_y_continuous(
      labels = dsn_fmt,
      expand = expansion(mult = c(0.05, 0.2))
    ) +
    coord_cartesian(clip = "off") +
    labs(
      title = "Evolução anual",
      subtitle = "Total de menções por ano",
      x = "Ano",
      y = "Menções"
    ) +
    theme_dsn() +
    theme(plot.margin = margin(12, 12, 8, 8))
}

plot_theme_bars <- function(df) {
  agg <- agg_theme(df, top_n = 8)
  if (!nrow(agg)) {
    return(
      ggplot() +
        annotate("text", x = 0.5, y = 0.5, label = "Sem temas", color = DSN_INK_SOFT) +
        theme_dsn() +
        labs(title = "Menções por tema", x = "Menções", y = "Tema")
    )
  }
  n <- nrow(agg)
  agg$theme <- factor(agg$theme, levels = rev(levels(agg$theme)))
  ggplot(agg, aes(x = mencoes, y = theme, fill = theme)) +
    geom_col(width = 0.72, show.legend = FALSE) +
    geom_text(
      aes(label = dsn_fmt(mencoes)),
      hjust = -0.1,
      size = 3.2,
      color = DSN_INK,
      fontface = "bold"
    ) +
    scale_fill_manual(values = dsn_palette(n)) +
    scale_x_continuous(
      labels = dsn_fmt,
      expand = expansion(mult = c(0, 0.22))
    ) +
    coord_cartesian(clip = "off") +
    labs(
      title = "Menções por tema",
      subtitle = "Top 8 temas monitorados",
      x = "Menções",
      y = "Tema"
    ) +
    theme_dsn() +
    theme(plot.margin = margin(8, 28, 8, 8))
}

ui <- fluidPage(
  tags$head(tags$style(HTML(sprintf("
    html, body {
      background: %s !important;
      color: %s;
      font-family: Rawline, Raleway, Open Sans, system-ui, sans-serif;
      margin: 0;
      padding: 12px 16px 20px;
    }
    .container-fluid { max-width: 100%%; padding-left: 0; padding-right: 0; }
    .dsn-shiny-title {
      color: %s;
      font-size: 18px;
      font-weight: 700;
      margin: 0 0 4px;
      border-left: 4px solid %s;
      padding-left: 10px;
    }
    .dsn-shiny-lead {
      color: %s;
      font-size: 13px;
      margin: 0 0 14px;
      padding-left: 14px;
    }
    .dsn-plot-wrap {
      background: %s;
      border: 1px solid #E6E6E6;
      border-radius: 4px;
      padding: 6px 8px 4px;
      margin-bottom: 8px;
      min-height: 420px;
    }
    .dsn-plot-wrap .shiny-plot-output,
    .dsn-plot-wrap .shiny-plot-output img {
      width: 100%% !important;
      max-width: 100%%;
      height: 400px !important;
    }
  ", DSN_BG, DSN_INK, DSN_INK, DSN_PRIMARY, DSN_INK_SOFT, DSN_BG)))),
  div(
    class = "dsn-shiny-title",
    "Visualizações R — painel de desinformação"
  ),
  p(class = "dsn-shiny-lead", "Gráficos ggplot2 com tema claro DSGov (dados fictícios)."),
  fluidRow(
    column(4, div(class = "dsn-plot-wrap", plotOutput("plot_platform", height = "400px", width = "100%"))),
    column(4, div(class = "dsn-plot-wrap", plotOutput("plot_yearly", height = "400px", width = "100%"))),
    column(4, div(class = "dsn-plot-wrap", plotOutput("plot_theme", height = "400px", width = "100%")))
  )
)

server <- function(input, output, session) {
  df <- load_raw()

  output$plot_platform <- renderPlot({
    plot_platform_bars(df)
  }, res = 120, bg = DSN_BG)

  output$plot_yearly <- renderPlot({
    plot_yearly_line(df)
  }, res = 120, bg = DSN_BG)

  output$plot_theme <- renderPlot({
    plot_theme_bars(df)
  }, res = 120, bg = DSN_BG)
}

shinyApp(ui, server)
