/**
 * Optional Cloudflare Worker Cron Trigger -> GitHub Actions `workflow_dispatch`.
 * Fires on the exact minute (no GitHub Actions cron jitter) and requires ZERO Mac dependency.
 *
 * Secret required in Cloudflare Workers:
 *   wrangler secret put GITHUB_PAT   # Fine-grained PAT with Actions: Read and write on suryavanshi-cmd/youtube
 */
async function triggerGitHubFactory(env, briefId = "") {
  const url = `https://api.github.com/repos/${env.GITHUB_OWNER}/${env.GITHUB_REPO}/actions/workflows/${env.GITHUB_WORKFLOW}/dispatches`;
  const body = {
    ref: env.GITHUB_REF || "main",
    inputs: briefId ? { brief_id: briefId } : {},
  };
  const res = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${env.GITHUB_PAT}`,
      Accept: "application/vnd.github+json",
      "User-Agent": "cloudflare-worker-youtube-factory",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`GitHub dispatch failed (${res.status}): ${errText}`);
  }
  return { ok: true, status: res.status, ref: body.ref };
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(triggerGitHubFactory(env));
  },
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/health") {
      return Response.json({ ok: true, worker: "youtube-factory-scheduler", repo: `${env.GITHUB_OWNER}/${env.GITHUB_REPO}` });
    }
    return new Response("Use Cloudflare Cron Triggers or /health", { status: 404 });
  },
};
