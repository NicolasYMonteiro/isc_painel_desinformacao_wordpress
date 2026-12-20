# Runbook — Deploy InfinityFree (landing + painel público)

**URL pública:** https://isc-painel-dsn.infinityfreeapp.com/  
**Conta hosting:** `if0_43389080`  
**Data:** 2026-11-08

## Arquitetura em produção

```
Visitante → InfinityFree WordPress (plugin dsn-dashboard)
         → iframe HTTPS → https://isc.metodosdigitais.org/s/public/...
         → provider Kibana anonymous1
```

- **Não** há Kibana Docker (`:5601`), proxy local (`:5602`), Elasticsearch nem Shiny neste deploy.
- Único dashboard embutido: `24331f4b-fd96-4f9f-a870-83e800d82826` (1º carrossel / landing).
- `/por-plataforma/` redireciona 302 para `/por-tema/`.

## Variável / constante

| Nome | Default |
|------|---------|
| `DSN_KIBANA_PUBLIC_URL` | `https://isc.metodosdigitais.org` |

Opcional em `wp-config.php` (acima de `/* That's all, stop editing! */`):

```php
define('DSN_KIBANA_PUBLIC_URL', 'https://isc.metodosdigitais.org');
```

## Publicação (resumo)

1. Conta InfinityFree + hosting free com subdomínio `*.infinityfreeapp.com`.
2. Softaculous → WordPress (HTTPS) no htdocs.
3. Upload FTP do plugin `wp-content/plugins/dsn-dashboard/` (host `ftpupload.net`, user da conta).
4. Ativar **DSN Dashboard** em Plugins.
5. Permalinks: **Nome do post** (`/%postname%/`).
6. Home = página `inicio` com `[dsn_landing]` (criada na ativação).

Pacote local de referência: `dist/dsn-dashboard.zip`.

## Admin WordPress

- URL: https://isc-painel-dsn.infinityfreeapp.com/wp-admin/
- Usuário criado no Softaculous: `dsnadmin`
- **Altere a senha** em Usuários → Perfil após o primeiro acesso (não versionar senhas neste repositório).

## Dev local (opcional)

- Compose: `docker/README.md` (ES + Kibana local + Shiny).
- Proxy antigo (só máquina local): `node scripts/kibana-embed-proxy.mjs` → `localhost:5602`.
- Em produção o plugin **não** usa mais `localhost:5602`; aponta direto ao Kibana ISC.

## Smoke checklist

| Item | Esperado |
|------|----------|
| `/` | Landing completa; menu PAINEL → `#painel` |
| Iframe `#painel` | `https://isc.metodosdigitais.org/s/public/.../24331f4b-...` (sem localhost) |
| `/por-tema/` | Mesmo dashboard, chrome institucional |
| `/por-plataforma/` | Redirect → `/por-tema/` |
| Login WP | Não exigido para ver landing/painel |

## Probe CSP (Etapa 0)

Ver [`csp-probe-kibana-remoto.md`](csp-probe-kibana-remoto.md): `frame-ancestors 'self' *` → framing **GO**.

O iframe usa `?auth_provider_hint=anonymous1` **antes** do `#` para o Kibana autenticar o guest sem clique em “Continue as Guest” ([docs Elastic](https://www.elastic.co/guide/en/kibana/current/kibana-authentication.html)). Se ainda falhar cookies cross-site, o admin do Kibana precisa de `xpack.security.sameSiteCookies: "None"`.

---

# Relatório das atividades

## Etapa 0 — CSP / framing

- Headers em `isc.metodosdigitais.org`: `Content-Security-Policy` com `frame-ancestors 'self' *`; sem `X-Frame-Options`.
- Veredito: **GO** para embed cross-origin a partir do InfinityFree.
- Provider `anonymous1` (“Continue as Guest”) listado em `/internal/security/login_state`.

## Etapa 1 — Plugin

- `public_space_embed()` / base pública via `DSN_KIBANA_PUBLIC_URL` (default HTTPS ISC).
- Removidos embeds de mosaico local `:5601` do caminho institucional.
- Redirect `/por-plataforma/` → `/por-tema/` em `DSN_Pages`.
- Defaults JS alinhados ao Kibana público.

## Etapa 2 — InfinityFree

- Site: https://isc-painel-dsn.infinityfreeapp.com/
- WordPress instalado (Softaculous, HTTPS).
- Plugin `dsn-dashboard` enviado por FTP e **ativado**.
- Permalinks configurados para `/%postname%/`.

## Etapa 3 — QA (smoke)

| Teste | Resultado |
|-------|-----------|
| Landing `/` carrega seções + nav | PASS |
| PAINEL → `#painel` | PASS |
| Iframe = Kibana remoto `24331f4b-…` | PASS |
| Sem `localhost:5601` / `:5602` | PASS |
| `/por-tema/` com dashboard público | PASS |
| `/por-plataforma/` → `/por-tema/` | PASS |
| Acesso público sem login WP | PASS (admin bar só se logado) |

---

# Limitações e recomendações

1. **InfinityFree:** sem SSH/cron/Node; limites de CPU/PHP; DNS de subdomínio novo pode demorar (aviso de até 72 h); ads no painel do host (não no site).
2. **Kibana anônimo no iframe:** framing liberado; se o visitante ver a tela de login do Elastic, usar “Continue as Guest”. Para UX sem clique, manter sessões anônimas estáveis no space `/s/public` ou (futuro) proxy same-origin fora do InfinityFree.
3. **`/por-plataforma/`:** não oferece mais mosaicos locais; só redirect. Restaurar exige IDs públicos no Elastic + URLs remotas.
4. **Janela `_g`:** Nov–Dez/2025 hardcoded no plugin — revisar quando o recorte de dados mudar.
5. **W3 Total Cache** veio ativo no Softaculous — após atualizar o plugin, purgar cache no admin.
6. **Segurança:** trocar senha `dsnadmin`; não commitatar FTP/WP secrets; HTTPS já usado no Softaculous.
7. **Alternativa futura:** se o anônimo direto for insuficiente, host com Node/PHP proxy (ex. Oracle Always Free) — fora deste go-live.
