#!/usr/bin/env python3
"""RunsBy.ai Public Ledger & Autonomy Levels: read-only MCP server (stdio). Python 3.8+, stdlib only, no key.

Answers from the public static JSON API that www.runsby.ai rebuilds with every data run:
  https://www.runsby.ai/data/levels/index.json
  https://www.runsby.ai/data/levels/<slug>.json
  https://www.runsby.ai/data/directory.json
  https://www.runsby.ai/data/benchmarks.json
Read-only, keyless, GET requests only.

Run locally over stdio:
  {"mcpServers": {"runsby-levels": {"command": "python3", "args": ["/path/to/runsby_levels_mcp.py"]}}}
Or connect directly to the free hosted Streamable HTTP endpoint at https://www.runsby.ai/mcp (docs: /mcp/).
Download: https://www.runsby.ai/mcp/runsby_levels_mcp.py   License of the data: CC BY 4.0, credit RunsBy.ai.
Env overrides (for testing against a local build):
  RUNSBY_DATA_BASE   base URL for /data (default https://www.runsby.ai/data)
  RUNSBY_LEVELS_BASE base URL for /data/levels (default https://www.runsby.ai/data/levels)

Tools (7, all read-only):
  list_levels             graded listings, optionally filtered by level (A0 to A5) and current_only
  get_level               one listing's level, grade, build mark, hands, rated/expiry dates, evidence links
  level_counts            today's counts: current grades per level, expired grades, not graded
  search_ai_businesses    filter tracked AI businesses by query, category, level, MRR, model, pricing, openclaw, solo
  get_business_revenue    lookup one business by slug: MRR/revenue, verification notes, pricing, AI stack, level, URL
  get_revenue_benchmarks  live aggregate benchmarks by category, autonomy level, pricing model, AI model, solo vs team
  compare_ai_businesses   compare 2 to 5 businesses side-by-side by slug
"""
import json, os, re, sys, urllib.error, urllib.request

DEFAULT_LEVELS_BASE = 'https://www.runsby.ai/data/levels'
DEFAULT_DATA_BASE = 'https://www.runsby.ai/data'


def _resolve_bases():
    env_data = os.environ.get('RUNSBY_DATA_BASE')
    env_levels = os.environ.get('RUNSBY_LEVELS_BASE')
    if env_levels and env_data:
        return env_data.rstrip('/'), env_levels.rstrip('/')
    if env_levels:
        lb = env_levels.rstrip('/')
        db = lb[:-7] if lb.endswith('/levels') else lb
        return db, lb
    if env_data:
        db = env_data.rstrip('/')
        return db, f'{db}/levels'
    return DEFAULT_DATA_BASE, DEFAULT_LEVELS_BASE


DATA_BASE, LEVELS_BASE = _resolve_bases()
BASE = LEVELS_BASE  # backwards-compatible alias
PROTOCOL = '2025-06-18'
SLUG_RE = re.compile(r'^[a-z0-9][a-z0-9-]{0,80}$')
RESERVED = {'index'}  # index.json is the listing index, never a business
ABOUT = (
    'Data: RunsBy.ai Public Ledger & Autonomy Levels (https://www.runsby.ai/standard/), CC BY 4.0, credit RunsBy.ai. '
    'A slug with no grade is "Not graded", never A0. Expired grades (current: false) are not counted as a level today. '
    'Verified MRR counts only open company revenue dashboards; founder-reported and dated figures are labelled separately.'
)

MODEL_ALIASES = {
    'claude': ('claude', 'anthropic'),
    'anthropic': ('claude', 'anthropic'),
    'openai': ('openai', 'gpt', 'chatgpt'),
    'gpt': ('openai', 'gpt', 'chatgpt'),
    'chatgpt': ('openai', 'gpt', 'chatgpt'),
    'gemini': ('gemini', 'google gemini'),
    'grok': ('grok', 'xai'),
    'xai': ('grok', 'xai'),
}


def _fetch_url(url):
    """GET a JSON resource. Returns parsed JSON, or None on 404 / missing local file."""
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'runsby-levels-mcp/2'})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    except (FileNotFoundError, urllib.error.URLError) as e:
        if isinstance(e, FileNotFoundError) or isinstance(getattr(e, 'reason', None), FileNotFoundError):
            return None
        raise


def fetch(name):
    """GET LEVELS_BASE/<name>.json. Returns parsed JSON, or None when missing."""
    return _fetch_url(f'{LEVELS_BASE}/{name}.json')


def fetch_data_file(name):
    """GET DATA_BASE/<name>.json. Returns parsed JSON, or None when missing."""
    return _fetch_url(f'{DATA_BASE}/{name}.json')


TOOLS = [
    {
        'name': 'list_levels',
        'title': 'List graded businesses',
        'description': (
            'Businesses graded on the RunsBy Autonomy Levels (A0 Human-run to A5 Self-running), with level, '
            'evidence grade and whether the grade is current. Optional filters: level, current_only.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {
                'level': {'type': 'string', 'enum': ['A0', 'A1', 'A2', 'A3', 'A4', 'A5']},
                'current_only': {'type': 'boolean', 'description': 'Leave out expired grades (default false)'},
            },
            'additionalProperties': False,
        },
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
    {
        'name': 'get_level',
        'title': "Get one business's level",
        'description': (
            "One business's RunsBy level by its slug (as in https://www.runsby.ai/b/<slug>.html): level, "
            'grade, build mark, hands, rated and expiry dates, current, evidence links.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {'slug': {'type': 'string'}},
            'required': ['slug'],
            'additionalProperties': False,
        },
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
    {
        'name': 'level_counts',
        'title': 'Counts per level today',
        'description': (
            'How many current grades sit at each level today, how many grades are expired, and how many '
            'listings are not graded yet.'
        ),
        'inputSchema': {'type': 'object', 'properties': {}, 'additionalProperties': False},
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
    {
        'name': 'search_ai_businesses',
        'title': 'Search AI businesses',
        'description': (
            'Search and filter all tracked AI businesses on RunsBy.ai by keyword query, category, autonomy level, '
            'MRR range (USD), AI model/provider, pricing model, OpenClaw ecosystem flag, solo founder flag, or '
            'verified status. Returns dated, status-flagged records.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {
                'query': {'type': 'string', 'description': 'Case-insensitive keyword across name, slug, description, stack, category'},
                'category': {'type': 'string', 'description': 'Category name or slug (e.g. marketing, dev-tools, sales)'},
                'level': {'type': 'string', 'enum': ['A0', 'A1', 'A2', 'A3', 'A4', 'A5', 'not_graded']},
                'min_mrr': {'type': 'number', 'description': 'Minimum monthly recurring revenue in USD'},
                'max_mrr': {'type': 'number', 'description': 'Maximum monthly recurring revenue in USD'},
                'model': {'type': 'string', 'description': 'AI model or provider (e.g. claude, openai, gemini, grok, elevenlabs)'},
                'pricing_model': {'type': 'string', 'description': 'Pricing model filter (e.g. subscription, credits, one-time, weekly)'},
                'openclaw': {'type': 'boolean', 'description': 'Filter to OpenClaw ecosystem businesses (true/false)'},
                'solo_only': {'type': 'boolean', 'description': 'When true, return only documented solo-founder businesses'},
                'verified_only': {'type': 'boolean', 'description': 'When true, return only businesses with verified revenue'},
                'include_holds': {'type': 'boolean', 'description': 'Include dated/on-hold listings (default true)'},
                'limit': {'type': 'integer', 'minimum': 1, 'maximum': 100, 'default': 25},
            },
            'additionalProperties': False,
        },
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
    {
        'name': 'get_business_revenue',
        'title': 'Get business revenue and verification details',
        'description': (
            'Look up one AI business by slug for its MRR/ARR/30-day/total revenue, verification tier and hold/source '
            'notes, pricing model, AI stack, autonomy level and canonical RunsBy.ai URL.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {'slug': {'type': 'string'}},
            'required': ['slug'],
            'additionalProperties': False,
        },
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
    {
        'name': 'get_revenue_benchmarks',
        'title': 'Get AI business revenue benchmarks',
        'description': (
            'Live aggregate revenue and autonomy benchmarks from RunsBy.ai: summary totals, breakdowns by category, '
            'autonomy level (A0 to A5), pricing model, AI model provider, solo vs team, and OpenClaw.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {
                'section': {
                    'type': 'string',
                    'enum': ['all', 'summary', 'by_category', 'by_autonomy_level', 'by_pricing_model', 'by_ai_model', 'solo_vs_team', 'openclaw'],
                    'description': 'Return one benchmark section or all (default all)',
                },
                'category': {'type': 'string', 'description': 'Optional category name or slug filter for by_category'},
                'model': {'type': 'string', 'description': 'Optional AI model filter for by_ai_model'},
            },
            'additionalProperties': False,
        },
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
    {
        'name': 'compare_ai_businesses',
        'title': 'Compare 2 to 5 AI businesses side-by-side',
        'description': (
            'Compare 2 to 5 AI businesses side-by-side by slug: MRR/ARR/total revenue, verification status, '
            'autonomy level, pricing model, AI stack, category, solo/OpenClaw flags, and canonical URLs.'
        ),
        'inputSchema': {
            'type': 'object',
            'properties': {
                'slugs': {
                    'type': 'array',
                    'items': {'type': 'string'},
                    'minItems': 2,
                    'maxItems': 5,
                    'description': 'List of 2 to 5 RunsBy business slugs',
                },
            },
            'required': ['slugs'],
            'additionalProperties': False,
        },
        'annotations': {'readOnlyHint': True, 'openWorldHint': False},
    },
]


def _norm_slug(raw):
    slug = str(raw or '').strip().lower()
    if not SLUG_RE.match(slug):
        raise ValueError('slug must be lowercase letters, digits and hyphens')
    return slug


def _matches_model(rec, needle):
    q = needle.strip().lower()
    terms = MODEL_ALIASES.get(q, (q,))
    hay = ' '.join(str(x).lower() for x in (rec.get('models') or []) + (rec.get('stack') or []))
    return any(t in hay for t in terms)


def _matches_pricing(rec, needle):
    q = needle.strip().lower()
    pm = ' '.join(str(x).lower() for x in (rec.get('pricing_model') or []))
    entry = str(rec.get('pricing_entry') or '').lower()
    return q in pm or (q in entry if entry else False)


def _compact_row(rec):
    return {
        'slug': rec['slug'],
        'name': rec['name'],
        'url': rec.get('url'),
        'listing_url': rec.get('listing_url'),
        'category': rec.get('category'),
        'category_slug': rec.get('category_slug'),
        'ai_role': rec.get('ai_role'),
        'mrr': rec.get('mrr'),
        'mrr_cur': rec.get('mrr_cur'),
        'mrr_as_of': rec.get('mrr_as_of'),
        'arr': rec.get('arr'),
        'rev30': rec.get('rev30'),
        'total_revenue': rec.get('total_revenue'),
        'verified': rec.get('verified'),
        'verified_mrr': rec.get('verified_mrr'),
        'revenue_status': rec.get('revenue_status'),
        'on_hold': rec.get('on_hold'),
        'pricing_model': rec.get('pricing_model'),
        'pricing_entry': rec.get('pricing_entry'),
        'models': rec.get('models'),
        'stack': rec.get('stack'),
        'solo_founder': rec.get('solo_founder'),
        'openclaw': rec.get('openclaw'),
        'autonomy_level': rec.get('autonomy_level'),
        'evidence_grade': rec.get('evidence_grade'),
        'current_grade': rec.get('current_grade'),
        'updated_at': rec.get('updated_at'),
    }


def _require_directory(get_data):
    doc = get_data('directory')
    if not isinstance(doc, dict) or not isinstance(doc.get('listings'), list):
        raise RuntimeError('directory.json is unavailable')
    return doc


def _require_benchmarks(get_data):
    doc = get_data('benchmarks')
    if not isinstance(doc, dict) or 'summary' not in doc:
        raise RuntimeError('benchmarks.json is unavailable')
    return doc


def execute_tool(name, args, get_level_file=fetch, get_data_file=fetch_data_file):
    args = args or {}
    if name == 'list_levels':
        idx = get_level_file('index')
        if not idx:
            raise RuntimeError('levels index is unavailable')
        rows = idx['listings']
        if args.get('level'):
            rows = [r for r in rows if r['level'] == args['level']]
        if args.get('current_only'):
            rows = [r for r in rows if r['current']]
        return {'as_of': idx['as_of'], 'count': len(rows), 'listings': rows, 'about': ABOUT}

    if name == 'get_level':
        slug = _norm_slug(args.get('slug'))
        rec = None if slug in RESERVED else get_level_file(slug)
        if rec is None:
            return {
                'slug': slug,
                'level': None,
                'status': 'Not graded',
                'note': 'No RunsBy grade on file for this slug (Not graded, or not listed). This is not A0.',
                'about': ABOUT,
            }
        return dict(rec, about=ABOUT)

    if name == 'level_counts':
        idx = get_level_file('index')
        if not idx:
            raise RuntimeError('levels index is unavailable')
        return {'as_of': idx['as_of'], **idx['counts'], 'about': ABOUT}

    if name == 'search_ai_businesses':
        doc = _require_directory(get_data_file)
        rows = list(doc['listings'])
        include_holds = True if args.get('include_holds') is None else bool(args['include_holds'])
        if not include_holds:
            rows = [r for r in rows if not r.get('on_hold')]

        q = str(args.get('query') or '').strip().lower()
        if q:
            def _qhit(r):
                hay = ' '.join(
                    str(x or '') for x in (
                        r.get('slug'), r.get('name'), r.get('description'), r.get('category'),
                        ' '.join(r.get('models') or []), ' '.join(r.get('stack') or []),
                        ' '.join(r.get('pricing_model') or []),
                    )
                ).lower()
                return q in hay
            rows = [r for r in rows if _qhit(r)]

        cat = str(args.get('category') or '').strip().lower()
        if cat:
            cat_slug = re.sub(r'[^a-z0-9]+', '-', cat.replace('&', 'and')).strip('-')
            rows = [
                r for r in rows
                if (r.get('category') or '').lower() == cat or (r.get('category_slug') or '').lower() == cat_slug
            ]

        lvl = args.get('level')
        if lvl:
            lv_norm = str(lvl).strip()
            if lv_norm.lower() == 'not_graded':
                rows = [r for r in rows if not r.get('autonomy_level')]
            else:
                lv_up = lv_norm.upper()
                if lv_up not in {'A0', 'A1', 'A2', 'A3', 'A4', 'A5'}:
                    raise ValueError('level must be A0..A5 or not_graded')
                rows = [r for r in rows if r.get('autonomy_level') == lv_up]

        if args.get('min_mrr') is not None:
            mn = float(args['min_mrr'])
            rows = [r for r in rows if r.get('mrr') is not None and r.get('mrr_cur') in (None, 'USD') and float(r['mrr']) >= mn]
        if args.get('max_mrr') is not None:
            mx = float(args['max_mrr'])
            rows = [r for r in rows if r.get('mrr') is not None and r.get('mrr_cur') in (None, 'USD') and float(r['mrr']) <= mx]

        if args.get('model'):
            rows = [r for r in rows if _matches_model(r, str(args['model']))]
        if args.get('pricing_model'):
            rows = [r for r in rows if _matches_pricing(r, str(args['pricing_model']))]
        if args.get('openclaw') is not None:
            want_oc = bool(args['openclaw'])
            rows = [r for r in rows if bool(r.get('openclaw')) is want_oc]
        if args.get('solo_only'):
            rows = [r for r in rows if r.get('solo_founder') is True]
        if args.get('verified_only'):
            rows = [r for r in rows if r.get('verified') is True]

        limit_raw = args.get('limit', 25)
        try:
            limit = int(limit_raw)
        except (TypeError, ValueError):
            raise ValueError('limit must be an integer between 1 and 100')
        if limit < 1 or limit > 100:
            raise ValueError('limit must be between 1 and 100')

        total = len(rows)
        picked = [_compact_row(r) for r in rows[:limit]]
        return {
            'as_of': doc['as_of'],
            'total_matches': total,
            'returned': len(picked),
            'limit': limit,
            'filters': {k: v for k, v in args.items() if v is not None},
            'businesses': picked,
            'about': ABOUT,
        }

    if name == 'get_business_revenue':
        slug = _norm_slug(args.get('slug'))
        doc = _require_directory(get_data_file)
        rec = None if slug in RESERVED else next((r for r in doc['listings'] if r['slug'] == slug), None)
        if rec is None:
            return {
                'slug': slug,
                'found': False,
                'note': 'No business with this slug is in the RunsBy.ai public directory.',
                'about': ABOUT,
            }
        lvl_detail = get_level_file(slug) if rec.get('autonomy_level') else None
        out = dict(rec)
        out['found'] = True
        out['as_of'] = doc['as_of']
        if lvl_detail:
            out['level_details'] = lvl_detail
        out['about'] = ABOUT
        return out

    if name == 'get_revenue_benchmarks':
        doc = _require_benchmarks(get_data_file)
        section = str(args.get('section') or 'all').strip()
        valid_sections = ('all', 'summary', 'by_category', 'by_autonomy_level', 'by_pricing_model', 'by_ai_model', 'solo_vs_team', 'openclaw')
        if section not in valid_sections:
            raise ValueError(f'section must be one of: {", ".join(valid_sections)}')
        out = {
            'as_of': doc['as_of'],
            'updated_at': doc.get('updated_at', doc['as_of']),
            'license': doc.get('license'),
            'notes': doc.get('notes'),
        }
        keys = valid_sections[1:] if section == 'all' else (section,)
        for k in keys:
            val = doc.get(k)
            if k == 'by_category' and args.get('category') and isinstance(val, list):
                cat = str(args['category']).strip().lower()
                cslug = re.sub(r'[^a-z0-9]+', '-', cat.replace('&', 'and')).strip('-')
                val = [x for x in val if x['category'].lower() == cat or x['category_slug'].lower() == cslug]
            if k == 'by_ai_model' and args.get('model') and isinstance(val, list):
                q = str(args['model']).strip().lower()
                terms = MODEL_ALIASES.get(q, (q,))
                val = [x for x in val if any(t in (x['model'] + ' ' + x.get('provider', '')).lower() for t in terms)]
            out[k] = val
        out['about'] = ABOUT
        return out

    if name == 'compare_ai_businesses':
        raw_slugs = args.get('slugs')
        if not isinstance(raw_slugs, list):
            raise ValueError('slugs must be a list of 2 to 5 business slugs')
        slugs = []
        for s in raw_slugs:
            ns = _norm_slug(s)
            if ns not in slugs:
                slugs.append(ns)
        if len(slugs) < 2 or len(slugs) > 5:
            raise ValueError('provide between 2 and 5 distinct business slugs')
        doc = _require_directory(get_data_file)
        by_slug = {r['slug']: r for r in doc['listings']}
        found, missing = [], []
        for s in slugs:
            rec = None if s in RESERVED else by_slug.get(s)
            if rec is None:
                missing.append(s)
            else:
                found.append(_compact_row(rec))
        usd_mrr = [x for x in found if x.get('mrr') is not None and x.get('mrr_cur') in (None, 'USD')]
        highest_mrr = max(usd_mrr, key=lambda x: float(x['mrr'])) if usd_mrr else None
        return {
            'as_of': doc['as_of'],
            'requested_slugs': slugs,
            'found_count': len(found),
            'missing_slugs': missing,
            'businesses': found,
            'comparison_summary': {
                'verified_count': sum(1 for x in found if x.get('verified')),
                'highest_mrr_slug': highest_mrr['slug'] if highest_mrr else None,
                'highest_mrr_usd': highest_mrr['mrr'] if highest_mrr else None,
                'autonomy_levels': {x['slug']: x.get('autonomy_level') or 'Not graded' for x in found},
            },
            'about': ABOUT,
        }

    raise KeyError(name)


def call(name, args):
    return execute_tool(name, args, get_level_file=fetch, get_data_file=fetch_data_file)


def handle(msg):
    mid, method, params = msg.get('id'), msg.get('method'), msg.get('params') or {}
    if mid is None:
        return None  # notification (e.g. notifications/initialized): no reply
    try:
        if method == 'initialize':
            res = {
                'protocolVersion': params.get('protocolVersion') or PROTOCOL,
                'capabilities': {'tools': {'listChanged': False}},
                'serverInfo': {
                    'name': 'runsby-levels',
                    'title': 'RunsBy.ai Public Ledger & Autonomy Levels (read-only)',
                    'version': '2.0.0',
                },
                'instructions': ABOUT,
            }
        elif method == 'ping':
            res = {}
        elif method == 'tools/list':
            res = {'tools': TOOLS}
        elif method == 'tools/call':
            name = params.get('name')
            if name not in {t['name'] for t in TOOLS}:
                return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32602, 'message': f'unknown tool: {name}'}}
            try:
                out = call(name, params.get('arguments') or {})
                res = {
                    'content': [{'type': 'text', 'text': json.dumps(out, ensure_ascii=False)}],
                    'structuredContent': out,
                    'isError': False,
                }
            except Exception as e:  # tool errors go back to the model, not as protocol errors
                res = {'content': [{'type': 'text', 'text': f'Error: {e}'}], 'isError': True}
        else:
            return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32601, 'message': f'method not found: {method}'}}
        return {'jsonrpc': '2.0', 'id': mid, 'result': res}
    except Exception as e:
        return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32603, 'message': str(e)}}


def main():
    if hasattr(sys.stdin, 'reconfigure'):
        sys.stdin.reconfigure(encoding='utf-8')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            out = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'parse error'}}
        else:
            out = handle(msg) if isinstance(msg, dict) else {
                'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'invalid request'}
            }
        if out is not None:
            sys.stdout.write(json.dumps(out, ensure_ascii=False) + '\n')
            sys.stdout.flush()


if __name__ == '__main__':
    main()
