const ALLOWED_ORIGINS = '*';

module.exports = async function handler(req, res) {
  // CORS 预检
  if (req.method === 'OPTIONS') {
    res.setHeader('Access-Control-Allow-Origin', ALLOWED_ORIGINS);
    res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', '*');
    res.setHeader('Access-Control-Max-Age', '86400');
    return res.status(204).end();
  }

  const url = req.query.url;

  // 无 URL 时返回健康检查
  if (!url) {
    res.setHeader('Content-Type', 'application/json');
    res.setHeader('Access-Control-Allow-Origin', ALLOWED_ORIGINS);
    return res.status(200).json({
      status: 'ok',
      service: 'privacy-checker-proxy',
      usage: 'Add ?url=TARGET_URL'
    });
  }

  // 安全校验
  if (!url.startsWith('http://') && !url.startsWith('https://')) {
    res.setHeader('Content-Type', 'application/json');
    res.setHeader('Access-Control-Allow-Origin', ALLOWED_ORIGINS);
    return res.status(400).json({ error: 'Only http/https URLs allowed' });
  }

  try {
    const fetchRes = await fetch(url, {
      method: 'GET',
      headers: {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Accept-Encoding': 'identity'
      },
      redirect: 'follow'
    });

    const text = await fetchRes.text();

    res.setHeader('Access-Control-Allow-Origin', ALLOWED_ORIGINS);
    res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
    res.setHeader('Access-Control-Max-Age', '86400');
    res.setHeader('Content-Type', fetchRes.headers.get('content-type') || 'text/html; charset=utf-8');

    return res.status(fetchRes.status).send(text);
  } catch (err) {
    res.setHeader('Content-Type', 'application/json');
    res.setHeader('Access-Control-Allow-Origin', ALLOWED_ORIGINS);
    return res.status(502).json({ error: err.message || 'Fetch failed' });
  }
};
