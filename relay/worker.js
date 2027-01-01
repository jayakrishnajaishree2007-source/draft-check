// Draft check relay: passes short phrases to infini-gram and returns match counts with source links.
// It keeps nothing, accepts only the site below, and can reach only infini-gram.
const SITE = 'https://jayakrishnajaishree2007-source.github.io';
const API = 'https://api.infini-gram.io/';
const INDEX = 'v4_olmo-2-0325-32b-instruct_llama';
const MAX = 20, PER_MINUTE = 60, hits = new Map();

const ask = async body => {
  for (let i = 0; i < 2; i++) {
    try {
      const r = await fetch(API, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ index: INDEX, ...body }), signal: AbortSignal.timeout(12000) });
      const j = await r.json();
      if (r.ok && !j.error) return j;
    } catch {}
  }
  return null;
};

// The source address sits at different depths for web pages and papers.
function source(doc) {
  let m = doc?.metadata;
  for (let i = 0; i < 2 && typeof m === 'string'; i++) { try { m = JSON.parse(m); } catch { m = null; } }
  const text = JSON.stringify(m || {});
  const url = m?.metadata?.metadata?.url || m?.metadata?.url || text.match(/"(?:url|WARC-Target-URI|id)":"(https?:[^"]+)"/)?.[1];
  if (/^https?:\/\//.test(url || '')) return url;
  const id = String(m?.metadata?.id ?? '');
  return /pes2o|s2/i.test(text) && /^\d+$/.test(id) ? 'https://api.semanticscholar.org/CorpusID:' + id : null;
}

async function look(query) {
  const f = await ask({ query_type: 'find', query });
  if (!f || !Number.isFinite(f.cnt)) return { n: -1, s: [] };
  if (!f.cnt || f.cnt > 300) return { n: f.cnt, s: [] };
  const i = (f.segment_by_shard || []).findIndex(([a, b]) => b > a);
  const d = i < 0 ? null : await ask({ query_type: 'get_doc_by_rank', query, s: i, rank: f.segment_by_shard[i][0], max_disp_len: 60 });
  const u = source(d);
  return { n: f.cnt, s: u ? [u] : [] };
}

export default {
  async fetch(req) {
    const origin = req.headers.get('origin');
    const head = { 'access-control-allow-origin': SITE, 'access-control-allow-headers': 'content-type', 'access-control-allow-methods': 'POST', 'access-control-max-age': '86400', vary: 'origin', 'cache-control': 'no-store' };
    const say = (data, status = 200) => Response.json(data, { status, headers: head });
    if (origin !== SITE) return say({ error: 'not allowed' }, 403);
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: head });
    if (req.method !== 'POST') return say({ error: 'POST only' }, 405);
    const who = req.headers.get('cf-connecting-ip') || '', now = Math.floor(Date.now() / 60000);
    if (hits.size > 5000) hits.clear();
    const h = hits.get(who);
    if (h?.at === now && h.n >= PER_MINUTE) return say({ error: 'slow down' }, 429);
    hits.set(who, h?.at === now ? { at: now, n: h.n + 1 } : { at: now, n: 1 });
    let q; try { q = JSON.parse((await req.text()).slice(0, 10000)).q; } catch {}
    if (!Array.isArray(q) || !q.length || q.length > MAX || q.some(x => typeof x !== 'string' || x.length < 8 || x.length > 300)) return say({ error: 'bad request' }, 400);
    // " AND " and " OR " are operators upstream, so lower-case them out of the way.
    return say({ r: await Promise.all(q.map(x => look(x.replace(/ (AND|OR) /g, m => m.toLowerCase())))) });
  }
};
