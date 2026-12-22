# Subscription (Pro/Max) use for automated Claude Code: what Anthropic's texts say

Checked 2026-12-21. Sources are Anthropic's own pages (legal, support, Claude Code docs, Agent SDK docs, Platform docs). Quotes were pulled with a page-summarising fetch tool, so each quote is a close extraction, not a copy-checked transcript. Verify the exact wording on the live page before relying on it.

## Summary

1. Anthropic's Claude Code legal page says subscription OAuth is for individual Free/Pro/Max/Ultra/Team/Enterprise purchasers and that developers building products, including on the Agent SDK, should use API keys. It says Anthropic does not permit third parties to offer claude.ai login in their apps or to route requests through subscription credentials for their users.
2. Anthropic's own docs also document headless use of a personal subscription: `claude setup-token` makes a one-year `CLAUDE_CODE_OAUTH_TOKEN` "for CI pipelines and scripts". Whether a fleet of unattended sandboxes on one owner's subscriptions fits "ordinary, individual usage" is not settled.
3. Multiple accounts: no official text found that bans holding several personal subscriptions. The Usage Policy bans creating multiple accounts to evade detection or a ban, bypassing restrictions, and reselling or proxying access. Using accounts to rotate past limits is not addressed in those words. Interpretation: rotation to get around limits is the risk area. Not settled.
4. Limits: Pro and Max have a five-hour session limit and a weekly limit, shared by Claude and Claude Code. Usage credits are Anthropic's stated route past limits. The `claude -p` and Agent SDK runs on a subscription draw from the same plan limits. Anthropic publishes no token or hour counts on these pages.
5. For server and automated work Anthropic points to API keys (Console), Team/Enterprise seats, Claude Code on the web (subscription-backed, counts against plan limits), and Managed Agents (API key, beta). Dates are mixed: several support pages show only "Updated this week". Several secondary reports conflict with each other on 2026 policy changes; those are marked not settled.

## (a) Pro/Max subscription to authenticate Claude Code headless on one's own servers

- Claude Code legal page, "Authentication and credential use" (https://code.claude.com/docs/en/legal-and-compliance). No date shown.
  - "OAuth authentication is intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications."
  - "Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code as described under *Can customers offer Claude Code in their products?* above."
  - "Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK." (section "Acceptable use", same page)
- Claude Code auth docs (https://code.claude.com/docs/en/authentication). No date shown.
  - Subscription login is the default for Pro, Max, Ultra, Team and Enterprise users (precedence item 7).
  - "`claude setup-token`: For CI pipelines, scripts, or other environments where interactive browser login isn't available, generate a one-year OAuth token". It "authenticates with your Claude subscription and requires a Pro, Max, Ultra, Team, or Enterprise plan."
  - "This token ... can't establish Remote Control sessions or fetch claude.ai connectors."
- Headless docs (https://code.claude.com/docs/en/headless). No date shown.
  - `--bare`: "In this mode, Claude Code doesn't use your claude.ai login, your Console login, or the `CLAUDE_CODE_OAUTH_TOKEN` variable." So bare mode needs an API key.
- Interpretation: the docs endorse a scripted subscription token for CI-type use. The Legal page limits subscription OAuth to "ordinary use". Whether 24/7 unattended sandboxes on one subscription are "ordinary" is not settled. Anthropic gives no numeric threshold.

## (b) Agent SDK or third-party tools with subscription (OAuth) credentials

- Agent SDK overview, note (https://code.claude.com/docs/en/agent-sdk/overview). No date shown.
  - "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead."
  - The same page says SDK use "is governed by Anthropic's Commercial Terms of Service, including when you use it to power products and services that you make available to your own customers and end users."
- Claude Code legal page, "Authentication and credential use" (same URL as (a)):
  - "Developers building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication through Claude Console or a supported cloud provider. Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users. Moreover, developers may not collect, store, or intermediate Claude.ai credentials or session tokens — sign-in to a Claude account must complete through Anthropic's own flow."
- Tension, not settled: the SDK page says the SDK is governed by the Commercial Terms, while the Legal page says Pro/Max users of Claude Code are under the Consumer Terms. Which terms govern an owner's own SDK run on subscription credentials is not settled.
- Consumer Terms of Service, effective Oct 8, 2025 (https://www.anthropic.com/legal/consumer-terms), Section 3, item 7 (automated access):
  - "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it" ... "to access the Services through automated or non-human means, whether through a bot, script, or otherwise."
  - Section 3 also lists "To crawl, scrape, or otherwise harvest data or information from our Services other than as permitted under these Terms."
- Commercial Terms, effective Jun 17, 2025 (https://www.anthropic.com/legal/commercial-terms): "They govern Customer's use of Anthropic API keys." The fetched text has no clause on automated access. "Services under these Terms are not for consumer use."
- Interpretation: a tool that drives Claude Code with subscription tokens for the owner's own runs is not a third-party product. It is still an "automated" use under Consumer Terms item 7, which is allowed only where Anthropic "explicitly permit[s]" it. The `setup-token` docs are the closest explicit permission. Not settled.
- Secondary reports (not Anthropic sources, not relied on): reports of a January-April 2026 block on subscription OAuth in third-party harnesses, and of a May 2026 reinstatement, conflict with each other. Not settled. Anthropic's own pages found here do not date any such change.

## (c) Several subscriptions: switching, sharing, rotating past limits

- Consumer Terms, Section 2 (https://www.anthropic.com/legal/consumer-terms):
  - "You may not share your Account login information, Anthropic API key, or Account credentials with anyone else" ... "or make your Account available to anyone else."
  - "You are responsible for all activity occurring under your Account."
- Usage Policy, "Do Not Abuse Our Platform", effective Dec 8, 2026 (https://www.anthropic.com/legal/aup). Quotes below are the fetch summary's extraction:
  - "Coordinate malicious activity across multiple accounts, or create multiple accounts, to avoid detection"
  - "Circumvent a ban through the use of a different account, such as the creation of a new account"
  - "Intentionally bypass or interfere with capabilities, restrictions, or guardrails established within our products"
  - "Resell, proxy, or otherwise provide access to Claude through unauthorized means"
  - "services that route requests through consumer subscriptions" (listed as prohibited; the exact context is not confirmed)
  - "Use outputs to train an AI model (e.g., 'model scraping' or 'model distillation') without prior authorization from Anthropic"
- Claude Code auth docs, "Log in with multiple accounts" (https://code.claude.com/docs/en/authentication). Official and undated. Setting `CLAUDE_CONFIG_DIR` per account is described as a way to "stay signed in to multiple accounts at once, such as work and personal accounts." The page does not mention limits, rotation, or load-spreading.
- Support article on Pro/Max use (https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan), "Updated this week" (no date). Limits are "shared across Claude and Claude Code, meaning all activity in both tools counts against the same limits."
- Interpretation: the Usage Policy text does not say "rotating subscriptions to get around a limit" is banned. It bans circumvention of restrictions, multiple accounts to evade detection or a ban, and proxying or reselling. Whether rotation counts as "bypassing restrictions" is not settled. The Commercial and Consumer Terms forbid sharing credentials with others, so a tool that lets several people or tenants draw on one owner's login would be sharing.
- Unverified secondary report: that Anthropic staff said multiple Max accounts are "not against terms of service" (reported by third-party blogs; not located on an Anthropic page). Not settled.

## (d) Usage limits and weekly limits

- Support article (https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan), "Updated this week":
  - "Pro and Max plans have a five-hour session limit and a weekly limit."
  - "Ultra plans have a weekly limit, and verified Ultra accounts don't have a five-hour session limit."
  - "Max and Ultra plans also have a separate weekly limit for Fable."
  - "These limits are shared across Claude and Claude Code, meaning all activity in both tools counts against the same limits."
  - "Enable usage credits to keep using Claude with your Pro plan after you reach your five-hour session limit" (Max and Ultra variants also given).
  - "Monthly API credits included with the Max plan can't be used in Claude Code or the Claude apps, including for usage credits."
  - Setting `ANTHROPIC_API_KEY` makes Claude Code "use this API key for authentication instead of your Claude subscription" and bill API usage.
- Cloud sessions, Claude Code docs (https://code.claude.com/docs/en/claude-code-on-the-web). No date shown: "It counts toward your plan's usage limits alongside the rest of your Claude and Claude Code usage, and there's no separate charge for the cloud VM."
- Amounts, exact reset rules, and how usage is measured: Anthropic's pages found here do not give numbers. Third-party sites give multiples (Max 5x Pro) and reset timings. Not settled; not used.

## (e) What Anthropic recommends for automated and server workloads

- API key via Claude Console: Agent SDK overview and Legal page (above). Bedrock, Vertex AI and Foundry are named as alternatives.
- Claude for Teams or Enterprise: "Claude for Teams and Enterprise provide the best experience for organizations using Claude Code" (https://code.claude.com/docs/en/authentication). Subscription-backed, with central billing.
- Team and Max monthly API credits, support article (https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans), "Updated this week":
  - "Max, Ultra, and Team plans include monthly credits for the Claude Platform." "Free, Pro, and Enterprise plans aren't eligible."
  - Max $100 per month, Ultra $200, Team $20 per Standard seat and $100 per Premium seat, pooled and "capped at $500".
  - Covers "The Claude API", "Claude Managed Agents", "The Claude Agent SDK", and `claude -p` only "when you run it yourself with an API key from your linked Console organization."
  - "Interactive Claude Code in the terminal, IDE, desktop, or web" is excluded.
- Agent SDK with subscription, support article (https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan), last shown date October 30, 2026:
  - "when you're signed in with your Claude plan, the Claude Agent SDK and claude -p still draw from your subscription limits." (October 7 update)
  - "Claude Max, Ultra, and Team plans now include monthly API credits." (October 7 update)
  - "We've paused the previously-announced changes to Claude Agent SDK usage." (June 15 update). The page does not say whether the monthly credits are paused. Secondary sources give conflicting accounts of this; not settled.
- Managed Agents, Platform docs (https://platform.claude.com/docs/en/managed-agents/overview). Status beta; no date shown. "To get started, you need: 1. A Claude API key from the Claude Console." It can run in "an Anthropic-managed cloud sandbox, or a self-hosted sandbox on your own infrastructure." It is "Not eligible for ZDR" and not HIPAA eligible.
- Claude Code on the web (https://code.claude.com/docs/en/claude-code-on-the-web). Available on Pro, Max, Ultra and Team, and to Enterprise seats with Claude Code. Sessions "by default ... runs on infrastructure Anthropic manages, or on your organization's self-hosted environment." Usage counts against plan limits.
- Claude Code legal page, hosting Claude Code in one's own products (https://code.claude.com/docs/en/legal-and-compliance). It covers "hosted sandboxes or other agent infrastructure". Conditions include:
  - "The Claude Code binary must not be modified."
  - "Customers may not pay for, resell, or intermediate Claude usage on their end users' behalf. Each end user must authenticate with their own Anthropic API key, Claude subscription plan credentials, or 3P inference provider credential."
  - Interpretation: for the owner's own sandboxes, the rule that matters is whether the sandboxes serve other people. A tool that rotates subscriptions for others would fall under "intermediate" and "on their end users' behalf". Not settled for an owner-only setup.

## Gaps and not settled

- No Anthropic page found that explicitly permits or forbids running many unattended Claude Code sessions on one subscription.
- No Anthropic page found that addresses rotating several subscriptions to avoid limits.
- The Consumer-versus-Commercial governing-terms question for the Agent SDK on subscription credentials is open (see (b)).
- The Agent SDK credit status (paused or in force) is unclear across Anthropic's own pages (see (e)).
- The Legal page is undated. The Pro/Max support article and the monthly credit article show only "Updated this week."

## Sources

- https://www.anthropic.com/legal/consumer-terms (effective Oct 8, 2025)
- https://www.anthropic.com/legal/commercial-terms (effective Jun 17, 2025)
- https://www.anthropic.com/legal/aup (effective Dec 8, 2026)
- https://code.claude.com/docs/en/legal-and-compliance (no date)
- https://code.claude.com/docs/en/authentication (no date)
- https://code.claude.com/docs/en/headless (no date)
- https://code.claude.com/docs/en/agent-sdk/overview (no date)
- https://code.claude.com/docs/en/claude-code-on-the-web (no date)
- https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan ("Updated this week")
- https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan (page date October 30, 2026)
- https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans ("Updated this week")
- https://platform.claude.com/docs/en/managed-agents/overview (beta; no date)
