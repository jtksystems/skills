#!/usr/bin/env node
// Close the loop on a Linear card from inside a working thread.
// Usage: node card-done.mjs <IDENTIFIER> <lane> [--comment-file <path>] [--comment <text>]
// Lanes: inbox | next | doing | waiting | done | cancelled
// Prints one JSON object on stdout.

import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';

const IDENT = /^[A-Z][A-Z0-9]{1,9}-\d+$/;
const LANES = ['inbox', 'next', 'doing', 'waiting', 'done', 'cancelled'];

function die(msg, fix) {
  console.error(`card-done: ${msg}`);
  if (fix) console.error(`fix:       ${fix}`);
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
  if (!r.ok) die(`Linear API returned HTTP ${r.status}`);
  const j = await r.json();
  if (j.errors) die(`Linear API error — ${j.errors.map((e) => e.message).join('; ')}`);
  return j.data;
}

const args = process.argv.slice(2);
const rawId = args[0];
const rawLane = args[1];
if (!rawId || !rawLane) die('need a card identifier and a lane',
  `usage: card-done.mjs <IDENTIFIER> <${LANES.join('|')}> [--comment-file <path>] [--comment <text>]`);

const id = rawId.trim().toUpperCase();
if (!IDENT.test(id)) die(`"${rawId}" is not a card identifier`, 'expected something like JAM-56');

const lane = rawLane.trim().toLowerCase();
if (!LANES.includes(lane)) die(`"${rawLane}" is not a lane`, `one of ${LANES.join(', ')}`);

let comment = '';
const ci = args.indexOf('--comment');
const cf = args.indexOf('--comment-file');
if (cf !== -1 && args[cf + 1]) {
  try { comment = readFileSync(args[cf + 1], 'utf8'); }
  catch (e) { die(`could not read the comment file (${e.message})`); }
} else if (ci !== -1 && args[ci + 1]) {
  comment = args[ci + 1];
}

const tok = token();

// ⛔ Resolve the lane against the card's OWN team. Never hard-code a state id:
// a card can belong to a team this thread has never seen.
const data = await gql(tok, `query($id: String!) {
  issue(id: $id) { id identifier url state { name } team { id name states { nodes { id name } } } }
}`, { id });

if (!data.issue) die(`no issue ${id} is visible to this token`);

const wanted = { inbox: 'Inbox', next: 'Next', doing: 'Doing', waiting: 'Waiting', done: 'Done', cancelled: 'Cancelled' }[lane];
const states = data.issue.team.states.nodes;
const target = states.find((s) => s.name.toLowerCase() === wanted.toLowerCase());
if (!target) {
  die(`team "${data.issue.team.name}" has no state named "${wanted}"`,
    `states on that team are ${states.map((s) => s.name).join(', ')}`);
}

const from = data.issue.state?.name ?? 'unknown';
const out = { identifier: data.issue.identifier, url: data.issue.url, from, to: target.name, commented: false };

if (comment.trim()) {
  const c = await gql(tok, `mutation($i: String!, $b: String!) {
    commentCreate(input: { issueId: $i, body: $b }) { success }
  }`, { i: data.issue.id, b: comment });
  out.commented = c.commentCreate.success === true;
}

const u = await gql(tok, `mutation($i: String!, $s: String!) {
  issueUpdate(id: $i, input: { stateId: $s }) { success }
}`, { i: data.issue.id, s: target.id });
out.moved = u.issueUpdate.success === true;

if (!out.moved) die(`Linear refused the state change on ${id}`);
console.log(JSON.stringify(out, null, 2));
