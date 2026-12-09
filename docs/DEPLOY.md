# Deploying AMR Jagruti

The backend (FastAPI, `backend/`) goes on **Render**. The frontend (Next.js) goes on **Vercel**. The browser only ever talks to Vercel: the Next.js `/api/*` routes forward requests to the backend server-side and keep the sign-in token in an httpOnly cookie. The OpenAI key lives only on the backend.

Nothing in this guide has been deployed yet. These are the steps and settings to use.

## Before you start

- **Rotate the OpenAI key.** The key used during development has been pasted into chat more than once. Create a new key in the OpenAI dashboard, delete the old one, and use only the new key below. Never put it in a file in Git or in any `NEXT_PUBLIC_*` variable.
- Decide on accounts. On first start, the backend creates the demo accounts `asha`, `asha2` and `supervisor`. For a hosted copy, either give them strong passwords (step 1) or create real accounts and switch the demo accounts off (step 4).
- The repository must be on GitHub, and you need accounts on Render and Vercel.

## 1. Backend on Render

1. In Render choose **New → Blueprint**, pick the repository, and Render reads `render.yaml` from the repo root.
2. Render asks for the values marked `sync: false`:

   | Variable | Value |
   |---|---|
   | `OPENAI_API_KEY` | the new key |
   | `FRONTEND_ORIGIN` | your Vercel URL, e.g. `https://amr-jagruti.vercel.app` (fill in after step 2, then redeploy) |
   | `DEMO_ASHA_PASSWORD` | a strong password (used for `asha` and `asha2`) |
   | `DEMO_SUPERVISOR_PASSWORD` | a strong password |

3. Deploy. When it is live, open `https://<your-service>.onrender.com/health`; it should return `"ok": true`.

The blueprint uses a paid **starter** instance with a 1 GB disk mounted at `/var/data`, and sets `DATA_DIR=/var/data`. That is where the three SQLite files live: sessions and accounts, the quiz bank, and agent sessions. On Render's free plan there is no disk, so every deploy or restart wipes all data. That is fine for a demo only.

## 2. Frontend on Vercel

1. In Vercel choose **Add New → Project** and import the repository. The framework is detected as Next.js and the root is the repo root.
2. Add one environment variable:

   | Variable | Value |
   |---|---|
   | `BACKEND_URL` | `https://<your-service>.onrender.com` (no trailing slash) |

   `COOKIE_SECURE` is optional. The sign-in cookie is marked Secure automatically on HTTPS, including behind Vercel's proxy. Set it to `true` or `false` only to override the detection.
3. Deploy, then put the Vercel URL into `FRONTEND_ORIGIN` on Render (step 1) and redeploy the backend.

## 3. Load starter content

In the Render service's **Shell** tab:

```
python seed_quizzes.py
```

This publishes 4 starter quizzes (English and Kannada) from the approved question bank. It makes no model calls and is safe to run again.

## 4. Real accounts (optional)

In the Render shell:

```
python manage_users.py add savitha "Savitha K" asha --district Mysuru --block Hunsur
python manage_users.py add anand "Dr. Anand" supervisor --district Mysuru
python manage_users.py list
```

The script asks for each password; it never goes into shell history. Then set `SEED_DEMO_USERS=false` in Render. The existing demo accounts stay in the database until removed, so give them strong passwords as well.

## 5. Check it works

- Sign in on the Vercel URL as an ASHA. Run a household session from the home page through to the summary. Open **How this session was built** at the end.
- Open **Profile**, save your details, then open Profile on another device. The details should come from the account.
- Open a starter quiz from the quiz list and submit it.
- Sign in as the supervisor and open the dashboard.

## Costs and limits

- Every agent step calls the model. In the evaluation, one full session plus the other scenarios came to about 48,000 tokens per run of 34 scenarios (see `backend/eval/runs/`). A single household session is a small fraction of that.
- Per-session call limits are set by `AGENT_TURN_MAX_CALLS` and `AGENT_SESSION_MAX_CALLS`.
- To run without any model calls, set `OPENAI_MOCK=true`. Agents then fall back to their rules, and quiz generation is disabled.

## What this deployment is not

This is a student prototype. Content review is AI-assisted, and Kannada text needs a native speaker's check. It has no clinical approval. Keep the "educational prototype" notices visible, and do not present it as an official NHM, NCDC or WHO service.
