# Multi-Spectrum User Guide (7 Stakeholder Personas)

This single platform adapts its scoring weights, executive narrative, and pitch deliverables across **7 distinct audiences**:

| CLI Flag (`--persona`) | Stakeholder | What the Agent Optimizes For |
|---|---|---|
| `brand` | **Brand & Advertiser** | Brand-safety filtering, audience sentiment lift, CPM efficiency, ROAS protection |
| `agency` | **Talent Agency & MCN** | Roster differentiation, KNN comparable IP comps, pitch deck automation |
| `creator` | **Independent Creator** | Title hooks, 2D-CNN thumbnail lift, optimal UTC upload windows, rate card defense |
| `media_buyer` | **Media Buyer & Ad Ops** | Multi-region CPM arbitrage, \$50K budget allocation formulas in `.xlsx` |
| `studio` | **IP Licensor & Studio** | Multi-region portability, topic durability, franchise potential |
| `investor` | **Investor & VC Analyst** | Revenue run-rate estimates, momentum tiers, quantitative due diligence |
| `researcher` | **Educator & AI Researcher** | Ablation benchmarks, training convergence curves, SQL↔Hadoop parity |

## Generating a Tailored Pitch Pack

```bash
python -m youtube_ip_agent.cli run-all --persona brand
python -m youtube_ip_agent.cli run-all --persona creator
python -m youtube_ip_agent.cli run-all --persona investor
```

## Importing Deliverables into Google Workspace (Free, No API)
- **Google Docs**: Upload `outputs/pitch_pack/YouTube_IP_Brief_<persona>.docx` to Google Drive → Open with Google Docs.
- **Google Sheets**: Upload `outputs/pitch_pack/YouTube_IP_Media_Plan_<persona>.xlsx` to Google Drive → Open with Google Sheets (all formulas stay live!).
- **Google Slides**: Upload `outputs/pitch_pack/YouTube_IP_Pitch_Deck_<persona>.pptx` to Google Drive → Open with Google Slides.
- **Interactive Web View**: Double-click `outputs/pitch_pack/executive_dashboard.html` in any browser.
