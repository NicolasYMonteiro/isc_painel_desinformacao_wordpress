# DSN Dashboard (WordPress plugin)

Plugin `dsn-dashboard` — shortcode `[dsn_dashboard page="tema"|"plataforma"]` e `[dsn_landing]`.

## Ativação

1. Em WP Admin → Plugins → ative **DSN Dashboard**.
2. Páginas `/inicio/`, `/por-tema/` e `/por-plataforma/` são criadas na ativação (home = início).
3. `/por-plataforma/` redireciona para `/por-tema/` (único embed = Kibana público).

## Variáveis / constantes

| Var / define | Default | Uso |
|--------------|---------|-----|
| `DSN_KIBANA_PUBLIC_URL` | `https://isc.metodosdigitais.org` | Base do iframe do space `/s/public` |
| `DSN_SHINY_URL` | _(vazio)_ | Opcional; não usado no deploy InfinityFree |

Em `wp-config.php`: `define('DSN_KIBANA_PUBLIC_URL', 'https://isc.metodosdigitais.org');`

Demo local Docker: ver `docker/README.md` e, se precisar do proxy antigo, `node scripts/kibana-embed-proxy.mjs`.

## Testes manuais

- `TEST-006` shortcode renderiza `.dsn-dashboard`
- `TEST-008` carrossel teclado + sem scroll
- `?dsn_force_error=1` → estado error (TEST-016)
- `?dsn_empty=1` → slide 4 empty na página tema (TEST-017)

## TASK-019

Auth de embeds em produção: **Won't** neste incremento.
