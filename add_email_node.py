"""
Solution definitive :
- Code node genere de vrais posts avec emojis (via surrogate pairs en ASCII)
- Noeud "Format Email HTML" convertit les posts en HTML avec entites &#xxx;
- Gmail envoie 100% ASCII HTML => emojis affiches, pas de probleme encodage
"""
import json
import os
import urllib.request
import urllib.error

from dotenv import load_dotenv

load_dotenv()

N8N_URL   = os.getenv("N8N_URL", "https://auto-jr.app.n8n.cloud")
API_KEY   = os.environ["N8N_API_KEY"]
WF_ID     = os.getenv("N8N_WORKFLOW_ID", "jPdhkd2yr4PSKUhE")
RECIPIENT = os.environ["SOCIAL_POSTS_RECIPIENT"]

HEADERS = {
    "X-N8N-API-KEY": API_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json",
}

READ_ONLY = {
    "id", "createdAt", "updatedAt", "shared", "tags",
    "activeVersion", "activeVersionId", "versionCounter",
    "triggerCount", "versionId", "isArchived", "description",
    "meta", "pinData", "staticData", "active",
}

# ── Main Code node : posts with emojis via surrogate pairs (ASCII source) ──────
POSTS_JS = r"""
var LANDING = 'https://market-reporter.s3-website.eu-central-1.amazonaws.com';
// Emojis via surrogate pairs (100% ASCII source code)
var CHART   = '\uD83D\uDCCA'; // 📊
var US      = '\uD83C\uDDFA\uD83C\uDDF8'; // 🇺🇸
var EU      = '\uD83C\uDDEA\uD83C\uDDFA'; // 🇪🇺
var BTC_ICO = '\u20BF';       // ₿
var UP      = '\u25B2';       // ▲
var DOWN    = '\u25BC';       // ▼
var PTR     = '\uD83D\uDC49'; // 👉
var DASH    = '\u2013';       // –

var sign  = function(v) { return (v >= 0 ? '+' : '') + v.toFixed(2) + '%'; };
var arrow = function(v) { return v >= 0 ? UP : DOWN; };
var today = new Date().toLocaleDateString('fr-FR', { day: '2-digit', month: 'short', year: 'numeric' });

var crypto = $('Crypto Prices (CoinGecko)').first().json;
var btcChg = crypto.bitcoin ? crypto.bitcoin.usd_24h_change : 0;
var ethChg = crypto.ethereum ? crypto.ethereum.usd_24h_change : 0;
var solChg = crypto.solana ? crypto.solana.usd_24h_change : 0;

function idx(name) {
  try {
    var meta  = $(name).first().json.chart.result[0].meta;
    var price = meta.regularMarketPrice;
    var prev  = meta.chartPreviousClose || meta.previousClose || price;
    return { price: price, change: ((price - prev) / prev) * 100 };
  } catch(e) { return { price: 0, change: 0 }; }
}
var sp500  = idx('S\u0026P 500 (Yahoo Finance)');
var nasdaq = idx('Nasdaq (Yahoo Finance)');
var cac40  = idx('CAC 40 (Yahoo Finance)');

var headline = '';
try { headline = $('News (BBC Business)').first().json.items[0].title; } catch(e) {}

var mktSentiment  = (sp500.change >= 0) ? 'en hausse' : 'sous pression';
var techSentiment = nasdaq.change >= sp500.change ? 'en t\u00eate' : '\u00e0 la tra\u00eene';
var euSentiment   = cac40.change >= 0 ? 'positif' : 'n\u00e9gatif';
var cryptoSent    = btcChg >= 0 ? 'risk-on' : 'risk-off';

var CHART_DOWN = '\uD83D\uDCC9'; // 📉
var CHART_UP   = '\uD83D\uDCC8'; // 📈
var DOWN_HAND  = '\uD83D\uDC47'; // 👇

var downCount = [sp500.change, nasdaq.change, cac40.change, btcChg].filter(function(v){ return v < 0; }).length;

// Compact numbers on one line
var numLine = 'S&P ' + arrow(sp500.change) + sign(sp500.change)
  + ' \u00b7 Nasdaq ' + arrow(nasdaq.change) + sign(nasdaq.change)
  + ' \u00b7 BTC '   + arrow(btcChg)        + sign(btcChg);

// Short headline for context (max 80 chars)
var shortHL = '';
if (headline) {
  shortHL = headline.length > 80 ? headline.substring(0, 77) + '...' : headline;
}

// Hook : direct, punchy, context-driven
var tweetHook, tweetCTA;
if (downCount >= 3) {
  tweetHook = CHART_DOWN + ' Les march\u00e9s reculent ce matin.';
  tweetCTA  = 'Quelles valeurs r\u00e9sistent ? Lesquelles acheter ?\nJe publie une analyse IA gratuite chaque matin.';
} else if (downCount <= 1) {
  tweetHook = CHART_UP + ' March\u00e9s en hausse ce matin.';
  tweetCTA  = 'Quels actifs surfer sur cette tendance ?\nJe publie une analyse IA gratuite chaque matin.';
} else {
  tweetHook = CHART + ' March\u00e9s mitiger ce matin.';
  tweetCTA  = 'O\u00f9 se cachent les opportunit\u00e9s ?\nJe publie une analyse IA gratuite chaque matin.';
}

var twitterLines = [tweetHook, '', numLine];
if (shortHL) { twitterLines.push('', '\u00ab ' + shortHL + ' \u00bb'); }
twitterLines.push('', tweetCTA, DOWN_HAND + ' ' + LANDING, '', '#bourse #investissement #crypto');
var twitter = twitterLines.join('\n');

var linkedin = [
  CHART + ' Market Brief ' + DASH + ' ' + today,
  '',
  'Les chiffres cl\u00e9s du matin :',
  '',
  '1. S&P 500 : ' + sign(sp500.change) + ' ' + DASH + ' march\u00e9s US ' + mktSentiment,
  '2. Nasdaq : '  + sign(nasdaq.change) + ' ' + DASH + ' la tech ' + techSentiment,
  '3. CAC 40 : '  + sign(cac40.change)  + ' ' + DASH + ' Europe en territoire ' + euSentiment,
  '4. Bitcoin : ' + sign(btcChg) + ' ' + DASH + ' sentiment ' + cryptoSent + ' sur les cryptos',
  headline ? ('\nHeadline : \u00ab\u00a0' + headline + '\u00a0\u00bb') : '',
  '',
  'Tu veux recevoir cette analyse + les picks d\u2019actions chaque matin ?',
  PTR + ' Abonnement gratuit : ' + LANDING,
  '',
  '#finance #investissement #march\u00e9sfinanciers #crypto #bourse'
].join('\n');

var redditTitle = '[Market Snapshot ' + today + '] S&P 500 ' + sign(sp500.change) + ' | Nasdaq ' + sign(nasdaq.change) + ' | BTC ' + sign(btcChg);

var redditBody = [
  '| Actif | Variation |',
  '|---|---|',
  '| S&P 500 | ' + arrow(sp500.change) + ' ' + sign(sp500.change) + ' |',
  '| Nasdaq | '  + arrow(nasdaq.change) + ' ' + sign(nasdaq.change) + ' |',
  '| CAC 40 | '  + arrow(cac40.change)  + ' ' + sign(cac40.change)  + ' |',
  '| Bitcoin (BTC) | ' + arrow(btcChg) + ' ' + sign(btcChg) + ' |',
  '| Ethereum (ETH) | ' + arrow(ethChg) + ' ' + sign(ethChg) + ' |',
  '| Solana (SOL) | '   + arrow(solChg) + ' ' + sign(solChg) + ' |',
  headline ? ('\n**Headline du jour :** *' + headline + '*') : '',
  '',
  '---',
  '*Analyse IA compl\u00e8te par email chaque matin. Inscription gratuite : [market-reporter](' + LANDING + ')*'
].join('\n');

return [{ json: { twitter: twitter, linkedin: linkedin, redditTitle: redditTitle, redditBody: redditBody } }];
"""

# ── Format Email HTML node : entity-encodes all non-ASCII ──────────────────────
FORMAT_EMAIL_JS = r"""
function encode(s) {
  var out = '';
  for (var i = 0; i < s.length; i++) {
    var c = s.charCodeAt(i);
    // Surrogate pair => single code point as entity
    if (c >= 0xD800 && c <= 0xDBFF && i + 1 < s.length) {
      var lo = s.charCodeAt(i + 1);
      if (lo >= 0xDC00 && lo <= 0xDFFF) {
        var cp = 0x10000 + (c - 0xD800) * 0x400 + (lo - 0xDC00);
        out += '&#' + cp + ';';
        i++;
        continue;
      }
    }
    if (c > 127)      { out += '&#' + c + ';'; continue; }
    if (c === 38)     { out += '&amp;'; continue; }   // &
    if (c === 60)     { out += '&lt;';  continue; }   // <
    if (c === 62)     { out += '&gt;';  continue; }   // >
    out += s[i];
  }
  return out;
}

var d = $input.first().json;
var pre = 'background:#f4f4f4;padding:14px;border-radius:6px;white-space:pre-wrap;font-family:monospace;font-size:13px';
var h3  = 'margin-top:24px;color:#1a1a2e;font-family:sans-serif';

var body = [
  '<html><body style="max-width:680px;margin:auto;font-family:sans-serif">',
  '<h2 style="color:#0f3460">Posts a publier</h2>',
  '<h3 style="' + h3 + '">POST X / TWITTER</h3>',
  '<pre style="' + pre + '">' + encode(d.twitter) + '</pre>',
  '<h3 style="' + h3 + '">POST LINKEDIN</h3>',
  '<pre style="' + pre + '">' + encode(d.linkedin) + '</pre>',
  '<h3 style="' + h3 + '">POST REDDIT</h3>',
  '<p><b>Titre :</b> ' + encode(d.redditTitle) + '</p>',
  '<pre style="' + pre + '">' + encode(d.redditBody) + '</pre>',
  '</body></html>'
].join('');

return [{ json: { emailBody: body } }];
"""

FORMAT_NODE = {
    "parameters": {"jsCode": FORMAT_EMAIL_JS},
    "id":          "node-format-email",
    "name":        "Format Email HTML",
    "type":        "n8n-nodes-base.code",
    "typeVersion": 2,
    "position":    [2160, 624],
}

EMAIL_NODE = {
    "parameters": {
        "sendTo":    RECIPIENT,
        "subject":   "={{ 'Posts a publier -- ' + new Date().toLocaleDateString('fr-FR',{day:'2-digit',month:'short'}) }}",
        "emailType": "html",
        "message":   "={{ $json.emailBody }}",
        "options":   {},
    },
    "id":          "node-email",
    "name":        "Send Email (Posts du jour)",
    "type":        "n8n-nodes-base.gmail",
    "typeVersion": 2.1,
    "position":    [2400, 624],
}


def api(method, path, body=None):
    url  = N8N_URL + path
    data = json.dumps(body, ensure_ascii=True).encode("ascii") if body else None
    req  = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.read().decode('utf-8')}")
        raise


def main():
    print("1. Fetching workflow...")
    wf = api("GET", f"/api/v1/workflows/{WF_ID}")

    # Remove old nodes
    wf["nodes"] = [n for n in wf["nodes"]
                   if n["id"] not in ("node-email", "node-format-email",
                                      "node-prepare-email")]

    # Replace main Code node JS
    code_node = next(n for n in wf["nodes"] if n["id"] == "node-code")
    code_node["parameters"]["jsCode"] = POSTS_JS
    print("   Code node updated (posts with emojis via surrogate pairs).")

    # Add intermediate + email nodes
    wf["nodes"].append(FORMAT_NODE)
    wf["nodes"].append(EMAIL_NODE)
    print("   Format Email HTML + Gmail nodes added.")

    # Connections
    conn = wf.setdefault("connections", {})
    conn.pop("Prepare Email Text", None)
    conn.pop("Format Email HTML", None)

    # Build Social Posts -> Format Email HTML (replace direct-to-email)
    bsp     = conn.setdefault("Build Social Posts", {})
    targets = bsp.setdefault("main", [[]])[0]
    targets[:] = [t for t in targets
                  if t.get("node") not in ("Send Email (Posts du jour)", "Prepare Email Text")]
    if not any(t.get("node") == "Format Email HTML" for t in targets):
        targets.append({"node": "Format Email HTML", "type": "main", "index": 0})

    # Format Email HTML -> Send Email
    conn["Format Email HTML"] = {
        "main": [[{"node": "Send Email (Posts du jour)", "type": "main", "index": 0}]]
    }
    print("   Connections updated.")

    # Strip read-only fields
    for field in READ_ONLY:
        wf.pop(field, None)

    print("2. Pushing updated workflow...")
    result = api("PUT", f"/api/v1/workflows/{WF_ID}", wf)
    print(f"   Done. Workflow version: {result.get('versionCounter', '?')}")


if __name__ == "__main__":
    main()
