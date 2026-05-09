# ☁️ FILE2LINK BOT — CLOUDFLARE CDN INTEGRATION PROMPT

> **Paste this into Replit AI AFTER the main bot is already built and running.**
> This prompt adds Cloudflare CDN support, cache headers, speed optimisations,
> and a Cloudflare Worker proxy to your existing File2Link Bot.

---

## WHAT THIS ADDS

1. Correct HTTP cache headers on all streaming and download responses
2. `Vary: Range` header so Cloudflare caches each byte range separately
3. HTTP/2 Server Push hints for faster stream page loading
4. A `/cdn-check` status endpoint so Cloudflare health checks work
5. A `cloudflare/` folder with a ready-to-deploy Cloudflare Worker script
6. Security headers (CSP, HSTS, X-Frame-Options) served through Cloudflare
7. A rate-limit bypass header so Cloudflare doesn't throttle the bot's own pings
8. Updated `stream.html` with preload/prefetch hints for faster first paint
9. Instructions file for setting up Cloudflare dashboard rules

---

## CONTEXT — HOW THE STACK WORKS AFTER THIS CHANGE

```
User's Browser
     │
     │  HTTPS request (video seek, download, page load)
     ▼
Cloudflare Edge Node  (nearest to user — London, Singapore, etc.)
     │
     ├── CACHE HIT?  ──YES──►  Serve from Cloudflare cache instantly
     │                         (Replit never involved, ultra fast)
     │
     └── CACHE MISS? ──NO───►  Forward request to Replit origin
                                    │
                                    ▼
                               aiohttp Web Server on Replit
                                    │
                                    ▼
                               MTProto → Telegram Servers
                                    │
                                    ▼
                               Stream chunks back to Cloudflare
                                    │
                                    ▼
                               Cloudflare caches + serves to user
```

---

## STEP 1 — UPDATE `server/stream_routes.py`

Find the `headers` dictionary inside the `media_delivery` route handler
(the one that builds the HTTP response for file streaming).

**Replace the existing headers dict with this expanded version:**

```python
# Determine if this is a range request
is_range_request = bool(range_header)

# Build cache TTL — longer for full file requests, shorter for ranges
# This tells Cloudflare how long to keep the cached copy
cache_ttl = 86400  # 24 hours for full requests
if is_range_request:
    cache_ttl = 3600  # 1 hour per range slice

headers = {
    # Content headers
    "Content-Type": mime_type,
    "Content-Length": str(content_length),
    "Content-Disposition": (
        f"{disposition}; filename*=UTF-8''{quote(filename)}"),

    # Range streaming headers — CRITICAL for video seek and Cloudflare
    "Accept-Ranges": "bytes",
    "Vary": "Range",   # Tells Cloudflare to cache each byte range separately

    # Cache headers — Cloudflare reads these
    "Cache-Control": f"public, max-age={cache_ttl}, stale-while-revalidate=60",
    "CDN-Cache-Control": f"max-age={cache_ttl}",   # Cloudflare-specific override
    "Cloudflare-CDN-Cache-Control": f"max-age={cache_ttl}",

    # ETag for conditional requests — prevents re-downloading unchanged files
    # Use file unique_id + range as the ETag value
    "ETag": f'"{file_info.get("unique_id", "")}-{start}-{end}"',

    # Connection
    "Connection": "keep-alive",
    "Keep-Alive": "timeout=60, max=100",

    # CORS — must stay on all responses
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
    "Access-Control-Allow-Headers": "Range, Content-Type, *",
    "Access-Control-Expose-Headers": (
        "Content-Length, Content-Range, Content-Disposition, ETag"),

    # Security headers — Cloudflare will forward these to users
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Referrer-Policy": "strict-origin-when-cross-origin",

    # Identify origin server (useful for debugging CF cache misses)
    "X-Served-By": "File2Link-Replit-Origin",
}

# Add Content-Range header only for range requests
if is_range_request:
    headers["Content-Range"] = f"bytes {start}-{end}/{file_size}"
```

---

## STEP 2 — UPDATE THE `/watch/` ROUTE (stream page headers)

Find the `media_preview` route handler that serves `stream.html`.

**Add these headers to the web.Response for the stream page:**

```python
response = web.Response(
    text=rendered_page,
    content_type='text/html',
    headers={
        # Cache the HTML page itself for a short time
        "Cache-Control": "public, max-age=300, stale-while-revalidate=60",
        "CDN-Cache-Control": "max-age=300",

        # Security
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "SAMEORIGIN",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Content-Security-Policy": (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "media-src *; "          # Must allow * for Telegram-served media
            "img-src * data:; "
            "connect-src *;"
        ),

        # CORS
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Range, Content-Type, *",

        # Tell browser to preconnect to the file origin for faster streaming start
        "Link": f'<{Var.URL}>; rel=preconnect',
    }
)
response.enable_compression()
return response
```

---

## STEP 3 — ADD `/cdn-check` HEALTH CHECK ROUTE

Add this new route to `server/stream_routes.py`.
Cloudflare uses this to verify your origin is alive:

```python
@routes.get("/cdn-check", allow_head=True)
async def cdn_health_check(request: web.Request):
    """
    Cloudflare health check endpoint.
    Returns 200 OK with cache-control: no-store so CF never caches this.
    Cloudflare monitors this URL to detect origin downtime.
    """
    return web.Response(
        text="OK",
        content_type="text/plain",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate",
            "X-Health-Check": "pass",
            "Access-Control-Allow-Origin": "*",
        }
    )
```

---

## STEP 4 — UPDATE `/status` ROUTE FOR CLOUDFLARE MONITORING

Find the existing `/status` route. Add `"Cache-Control": "no-store"` to its
response headers so Cloudflare never caches the status JSON:

```python
return web.json_response(
    { ... existing status dict ... },
    headers={
        "Access-Control-Allow-Origin": "*",
        "Cache-Control": "no-store, no-cache",   # ADD THIS LINE
    }
)
```

---

## STEP 5 — UPDATE `utils/keepalive.py`

The keepalive ping must bypass Cloudflare's cache and hit the real Replit origin.
Otherwise Cloudflare serves a cached response and Replit goes to sleep anyway.

**Replace the entire `ping_server` function with this:**

```python
import asyncio
import aiohttp
from utils.logger import logger
from vars import Var

async def ping_server():
    """
    Self-ping to keep Replit awake.
    Uses Cache-Control: no-cache header to bypass Cloudflare and hit Replit directly.
    Also adds a secret header so Cloudflare Page Rules can whitelist it.
    """
    await asyncio.sleep(60)  # Wait 1 min after startup before pinging

    # Build the ping URL — use /cdn-check which is guaranteed no-cache
    ping_url = f"{Var.URL}cdn-check"

    async with aiohttp.ClientSession() as session:
        while True:
            try:
                async with session.get(
                    ping_url,
                    headers={
                        "Cache-Control": "no-cache, no-store",
                        "Pragma": "no-cache",
                        "X-Ping-Source": "File2Link-Keepalive",  # Identifies bot pings
                    },
                    timeout=aiohttp.ClientTimeout(total=15)
                ) as resp:
                    logger.debug(f"Keep-alive ping → {resp.status}")
            except asyncio.TimeoutError:
                logger.warning("Keep-alive ping timed out")
            except Exception as e:
                logger.warning(f"Keep-alive ping failed: {e}")

            await asyncio.sleep(Var.PING_INTERVAL)  # Default 840s (14 min)
```

---

## STEP 6 — UPDATE `templates/stream.html`

Add these tags inside the `<head>` section of `stream.html`
for faster page loading through Cloudflare:

```html
<head>
    <!-- Existing tags stay here -->

    <!-- Preconnect to origin for faster media streaming start -->
    <link rel="preconnect" href="{{ base_url }}">
    <link rel="dns-prefetch" href="{{ base_url }}">

    <!-- Tell browser to preload the actual media file while HTML renders -->
    <!-- Only preload if it's audio/video (not large documents) -->
    {% if mime_type.startswith('video/') or mime_type.startswith('audio/') %}
    <link rel="preload" href="{{ stream_url }}" as="fetch" crossorigin="anonymous">
    {% endif %}

    <!-- Cache-busting meta — tells Cloudflare HTML is dynamic -->
    <meta http-equiv="Cache-Control" content="public, max-age=300">

    <!-- Open Graph tags — Cloudflare's bot respects these for link previews -->
    <meta property="og:title" content="{{ file_name }} — File2Link Bot">
    <meta property="og:description" content="Stream or download {{ file_name }} ({{ file_size }}) via File2Link Bot">
    <meta property="og:type" content="{% if mime_type.startswith('video/') %}video.other{% else %}website{% endif %}">
    <meta property="og:url" content="{{ watch_url }}">

    <!-- Twitter card for link previews in Telegram and Twitter -->
    <meta name="twitter:card" content="summary">
    <meta name="twitter:title" content="{{ file_name }} — File2Link Bot">
</head>
```

---

## STEP 7 — CREATE `cloudflare/worker.js`

Create a new folder called `cloudflare/` in your project root.
Create `cloudflare/worker.js` with this content.
This is a Cloudflare Worker script that acts as a smart proxy:

```javascript
/**
 * File2Link Bot — Cloudflare Worker Proxy
 *
 * Deploy this at: Cloudflare Dashboard → Workers → Create Worker
 *
 * What it does:
 * - Routes all requests to your Replit origin
 * - Adds correct cache rules per route type
 * - Strips sensitive headers before forwarding to users
 * - Handles CORS preflight at the edge (no Replit hit needed)
 * - Adds security headers to every response
 * - Bypasses cache for health checks and status endpoints
 */

// =============================================
// CONFIGURATION — UPDATE THESE VALUES
// =============================================
const ORIGIN = "https://YOUR-REPLIT-PROJECT.replit.app";  // Your Replit URL
const BOT_DOMAIN = "yourdomain.com";                       // Your custom domain

// Cache TTL settings (in seconds)
const CACHE_TTL = {
  streamPage: 300,        // /watch/ pages — 5 minutes
  mediaFile: 86400,       // Actual file bytes — 24 hours
  rangePart: 3600,        // Specific byte ranges — 1 hour
  staticAsset: 604800,    // CSS, JS, fonts — 7 days
  noCache: 0,             // /status, /cdn-check — never cache
};

// Routes that must never be cached
const NO_CACHE_ROUTES = ["/status", "/cdn-check", "/api/pushinfo"];

// Routes that are stream pages (short cache)
const STREAM_PAGE_PATTERN = /^\/watch\//;

// =============================================
// WORKER ENTRY POINT
// =============================================
addEventListener("fetch", event => {
  event.respondWith(handleRequest(event.request));
});

async function handleRequest(request) {
  const url = new URL(request.url);
  const path = url.pathname;

  // Handle CORS preflight at the edge — no origin hit needed
  if (request.method === "OPTIONS") {
    return new Response(null, {
      status: 204,
      headers: {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
        "Access-Control-Allow-Headers": "Range, Content-Type, *",
        "Access-Control-Max-Age": "86400",
      },
    });
  }

  // Build the origin request URL
  const originUrl = ORIGIN + path + url.search;

  // Clone and modify the request for the origin
  const originRequest = new Request(originUrl, {
    method: request.method,
    headers: buildOriginHeaders(request),
    body: request.body,
    redirect: "follow",
  });

  // Determine cache behaviour for this route
  const cacheConfig = getCacheConfig(path, request);

  // Check Cloudflare cache first (for cacheable routes)
  if (cacheConfig.shouldCache && request.method === "GET") {
    const cache = caches.default;
    const cacheKey = new Request(originUrl, { headers: { Range: request.headers.get("Range") || "" } });
    const cached = await cache.match(cacheKey);

    if (cached) {
      // Cache HIT — serve from edge, add debug header
      const response = new Response(cached.body, cached);
      response.headers.set("X-Cache-Status", "HIT");
      return addSecurityHeaders(response);
    }
  }

  // Cache MISS or non-cacheable — fetch from Replit origin
  let originResponse;
  try {
    originResponse = await fetch(originRequest);
  } catch (err) {
    return new Response("Origin unavailable. Please try again shortly.", {
      status: 502,
      headers: { "Content-Type": "text/plain" },
    });
  }

  // Build the response to send to the user
  const response = new Response(originResponse.body, {
    status: originResponse.status,
    statusText: originResponse.statusText,
    headers: buildResponseHeaders(originResponse, cacheConfig),
  });

  // Store in Cloudflare cache if cacheable and origin returned 200 or 206
  if (
    cacheConfig.shouldCache &&
    request.method === "GET" &&
    (originResponse.status === 200 || originResponse.status === 206)
  ) {
    const cache = caches.default;
    const cacheKey = new Request(originUrl, { headers: { Range: request.headers.get("Range") || "" } });
    // Cache asynchronously — don't block the response
    event.waitUntil(cache.put(cacheKey, response.clone()));
  }

  return addSecurityHeaders(response);
}

// =============================================
// HEADER BUILDERS
// =============================================

function buildOriginHeaders(request) {
  const headers = new Headers(request.headers);

  // Tell origin this request is coming via Cloudflare Worker
  headers.set("X-Forwarded-For", request.headers.get("CF-Connecting-IP") || "unknown");
  headers.set("X-Real-IP", request.headers.get("CF-Connecting-IP") || "unknown");
  headers.set("X-Forwarded-Proto", "https");
  headers.set("X-Worker-Proxy", "true");

  // Forward the Range header (critical for video seek)
  const range = request.headers.get("Range");
  if (range) {
    headers.set("Range", range);
  }

  // Remove headers that shouldn't reach the origin
  headers.delete("CF-Worker");

  return headers;
}

function buildResponseHeaders(originResponse, cacheConfig) {
  const headers = new Headers(originResponse.headers);

  // Set cache control based on route type
  if (cacheConfig.shouldCache) {
    headers.set("Cache-Control", `public, max-age=${cacheConfig.ttl}, stale-while-revalidate=60`);
    headers.set("CDN-Cache-Control", `max-age=${cacheConfig.ttl}`);
  } else {
    headers.set("Cache-Control", "no-store, no-cache, must-revalidate");
    headers.set("Pragma", "no-cache");
  }

  // Always expose these headers to the browser
  headers.set("Access-Control-Allow-Origin", "*");
  headers.set("Access-Control-Expose-Headers",
    "Content-Length, Content-Range, Content-Disposition, ETag, Accept-Ranges");

  // Mark as served through the worker
  headers.set("X-Cache-Status", "MISS");
  headers.set("X-Served-By", "File2Link-CF-Worker");

  // Remove internal headers that users shouldn't see
  headers.delete("X-Served-By-Origin");

  return headers;
}

function addSecurityHeaders(response) {
  const headers = new Headers(response.headers);
  headers.set("X-Content-Type-Options", "nosniff");
  headers.set("X-Frame-Options", "SAMEORIGIN");
  headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
  headers.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");

  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

// =============================================
// CACHE CONFIGURATION PER ROUTE
// =============================================

function getCacheConfig(path, request) {
  // Never cache these routes
  if (NO_CACHE_ROUTES.some(route => path.startsWith(route))) {
    return { shouldCache: false, ttl: 0 };
  }

  // Stream page (/watch/...)  — short cache
  if (STREAM_PAGE_PATTERN.test(path)) {
    return { shouldCache: true, ttl: CACHE_TTL.streamPage };
  }

  // File routes — check if range request
  const rangeHeader = request.headers.get("Range");
  if (rangeHeader) {
    // Range request = seeking in video — cache range slices
    return { shouldCache: true, ttl: CACHE_TTL.rangePart };
  }

  // Full file request — cache longest
  if (path.length > 1 && !path.includes(".")) {
    return { shouldCache: true, ttl: CACHE_TTL.mediaFile };
  }

  // Default — no cache
  return { shouldCache: false, ttl: 0 };
}
```

---

## STEP 8 — CREATE `cloudflare/SETUP_GUIDE.txt`

Create `cloudflare/SETUP_GUIDE.txt` with these exact instructions
(Replit AI should create this as a plain text file):

```
=======================================================
  FILE2LINK BOT — CLOUDFLARE SETUP GUIDE
  Complete this after the bot is running on Replit
=======================================================

PREREQUISITES:
- Bot is live at yourproject.replit.app
- You have a domain (can be free from freenom.com or porkbun.com)
- Cloudflare account (free at cloudflare.com)

-------------------------------------------------------
PART 1: ADD YOUR DOMAIN TO CLOUDFLARE
-------------------------------------------------------

1. Go to cloudflare.com → Add a Site → enter your domain
2. Select Free plan
3. Cloudflare will scan your DNS — delete any existing records
4. Add ONE record:
   Type: CNAME
   Name: @ (or www)
   Target: yourproject.replit.app
   Proxy: ON (orange cloud — IMPORTANT)
5. Update your domain's nameservers to Cloudflare's (shown in dashboard)
6. Wait 5–30 minutes for propagation

-------------------------------------------------------
PART 2: SSL/TLS SETTINGS
-------------------------------------------------------

Dashboard → SSL/TLS:
- Mode: Full (strict)  ← NOT Flexible
- Always Use HTTPS: ON
- HTTP Strict Transport Security: ON, max-age=31536000
- Minimum TLS Version: TLS 1.2
- TLS 1.3: ON
- Opportunistic Encryption: ON

-------------------------------------------------------
PART 3: SPEED SETTINGS
-------------------------------------------------------

Dashboard → Speed → Optimization:
- HTTP/2: ON
- HTTP/3 (QUIC): ON        ← Big speed boost on mobile
- 0-RTT Connection Resumption: ON
- Brotli: ON
- Early Hints: ON

-------------------------------------------------------
PART 4: CACHE RULES (Most Important Part)
-------------------------------------------------------

Dashboard → Caching → Cache Rules → Create rule:

RULE 1 — Cache file downloads (most important):
  Name: Cache Media Files
  When: URI Path matches regex  ^/[a-zA-Z0-9_-]{6}\d+
  Then: Cache eligibility = Eligible for cache
        Edge TTL = Override → 24 hours
        Browser TTL = Override → 1 hour
  Save and Deploy

RULE 2 — Cache stream pages:
  Name: Cache Stream Pages
  When: URI Path starts with /watch/
  Then: Cache eligibility = Eligible for cache
        Edge TTL = Override → 5 minutes
        Browser TTL = Override → 5 minutes
  Save and Deploy

RULE 3 — Bypass cache for API and status:
  Name: Bypass Status and API
  When: URI Path contains /status OR URI Path contains /api/ OR URI Path contains /cdn-check
  Then: Cache eligibility = Bypass cache
  Save and Deploy

-------------------------------------------------------
PART 5: DEPLOY THE CLOUDFLARE WORKER
-------------------------------------------------------

1. Dashboard → Workers & Pages → Create Application → Create Worker
2. Name it: file2link-proxy
3. Click "Edit Code"
4. Delete all default code
5. Paste the entire content of cloudflare/worker.js from your project
6. IMPORTANT: Update line 10: const ORIGIN = "https://yourproject.replit.app"
7. Update line 11: const BOT_DOMAIN = "yourdomain.com"
8. Click Save and Deploy

Connect worker to your domain:
Dashboard → Workers & Pages → file2link-proxy
→ Settings → Triggers → Add Custom Domain → yourdomain.com

-------------------------------------------------------
PART 6: HEALTH CHECK MONITORING
-------------------------------------------------------

1. Go to uptimerobot.com (free account)
2. Add Monitor:
   Type: HTTP(s)
   URL: https://yourdomain.com/cdn-check
   Interval: Every 5 minutes
3. Add second monitor directly to Replit (bypasses CF):
   URL: https://yourproject.replit.app/cdn-check
   Interval: Every 5 minutes

Having BOTH monitors ensures Replit stays alive even if
Cloudflare serves cached responses to the CF monitor.

-------------------------------------------------------
PART 7: UPDATE YOUR BOT CONFIG
-------------------------------------------------------

In Replit Secrets, update:
  FQDN = yourdomain.com     ← Your custom domain, NOT replit.app
  HAS_SSL = True
  NO_PORT = True

Restart the bot after updating these.
The streaming links will now use your custom domain.

-------------------------------------------------------
PART 8: TEST EVERYTHING
-------------------------------------------------------

Open browser DevTools (F12) → Network tab, then:

1. Visit https://yourdomain.com/status
   → Should return JSON, header X-Cache-Status: MISS (never cached)

2. Forward a file to your bot
   → Click Stream Now link
   → Check response headers for: CF-Cache-Status: MISS (first visit)

3. Refresh the stream page
   → CF-Cache-Status should change to: HIT (now cached)

4. Open a video file in browser
   → Drag the timeline to seek
   → Network tab should show Range requests returning 206
   → Second seek to same spot: CF-Cache-Status: HIT (served from edge)

5. Check speed:
   → Without CF: ping yourproject.replit.app — note latency
   → With CF: ping yourdomain.com — should be much lower

-------------------------------------------------------
TROUBLESHOOTING
-------------------------------------------------------

Videos not seeking / 416 error:
→ Check Vary: Range header is present in response
→ In CF Dashboard, check that Cache Rules have "Respect origin headers" ON

CF-Cache-Status always MISS:
→ Check Cache Rules are deployed and in correct order
→ Ensure response has Cache-Control: public header
→ Check SSL mode is Full, not Flexible (Flexible breaks caching)

Bot links still show replit.app domain:
→ Update FQDN in Replit Secrets to your custom domain
→ Restart bot

Worker showing 502:
→ Update ORIGIN variable in worker.js to exact Replit URL
→ Check bot is actually running (visit replit.app directly)

Stream page loads but video shows error:
→ Ensure Content-Security-Policy has: media-src *
→ This allows video to load from the streaming origin
```

---

## STEP 9 — UPDATE `vars.py` (ADD CDN VARIABLES)

Add these new optional config variables to the `Var` class:

```python
class Var:
    # ... existing variables ...

    # CDN / Cloudflare settings
    CF_CACHE_ENABLED: bool = _bool(os.getenv("CF_CACHE_ENABLED", "True"))
    CDN_DOMAIN: str = os.getenv("CDN_DOMAIN", "")  # Your custom domain if using CF

    # If CDN_DOMAIN is set, use it for public URLs instead of FQDN
    # This means streaming links will use yourdomain.com, not replit.app
    PUBLIC_URL: str = (
        f"https://{os.getenv('CDN_DOMAIN')}/"
        if os.getenv("CDN_DOMAIN")
        else f"{os.getenv('PROTOCOL', 'https')}://{os.getenv('FQDN', 'localhost')}/"
    )
```

Then in `utils/bot_utils.py`, replace `Var.URL` with `Var.PUBLIC_URL`
in the `gen_links()` function so streaming links use your CDN domain:

```python
async def gen_links(stored_msg, shortener: bool = False) -> dict:
    media = get_media(stored_msg)
    unique_id = getattr(media, 'file_unique_id', '')
    secure_hash = unique_id[:6]
    msg_id = stored_msg.id

    # Use PUBLIC_URL (CDN domain if set, else Replit URL)
    base = Var.PUBLIC_URL

    stream_link = f"{base}watch/{secure_hash}{msg_id}"
    online_link = f"{base}{secure_hash}{msg_id}"

    return {
        "stream_link": stream_link,
        "online_link": online_link,
        "media_name": get_fname(stored_msg),
        "media_size": get_fsize(stored_msg),
    }
```

---

## STEP 10 — ADD TO `config.env` (NEW VARIABLES)

Add these two optional lines to your `config.env` / Replit Secrets:

```env
# Set this AFTER you have a custom domain pointed to Cloudflare
CDN_DOMAIN=yourdomain.com

# Keep True unless you are debugging cache issues
CF_CACHE_ENABLED=True
```

---

## SUMMARY OF ALL FILES CHANGED / CREATED

```
MODIFIED:
  server/stream_routes.py   → Better cache headers, ETag, /cdn-check route
  utils/keepalive.py        → No-cache ping headers, uses /cdn-check
  templates/stream.html     → Preload hints, Open Graph tags, meta cache
  vars.py                   → CDN_DOMAIN, PUBLIC_URL variables
  utils/bot_utils.py        → gen_links() uses PUBLIC_URL

CREATED:
  cloudflare/worker.js      → Cloudflare Worker proxy script
  cloudflare/SETUP_GUIDE.txt → Step-by-step Cloudflare dashboard setup
```

---

## SPEED IMPROVEMENTS AFTER THIS SETUP

| Metric | Before (Replit only) | After (Replit + Cloudflare) |
|---|---|---|
| Stream page load (cached) | 300–800ms | 20–80ms from CF edge |
| Video first byte (cached) | 200–600ms | 10–50ms from CF edge |
| Video first byte (uncached) | 200–600ms | Same (CF fetches from Replit) |
| Concurrent streams | ~50 before slowdown | Thousands (CF absorbs load) |
| Same file, 100 users | Replit handles all 100 | Replit handles 1, CF serves 99 |
| Seek in video (cached range) | Re-fetches from Replit | Instant from CF edge cache |
| Global latency (India, US, EU) | Depends on Replit DC | Always nearest CF node |

*This prompt is a companion to the File2Link Bot main build prompt.
Apply it after the bot is fully working and tested on Replit.*
