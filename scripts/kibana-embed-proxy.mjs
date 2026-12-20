/**
 * Proxy local do Kibana remoto (space public + fallback .env).
 * Injeta a sessão no iframe do WordPress em http://localhost:5602.
 */
import http from 'node:http';
import https from 'node:https';
import zlib from 'node:zlib';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const UPSTREAM = 'isc.metodosdigitais.org';
const PORT = 5602;
const PUBLIC_ORIGIN = `http://localhost:${PORT}`;
const UPSTREAM_ORIGIN = `https://${UPSTREAM}`;
const MAX_REWRITE = 40 * 1024 * 1024;
/** Proxy local de demo: aceita a cadeia TLS do host remoto sem CA intermediária no Node. */
const tlsAgent = new https.Agent({ rejectUnauthorized: false, keepAlive: true });

const jar = new Map();

function loadCreds() {
  try {
    const raw = readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', '.env'), 'utf8').replace(/^\uFEFF/, '');
    const user = raw.match(/^user=(.*)$/m)?.[1]?.trim() ?? '';
    const pass = raw.match(/^senha=(.*)$/m)?.[1]?.trim() ?? '';
    if (user && pass) return { user, pass };
  } catch {
    /* .env opcional quando o anônimo basta */
  }
  return null;
}

function storeCookies(setCookie) {
  const list = Array.isArray(setCookie) ? setCookie : setCookie ? [setCookie] : [];
  for (const line of list) {
    const pair = String(line).split(';', 1)[0];
    const eq = pair.indexOf('=');
    if (eq > 0) jar.set(pair.slice(0, eq).trim(), pair.slice(eq + 1).trim());
  }
}

function cookieHeader() {
  return [...jar.entries()].map(([key, value]) => `${key}=${value}`).join('; ');
}

function upstream(method, path, { headers = {}, body = null } = {}) {
  return new Promise((resolve, reject) => {
    const reqHeaders = {
      ...headers,
      host: UPSTREAM,
      'accept-encoding': 'identity',
    };
    const cookie = cookieHeader();
    if (cookie) reqHeaders.cookie = cookie;
    else delete reqHeaders.cookie;
    if (body) reqHeaders['content-length'] = Buffer.byteLength(body);
    else delete reqHeaders['content-length'];

    const req = https.request(
      { hostname: UPSTREAM, port: 443, method, path, headers: reqHeaders, agent: tlsAgent },
      (res) => {
        const chunks = [];
        res.on('data', (chunk) => chunks.push(chunk));
        res.on('end', () => {
          storeCookies(res.headers['set-cookie']);
          resolve({
            status: res.statusCode || 0,
            headers: res.headers,
            body: Buffer.concat(chunks),
          });
        });
      }
    );
    req.on('error', reject);
    req.setTimeout(60000, () => req.destroy(new Error('timeout upstream')));
    if (body) req.write(body);
    req.end();
  });
}

function describeUpstreamFailure(res) {
  const body = res.body.toString('utf8', 0, 400);
  if (/Web Filter Violation/i.test(body)) {
    return 'bloqueado por Web Filter da rede (isc.metodosdigitais.org inacessível daqui)';
  }
  const snippet = body.replace(/\s+/g, ' ').slice(0, 160);
  return snippet ? `HTTP ${res.status} · ${snippet}` : `HTTP ${res.status}`;
}

async function loginOnce(payload, label) {
  jar.clear();
  const res = await upstream('POST', '/internal/security/login', {
    headers: {
      'content-type': 'application/json',
      'kbn-xsrf': 'true',
      'kbn-version': '8.17.3',
    },
    body: JSON.stringify(payload),
  });
  if (res.status === 200 && jar.has('sid')) {
    console.log(`login ok (${label})`);
    return true;
  }
  console.log(`login falhou (${label}): ${describeUpstreamFailure(res)}`);
  return false;
}

async function login() {
  // Preferir basic do .env: o space nm---space-de-testes não é acessível ao anonymous1.
  const creds = loadCreds();
  if (creds) {
    const basicOk = await loginOnce(
      {
        providerType: 'basic',
        providerName: 'basic1',
        currentURL: '/s/nm---space-de-testes/app/home',
        params: { username: creds.user, password: creds.pass },
      },
      'basic1/.env'
    );
    if (basicOk) return;
  }

  const anonOk = await loginOnce(
    {
      providerType: 'anonymous',
      providerName: 'anonymous1',
      currentURL: '/s/public/app/dashboards',
    },
    'anonymous'
  );
  if (anonOk) return;

  throw new Error('login falhou (basic1/.env e anonymous1)');
}

function rewriteText(buf) {
  return Buffer.from(
    buf
      .toString('utf8')
      .replaceAll(`${UPSTREAM_ORIGIN}`, PUBLIC_ORIGIN)
      .replaceAll(`https:\\/\\/${UPSTREAM}`, PUBLIC_ORIGIN.replaceAll('/', '\\/'))
  );
}

function shouldRewrite(contentType, length) {
  if (length > MAX_REWRITE) return false;
  return /text\/html|javascript|json|text\/plain|xml/i.test(contentType || '');
}

function sendUpstream(clientRes, upstreamRes) {
  const headers = { ...upstreamRes.headers };
  delete headers['set-cookie'];
  delete headers['content-encoding'];
  delete headers['transfer-encoding'];
  delete headers['content-length'];
  delete headers.connection;
  if (headers.location) {
    headers.location = String(headers.location).replaceAll(UPSTREAM_ORIGIN, PUBLIC_ORIGIN);
  }
  const type = String(headers['content-type'] || '');
  let body = upstreamRes.body;
  if (shouldRewrite(type, body.length)) body = rewriteText(body);
  headers['content-length'] = body.length;
  clientRes.writeHead(upstreamRes.status, headers);
  clientRes.end(body);
}

async function forward(method, path, headers, body, attempt = 0) {
  const res = await upstream(method, path, { headers, body });
  const location = String(res.headers.location || '');
  const needsAuth = res.status === 401 || (res.status >= 300 && res.status < 400 && location.includes('/login'));
  if (needsAuth && attempt < 1) {
    await login();
    return forward(method, path, headers, body, attempt + 1);
  }
  return res;
}

function decodeBody(buf, encoding) {
  const enc = String(encoding || '');
  if (enc.includes('gzip')) return zlib.gunzipSync(buf);
  if (enc.includes('br')) return zlib.brotliDecompressSync(buf);
  if (enc.includes('deflate')) return zlib.inflateSync(buf);
  return buf;
}

function proxyRequest(method, path, headers, body, clientRes, attempt = 0) {
  const reqHeaders = { ...headers, host: UPSTREAM };
  delete reqHeaders.connection;
  delete reqHeaders['proxy-connection'];
  const cookie = cookieHeader();
  if (cookie) reqHeaders.cookie = cookie;
  else delete reqHeaders.cookie;
  if (body) reqHeaders['content-length'] = Buffer.byteLength(body);
  else delete reqHeaders['content-length'];

  const req = https.request(
    { hostname: UPSTREAM, port: 443, method, path, headers: reqHeaders, agent: tlsAgent },
    (res) => {
      storeCookies(res.headers['set-cookie']);
      const location = String(res.headers.location || '');
      const needsAuth = res.statusCode === 401 || (res.statusCode >= 300 && res.statusCode < 400 && location.includes('/login'));
      if (needsAuth && attempt < 1) {
        res.resume();
        login()
          .then(() => proxyRequest(method, path, headers, body, clientRes, attempt + 1))
          .catch((error) => {
            if (!clientRes.headersSent) {
              clientRes.writeHead(502, { 'content-type': 'text/plain; charset=utf-8' });
              clientRes.end('proxy indisponivel');
            }
            console.log(`relogin erro: ${error.message}`);
          });
        return;
      }

      const type = String(res.headers['content-type'] || '');
      if (/text\/html/i.test(type)) {
        const chunks = [];
        res.on('data', (chunk) => chunks.push(chunk));
        res.on('end', () => {
          let buf = decodeBody(Buffer.concat(chunks), res.headers['content-encoding']);
          buf = rewriteText(buf);
          const out = { ...res.headers };
          delete out['set-cookie'];
          delete out['content-encoding'];
          delete out['transfer-encoding'];
          delete out['content-length'];
          delete out.connection;
          if (out.location) out.location = String(out.location).replaceAll(UPSTREAM_ORIGIN, PUBLIC_ORIGIN);
          out['content-length'] = buf.length;
          clientRes.writeHead(res.statusCode || 502, out);
          clientRes.end(buf);
        });
        return;
      }

      const out = { ...res.headers };
      delete out['set-cookie'];
      delete out['transfer-encoding'];
      delete out.connection;
      if (out.location) out.location = String(out.location).replaceAll(UPSTREAM_ORIGIN, PUBLIC_ORIGIN);
      clientRes.writeHead(res.statusCode || 502, out);
      res.pipe(clientRes);
    }
  );
  req.on('error', (error) => {
    console.log(`proxy erro: ${error.message} ${path.slice(0, 80)}`);
    if (!clientRes.headersSent) {
      clientRes.writeHead(502, { 'content-type': 'text/plain; charset=utf-8' });
      clientRes.end('proxy indisponivel');
    }
  });
  req.setTimeout(120000, () => req.destroy(new Error('timeout upstream')));
  if (body) req.write(body);
  req.end();
}

let reqSeq = 0;
const server = http.createServer((req, res) => {
  const chunks = [];
  const id = ++reqSeq;
  const started = Date.now();
  const path = req.url || '/';
  if (id <= 8 || id % 25 === 0) console.log('>', id, req.method, path.slice(0, 120));
  req.on('data', (chunk) => chunks.push(chunk));
  req.on('end', () => {
    const body = Buffer.concat(chunks);
    proxyRequest(req.method || 'GET', path, req.headers, body.length ? body : null, res);
    res.on('finish', () => {
      if (id <= 8 || id % 25 === 0) console.log('<', id, res.statusCode, `${Date.now() - started}ms`);
    });
  });
});

await login();
server.listen(PORT, '127.0.0.1', () => {
  console.log(`proxy em ${PUBLIC_ORIGIN}`);
});
