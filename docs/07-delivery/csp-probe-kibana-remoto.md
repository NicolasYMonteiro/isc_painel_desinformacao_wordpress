# Probe CSP / framing — Kibana remoto

**Data:** 2026-11-08  
**Host:** `https://isc.metodosdigitais.org`

## Headers relevantes

| Endpoint | Status | `frame-ancestors` | `X-Frame-Options` |
|----------|--------|-------------------|-------------------|
| `/s/public/app/dashboards` | 302 → `/login?next=...` | `'self' *` | ausente |
| `/login` | 200 | `'self' *` | ausente |

CSP completo (amostra):

```
script-src 'report-sample' 'self';
worker-src 'report-sample' 'self' blob:;
style-src 'report-sample' 'self' 'unsafe-inline';
frame-ancestors 'self' *
```

## Veredito framing

**GO** — `frame-ancestors 'self' *` permite embed a partir de qualquer origem (incluindo InfinityFree).

## Sessão / anônimo

- Acesso não autenticado a `/s/public/app/dashboards` redireciona para `/login`.
- Em produção sem proxy local (`:5602`), o iframe abre a tela de login do Elastic; o provider `anonymous1` precisa estar disponível para o visitante (clique ou auto-redirect).
- O proxy de demo (`scripts/kibana-embed-proxy.mjs`) injeta a sessão anônima no lado servidor — **não** roda no InfinityFree.

## Implicação para o deploy

Seguir embed HTTPS direto em `https://isc.metodosdigitais.org`. Framing não é bloqueador; a UX do login anônimo no iframe será validada no smoke (Etapa 3).
