#!/usr/bin/env node
// Fetch one Linear issue into a working brief on disk.
// Usage: node card.mjs <IDENTIFIER> [skill-name]
// Prints one JSON object on stdout. Every human-readable note goes to stderr.

import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync, existsSync, rmSync } from 'node:fs';
import { homedir } from 'node:os';
import path from 'node:path';

const IDENT = /^[A-Z][A-Z0-9]{1,9}-\d+$/;
const UPLOAD = /https:\/\/uploads\.linear\.app\/[A-Za-z0-9/_-]+/g;

const EXT = {
  'application/pdf': '.pdf', 'image/png': '.png', 'image/jpeg': '.jpg',
  'image/gif': '.gif', 'image/webp': '.webp', 'image/svg+xml': '.svg',
  'text/plain': '.txt', 'text/markdown': '.md', 'text/csv': '.csv',
  'application/json': '.json', 'application/zip': '.zip',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': '.xlsx',
};

function die(msg, fix) {
  console.error(`card: ${msg}`);
  if (fix) console.error(`fix:  ${fix}`);
  process.exit(1);
}

function token() {
  // 1. A plain environment variable. Simplest, and what most people will use.
  if (process.env.LINEAR_API_KEY) return process.env.LINEAR_API_KEY.trim();

  // 2. A 1Password secret reference, so the key never sits on disk. Override the
  //    default with LINEAR_TOKEN_OP_REF when your vault or item is named differently.
  const ref = process.env.LINEAR_TOKEN_OP_REF || 'op://Business/LINEAR_API_TOKEN/credential';
  try {
    return execFileSync('op', ['read', ref], {
      encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'],
    }).trim();
  } catch (e) {
    die(
      `no Linear token available (${e.message.split('\n')[0]})`,
      'set LINEAR_API_KEY, or install the 1Password CLI and set LINEAR_TOKEN_OP_REF to your secret reference',
    );
  }
}

async function gql(tok, query, variables) {
  const r = await fetch('https://api.linear.app/graphql', {
    method: 'POST',
    headers: { Authorization: tok, 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, variables }),
  });
  if (!r.ok) die(`Linear API returned HTTP ${r.status}`, 'the token may be revoked or lack access to this team');
  const j = await r.json();
  if (j.errors) {
    const msg = j.errors.map((e) => e.message).join('; ');
    if (/not found/i.test(msg)) {
      die(`no issue ${variables.id} is visible to this token`,
        'check the identifier, and that the token can see that team');
    }
    die(`Linear API error. ${msg}`);
  }
  return j.data;
}

const QUERY = `query($id: String!) {
  issue(id: $id) {
    id identifier title description url createdAt updatedAt
    state { name type }
    project { name }
    labels { nodes { name } }
    parent { identifier title }
    children { nodes { identifier title state { name } } }
    attachments { nodes { id url title subtitle sourceType } }
    comments { nodes { body createdAt user { displayName } } }
  }
}`;

/** Strip an optional leading / or $ so both spellings of a skill name work. */
const normSkill = (s) => (s ? s.trim().replace(/^[/$]+/, '').trim() : '');

/** Line one of the description, when it is a bare /skill-name or $skill-name. */
function skillFromBody(desc) {
  const first = (desc ?? '').split('\n').find((l) => l.trim().length > 0);
  const m = first && first.trim().match(/^[/$]([a-z0-9][a-z0-9:_-]*)$/i);
  return m ? m[1] : '';
}

/** Everything after a line-one skill directive, so the brief holds no command. */
function bodyWithoutDirective(desc, used) {
  if (!used) return desc ?? '';
  const lines = (desc ?? '').split('\n');
  const i = lines.findIndex((l) => l.trim().length > 0);
  return lines.slice(i + 1).join('\n').replace(/^\n+/, '');
}

const safeName = (s, fallback) => {
  const c = (s ?? '').normalize('NFKD')
    .replace(/[^\w.\- ]+/g, '')
    .replace(/\.{2,}/g, '.')          // no traversal, even though / is already gone
    .replace(/^[.\-]+/, '')
    .trim().replace(/\s+/g, '-').slice(0, 80);
  return c || fallback;
};

/** Second attachment called "Screenshot" must not overwrite the first. */
function uniqueName(used, base, ext) {
  let name = `${base}${ext}`;
  for (let n = 2; used.has(name.toLowerCase()); n += 1) name = `${base}-${n}${ext}`;
  used.add(name.toLowerCase());
  return name;
}

const MAX_BYTES = 64 * 1024 * 1024;

/**
 * ⛔ THE TOKEN GOES TO uploads.linear.app AND NOWHERE ELSE. A Linear attachment can be any
 * URL — a GitHub pull request, a Slack thread, a page somebody chose. Sending the API key
 * with those requests hands it to whoever controls that host, and attaching a link is not a
 * privileged act. Anything off-host is recorded as a link and never fetched.
 */
const isLinearUpload = (url) => {
  try { return new URL(url).hostname === 'uploads.linear.app'; } catch { return false; }
};

async function download(tok, url, dir, label, index, used) {
  let r;
  try {
    r = await fetch(url, { headers: { Authorization: tok } });
  } catch (e) {
    return { url, ok: false, note: `request failed. ${e.message}` };
  }
  if (!r.ok) {
    return { url, ok: false, status: r.status, note: r.status === 401 ? 'token rejected' : 'fetch failed' };
  }

  const declared = Number(r.headers.get('content-length') ?? 0);
  if (declared > MAX_BYTES) {
    return { url, ok: false, bytes: declared, note: `larger than the ${MAX_BYTES} byte cap, not downloaded` };
  }

  const ct = (r.headers.get('content-type') ?? '').split(';')[0].trim();
  const buf = Buffer.from(await r.arrayBuffer());
  if (buf.length > MAX_BYTES) {
    return { url, ok: false, bytes: buf.length, note: `larger than the ${MAX_BYTES} byte cap, discarded` };
  }

  const base = safeName(label, `attachment-${index + 1}`);
  const ext = path.extname(base) ? '' : (EXT[ct] ?? '.bin');
  const file = path.join(dir, uniqueName(used, base, ext));
  writeFileSync(file, buf);
  return { url, ok: true, file: path.relative(path.dirname(dir), file), bytes: buf.length, contentType: ct };
}

// ── main ────────────────────────────────────────────────────────────────────
const [rawId, rawSkill] = process.argv.slice(2);
if (!rawId) die('no card identifier given', 'usage: card.mjs <IDENTIFIER> [skill-name]');

const id = rawId.trim().toUpperCase();
if (!IDENT.test(id)) die(`"${rawId}" is not a card identifier`, 'expected something like JAM-56');

const tok = token();
const { issue } = await gql(tok, QUERY, { id });
if (!issue) die(`no issue ${id} is visible to this token`, 'check the identifier, and that the token can see that team');

const argSkill = normSkill(rawSkill);
const bodySkill = argSkill ? '' : skillFromBody(issue.description);
const skill = argSkill || bodySkill;
const skillSource = argSkill ? 'argument' : (bodySkill ? 'description' : 'none');

const root = path.join(homedir(), '.claude', 'cards', id);
if (existsSync(root)) rmSync(root, { recursive: true, force: true });
const attDir = path.join(root, 'attachments');
mkdirSync(attDir, { recursive: true });

const labels = issue.labels.nodes.map((l) => l.name);
const body = bodyWithoutDirective(issue.description, bodySkill);

const header = [
  `# ${issue.identifier} — ${issue.title}`,
  '',
  `- **Link** ${issue.url}`,
  `- **State** ${issue.state?.name ?? 'unknown'}`,
  `- **Project** ${issue.project?.name ?? 'none'}`,
  labels.length ? `- **Labels** ${labels.join(', ')}` : null,
  issue.parent ? `- **Parent** ${issue.parent.identifier} — ${issue.parent.title}` : null,
  issue.children.nodes.length
    ? `- **Sub-issues** ${issue.children.nodes.map((c) => `${c.identifier} (${c.state?.name})`).join(', ')}`
    : null,
  '',
  '---',
  '',
].filter((l) => l !== null).join('\n');


const comments = issue.comments.nodes;
if (comments.length) {
  const md = comments
    .map((c) => `## ${c.user?.displayName ?? 'unknown'} — ${c.createdAt}\n\n${c.body}\n`)
    .join('\n---\n\n');
  writeFileSync(path.join(root, 'comments.md'), `# Comments on ${id}\n\n${md}`);
}

const targets = [
  ...issue.attachments.nodes.map((a) => ({ url: a.url, label: a.title, sourceType: a.sourceType, subtitle: a.subtitle })),
  ...[...new Set((issue.description ?? '').match(UPLOAD) ?? [])].map((u, i) => ({ url: u, label: `embedded-${i + 1}` })),
];

// A card's attachments are two different things wearing one name. Files live on Linear's
// upload host and are fetched. Everything else is a link somebody pinned to the card, and
// a link is not a download failure.
const seen = new Set();
const files = [];
const links = [];
for (const t of targets) {
  if (seen.has(t.url)) continue;
  seen.add(t.url);
  if (isLinearUpload(t.url)) files.push(t);
  else links.push({ url: t.url, title: t.label || t.url, subtitle: t.subtitle ?? null, sourceType: t.sourceType ?? null });
}

const used = new Set();
const results = [];
for (const [i, t] of files.entries()) results.push(await download(tok, t.url, attDir, t.label, i, used));
if (!results.length) rmSync(attDir, { recursive: true, force: true });

// ⛔ The brief is written AFTER the downloads, so an embedded image or file can point at
// the local copy instead of a URL the agent has no credential for.
const localFor = new Map(results.filter((r) => r.ok).map((r) => [r.url, r.file]));
const linkedBody = body.replace(UPLOAD, (u) => localFor.get(u) ?? u);
const linkList = links.length
  ? `\n\n---\n\n## Links pinned to this card\n\n${links
      .map((l) => `- [${l.title}](${l.url})${l.subtitle ? ` — ${l.subtitle}` : ''}`)
      .join('\n')}\n`
  : '';
writeFileSync(
  path.join(root, 'brief.md'),
  `${header}${linkedBody || '_This card has no description._'}${linkList}\n`,
);

const failed = results.filter((r) => !r.ok);
if (failed.length) console.error(`card: ${failed.length} of ${results.length} attachment(s) failed to download`);

console.log(JSON.stringify({
  identifier: issue.identifier,
  title: issue.title,
  url: issue.url,
  state: issue.state?.name ?? null,
  project: issue.project?.name ?? null,
  labels,
  dir: root,
  brief: path.join(root, 'brief.md'),
  comments: comments.length ? path.join(root, 'comments.md') : null,
  commentCount: comments.length,
  attachments: results,
  attachmentsOk: results.filter((r) => r.ok).length,
  attachmentsFailed: failed.length,
  links,
  skill: skill || null,
  skillSource,
}, null, 2));
