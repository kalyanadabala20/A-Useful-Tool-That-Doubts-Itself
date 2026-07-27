# AI USE DISCLOSURE

**Tool(s) used:** Claude (Anthropic), via the chat interface. Web search was used
through Claude to locate and pull the sponsorship data (DOL OFLC LCA disclosure
records, as indexed by h1bdata.info for the title "Supply Chain Analyst").

**Portions assisted:** Claude drafted essentially all of the Tier-1 build — the
repo scaffold and package structure, the Chapter 11 Bayesian Role Scorer, the
Monte-Carlo uncertainty engine, the CSV loader enforcing the verified-data
contract, the bias-audit module, the CLI, and the first draft of the validation
report. Claude also retrieved and structured the real DOL LCA sponsorship data
and tightened the wording of my Frictional Journal entries from my own inputs.

**How used:** I used Claude to draft the tool and a first-pass validation, which
I then supervised and audited. I chose the domain (Supply Chain Analyst, to match
my own search), set the fit profile to my background, supplied my genuine
going-in predictions before the build, and then ran the engine myself — including
the `--gate-mode vote` audit that exposed the gate-as-vote bug and the bias audit
on the real sponsorship tiers.

**What I changed:** I directed the domain and the candidate set toward real
Supply Chain Analyst roles; I ran the honest run and the vote-mode gate check and
confirmed the gate collapses an impossible role only in the correct multiplier
mode; and I own the outstanding policy call (Unknown→0 vs Unknown→prior). For
full honesty about the split: Claude caught its *own* first-draft composite error
— where role quality was an additive vote, letting a high-fit non-sponsor score
"Consider" and defeating Chapter 11's central claim — and corrected it so quality
can only demote. I verified that fix against the book's worked example rather than
taking it on trust.

**What the AI could not do:**
The engine scored my fit for the **Meta** Supply Chain Analyst role at **0.55**
(Consider). That number is a document-similarity match: it saw the overlap
between my supply-chain-analytics keywords (SQL, Power BI, Tableau, Python,
"supply chain") and the posting. What it could **not** see is that my real depth
is in **strategic sourcing and procurement** — supplier negotiation, category
management, cost-out — and that a big-tech hardware supply-chain-analyst role
weights that depth differently than the surface keyword overlap implies. So 0.55
**oversells** my true fit there: the match is real on paper and thin in
substance. Only my own procurement experience (Flipkart, the Pfizer sourcing
project) let me judge that the model's number was too generous — the keyword
co-occurrence it optimized would not survive a hiring manager who knows the
difference between sourcing depth and supply-chain-operations breadth. The model
can compute the similarity; it cannot know which side of that line I fall on.
