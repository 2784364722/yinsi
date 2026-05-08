// ============================================================
// Cloudflare Worker — 隐私合规检测工具 CORS 代理
// 用途：中转前端的网页抓取请求，绕过浏览器 CORS 限制
// 部署：复制此代码到 Cloudflare Workers 控制台即可
// 免费额度：每天 10 万次请求，完全够用
// ============================================================

addEventListener('fetch', event => {
  event.respondWith(handleRequest(event.request))
})

async function handleRequest(request) {
  // 处理 CORS 预检请求
  if (request.method === 'OPTIONS') {
    return new Response(null, { status: 204, headers: corsHeaders() })
  }

  const url = new URL(request.url)
  const target = url.searchParams.get('url')

  // 无目标 URL 时返回健康检查
  if (!target) {
    return new Response(JSON.stringify({ status: 'ok', service: 'privacy-checker-proxy', usage: 'Add ?url=TARGET_URL' }), {
      status: 200,
      headers: { 'Content-Type': 'application/json', ...corsHeaders() }
    })
  }

  // 安全检查：只允许 http/https
  if (!target.startsWith('http://') && !target.startsWith('https://')) {
    return new Response(JSON.stringify({ error: 'Only http/https URLs allowed' }), {
      status: 400,
      headers: { 'Content-Type': 'application/json', ...corsHeaders() }
    })
  }

  try {
    // 构建请求头，移除可能导致问题的头
    const headers = new Headers()
    headers.set('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    headers.set('Accept', 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8')
    headers.set('Accept-Language', 'zh-CN,zh;q=0.9,en;q=0.8')
    headers.set('Accept-Encoding', 'identity') // 不压缩，直接透传

    // 从原始请求中获取 Referer（部分网站需要）
    const referer = request.headers.get('Referer')
    if (referer) {
      headers.set('Referer', referer)
    }

    const resp = await fetch(target, {
      method: 'GET',
      headers,
      redirect: 'follow'
    })

    // 透传响应，添加 CORS 头
    const respHeaders = new Headers(resp.headers)
    for (const [k, v] of Object.entries(corsHeaders())) {
      respHeaders.set(k, v)
    }

    return new Response(resp.body, {
      status: resp.status,
      statusText: resp.statusText,
      headers: respHeaders
    })
  } catch (err) {
    return new Response(JSON.stringify({ error: err.message || 'Fetch failed' }), {
      status: 502,
      headers: { 'Content-Type': 'application/json', ...corsHeaders() }
    })
  }
}

function corsHeaders() {
  return {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
    'Access-Control-Allow-Headers': '*',
    'Access-Control-Max-Age': '86400'
  }
}
