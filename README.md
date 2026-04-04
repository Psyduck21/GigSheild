# ClaimPulse — Parametric Income Insurance for India's Delivery Economy

> **Guidewire DEVTrails 2026 | University Hackathon**
> Phase 1 Submission | Deadline: March 20, 2026

---

## 🏆 Phase 2: Automation & Protection Deliverables

### 📹 2-Minute Demo Video
You can find the automated browser walkthrough of the Phase 2 requirements (Registration, Worker Status, AI Constraints, Claims, Admin UI) here:
![Phase 2 Demo Video](/home/heisenberg/.gemini/antigravity/brain/236a2059-9c9a-4a0b-80d1-297f2d0e4b75/phase_2_demo_1775296262427.webp)

### 🔐 Admin Control Center Access
To view the AI risk forecast metrics and fraud prevention matrices, run the application locally and use these credentials at `http://localhost:5173/login`:
- **Username:** `admin`
- **Password:** `admin123`
*(Select the "Admin" role at the bottom of the form before submitting)*

---

## Table of Contents

- [Inspiration](#inspiration)
- [What ClaimPulse Does](#what-claimpulse-does)
- [Problem Statement](#problem-statement)
- [Target Persona — Who Is Our User, Really?](#target-persona--who-is-our-user-really)
- [Real-World Scenarios](#real-world-scenarios)
- [Application Workflow](#application-workflow)
- [Weekly Premium Model](#weekly-premium-model)
- [Parametric Trigger System](#parametric-trigger-system)
- [Zero-Touch Claims Experience](#zero-touch-claims-experience)
- [Fraud Detection System](#fraud-detection-system)
- [Adversarial Defense & Anti-Spoofing Strategy](#adversarial-defense--anti-spoofing-strategy)
- [Instant Payout System](#instant-payout-system)
- [Dashboards](#dashboards)
- [Platform Decision](#platform-decision)
- [AI and ML Architecture — How It Actually Works](#ai-and-ml-architecture--how-it-actually-works)
- [How We Built It](#how-we-built-it)
- [Challenges We Ran Into](#challenges-we-ran-into)
- [Accomplishments We're Proud Of](#accomplishments-were-proud-of)
- [What We Learned](#what-we-learned)
- [Project Roadmap & What's Next](#project-roadmap--whats-next)
- [Coverage Exclusions](#coverage-exclusions)
- [Team](#team)

---

## Inspiration

India has over 12 million platform-based gig workers. A significant portion of them are food delivery partners working for Zomato and Swiggy — earning between Rs. 4,000 and Rs. 7,000 per week, entirely on a delivery-by-delivery basis, with no financial buffer and no safety net.

The income model of a food delivery partner is a step function. Working conditions enable order assignments, which produce earnings. Any external disruption that breaks the first link — heavy rainfall, a severe AQI event, a local bandh, a platform server outage — collapses the rest. Unlike e-commerce or grocery delivery workers who have scheduling flexibility or proximity to covered dark stores, a food delivery partner's income drops to zero immediately when conditions deteriorate. There is no backlog to clear later. The loss is total and unrecoverable.

Independent research and IMD weather event data indicate that delivery partners in tier-1 Indian cities lose 20 to 30 percent of monthly income to these disruptions annually. No insurance product available in India today compensates for this specific risk. The existing insurance market offers health, life, and vehicle products — none of which address the core financial vulnerability of a gig worker: lost hours during an uncontrollable external event.

ClaimPulse was built to close that gap.

---

## What ClaimPulse Does

ClaimPulse is an AI-powered parametric income insurance platform built exclusively for food delivery partners on Zomato and Swiggy. It monitors real-time external disruption signals and automatically processes income compensation payouts when predefined thresholds are breached — without the worker filing a claim, opening an app, or taking any action at all.

**Coverage scope:** Loss of income only. Vehicle repair, health, accident, and life coverage are explicitly excluded. ClaimPulse insures one thing precisely: the wages a delivery partner could not earn because an external event stopped them from working.

**Pricing model:** Weekly premiums ranging from Rs. 29 to Rs. 89, structured to align with Zomato and Swiggy's 7-day payment settlement cycle. Premiums are calculated at pin-code level using hyper-local risk factors — not broad city averages.

**Five parametric triggers** fire automatically when dual-source validation confirms a qualifying disruption:
- Heavy rainfall (≥ 50mm/hour + order volume drop > 60%)
- Extreme heat (≥ 44°C during peak hours + worker GPS inactivity)
- Severe air quality (AQI > 350 + government GRAP advisory)
- Flooding and waterlogging (IMD advisory + traffic blockage confirmation)
- Civic disruption or platform outage (NewsAPI keyword detection / zero order signal + cross-validation)

**Zero-touch claim experience:** When a trigger fires, the worker receives a WhatsApp notification confirming coverage activation. When the disruption window closes and the fraud check passes, a second message confirms the payout amount and UPI credit timeline. No form. No app interaction. No documentation.

**Payout SLA:** Under two hours from trigger detection to UPI credit — against the 14 to 30 day industry standard.

**Core constraints met:**
- Coverage scope: loss of income only. Vehicle, health, life, and accident coverage are explicitly excluded.
- Pricing structure: weekly premiums aligned with Zomato and Swiggy's 7-day settlement cycle.

---

## Problem Statement

India's food delivery partners earn income on a delivery-by-delivery basis with no financial buffer. External disruptions — heavy rainfall, severe air pollution, local civic strikes, or platform server outages — can reduce a worker's daily earnings to zero through no fault of their own.

A full-time delivery partner earning approximately Rs. 5,500 per week can lose 20 to 30 percent of that income during a single disruption event. No insurance product currently available in India compensates for this specific risk category. When disruptions occur, workers bear the entire financial loss with no mechanism for recovery.

ClaimPulse is designed to close this gap with a product that is automated, affordable, and aligned with how delivery workers actually earn and spend money.

---

## Target Persona — Who Is Our User, Really?

**Segment: Food Delivery Partners on Zomato and Swiggy**

Food delivery was chosen over e-commerce or grocery delivery for a precise reason — not a broad one. Food delivery partners work on real-time, per-order demand that collapses the moment external conditions deteriorate. Unlike e-commerce delivery (flexible scheduling, predefined time windows) or grocery Q-commerce (dark store proximity reduces outdoor exposure), a food delivery partner's income drops to zero the instant heavy rain or a civic event hits. There is no backlog to clear later. There is no rescheduled slot. Loss is immediate, total, and invisible to any existing financial product.

### Who This Person Is

Meet **Ramesh**, our primary persona. Ramesh is 27 years old, lives in a rented one-room apartment in Koramangala, Bengaluru, and delivers for both Zomato and Swiggy simultaneously to maximise order density. He earns between Rs. 800 and Rs. 1,100 on a good day and between Rs. 0 and Rs. 200 on a day with heavy rain. He has no savings buffer beyond two weeks of expenses. He has a bank account and is comfortable with UPI — he uses GPay daily. He is not comfortable reading long documents or navigating complex apps. He has never purchased any insurance product. When asked, he describes insurance as *"something for people with steady salaries."*

Ramesh is not a passive participant waiting to be educated about insurance. He is a practical person who will adopt a product exactly as quickly as it proves its value to him — and not one day sooner. ClaimPulse is built around that reality.

### Worker Profile

| Attribute | Detail |
|---|---|
| Platform | Zomato and/or Swiggy (many workers use both simultaneously) |
| Operating cities | Tier-1 and Tier-2 — Mumbai, Delhi, Bengaluru, Hyderabad, Chennai |
| Average weekly income | Rs. 4,000 to Rs. 7,000 |
| Daily working hours | 8 to 12 hours |
| Vehicle | Two-wheeler |
| Primary disruption risks | Heavy rainfall, extreme heat, severe AQI, local bandhs, platform outages |
| Technology profile | Android smartphone (budget), UPI-comfortable, WhatsApp as primary communication channel |
| Insurance literacy | Near zero — previous exposure limited to mandatory vehicle third-party policies |
| Financial behaviour | Week-to-week cash management; no long-term financial planning |

### Why This Persona Loses More Than Others

A food delivery worker's income is entirely tied to the real-time availability of restaurant orders and passable roads. The income curve is a step function: working conditions → orders assigned → money earned. Any disruption that breaks the first link destroys the rest. This makes food delivery the highest-risk sub-segment within gig work for parametric income loss insurance — and the correct starting point for ClaimPulse's initial product.

---

## Real-World Scenarios

### Scenario 1 — Heavy Rainfall in Mumbai

Rainfall in a worker's pin code crosses 50mm per hour. Zomato order volumes in that zone drop by 72 percent within 40 minutes. ClaimPulse detects both signals independently, confirms the disruption, completes a fraud validation check, and credits Rs. 320 to the worker's UPI account before the end of the day. The worker does not open the app or file anything.

### Scenario 2 — Severe AQI Alert in Delhi

Delhi AQI reaches 418. The government activates GRAP Stage 4 outdoor restrictions for 11 districts. ClaimPulse detects the AQI breach via the OpenAQ API, cross-validates against the government advisory for the worker's district, and initiates a partial payout. The worker receives a WhatsApp notification confirming coverage activation and expected credit time.

### Scenario 3 — Platform Outage (Differentiator Scenario)

Zomato's backend goes down across Bengaluru for three hours. Orders cannot be assigned to delivery partners. Workers are logged in, available, and unable to earn — not because of weather or a civic event, but because a third-party server failed.

No existing insurance product in India covers this risk. ClaimPulse does. The mock Zomato API returning zero order assignments for 90+ minutes serves as the primary trigger. The system cross-checks whether the competing platform (Swiggy) is still operational in the same zone. If Swiggy is running normally, the worker receives a 50 percent payout reflecting partial income redundancy. If the worker is registered on Zomato only, they receive 100 percent of the daily coverage cap.

### Scenario 4 — Local Bandh in Bengaluru

An unplanned general strike shuts down three Bengaluru districts. Roads are blocked and restaurant operations are suspended. ClaimPulse detects "bandh" mentions across three or more verified news sources within 45 minutes, cross-validates with traffic API data confirming road blockages in the worker's zone, and activates coverage for the disruption window.

---

## Application Workflow

```
ONBOARDING (90 seconds)
  Phone number
  OTP verification
  Zomato / Swiggy Partner ID (auto-verified via mock API)
  Coverage tier selection
  UPI ID for payouts + weekly auto-debit mandate authorization
  Policy active from the following Monday
        |
        v
WEEKLY PREMIUM AUTO-DEBIT (every Monday)
  Rs. 29 to Rs. 89 debited based on plan and zone risk profile
  WhatsApp confirmation sent to worker
        |
        v
REAL-TIME MONITORING ENGINE (continuous)
  OpenWeatherMap API       — rainfall, temperature, heat index
  OpenAQ / CPCB API        — air quality index by zone
  NewsAPI                  — civic disruption keyword detection
  Mock Zomato / Swiggy API — order volume and platform health
  Traffic API (mock)       — road blockage signals
  GPS activity feed (mock) — worker location and activity status
        |
        v  [Trigger threshold breached + cross-validation passed]
PARAMETRIC CLAIM AUTO-INITIATED
        |
        v
AI FRAUD DETECTION LAYER
  GPS zone match + cellular tower cross-validation
  Peer-group correlation check (40+ workers in same zone)
  Pre-trigger activity window validation
  Duplicate and velocity check
  Multi-signal spoofing analysis (GPS, accelerometer, network)
  Isolation Forest anomaly scoring (0 to 100)
        |
        v  [Fraud score < 40: auto-approve | 40–70: review | >70: human queue]
PAYOUT PROCESSING
  Amount calculated based on hours lost and coverage cap
  Razorpay Test Mode — UPI transfer initiated
  WhatsApp notification sent to worker on confirmation
  Dashboard updated (worker and admin views)
```

---

## Weekly Premium Model

### Why Weekly Pricing

Zomato and Swiggy settle payments to delivery partners on a 7-day cycle. A monthly insurance premium asks workers to plan 30 days ahead on income that resets every week. Weekly premiums align with the worker's actual cash flow, reduce the per-payment commitment to an accessible amount, and allow workers to pause coverage during periods of planned inactivity without cancelling their policy.

### Coverage Tiers

| Tier | Weekly Premium | Weekly Coverage Cap | Target Profile |
|---|---|---|---|
| Starter | Rs. 29 | Rs. 700 | Part-time workers, historically low-disruption zones |
| Shield | Rs. 49 | Rs. 1,400 | Full-time workers, moderate-risk cities |
| Shield Pro | Rs. 89 | Rs. 2,500 | Full-time workers, flood-prone or high-AQI zones |

### Hyper-Local Dynamic Pricing

ClaimPulse prices at pin-code level, not city level. A worker in flood-prone Andheri East (Mumbai) and a worker in historically dry Powai are not the same risk — and should not pay the same premium.

```
Final Weekly Premium =
    Base Tier Premium
    × Pin-Code Waterlogging Score     [0.85 to 1.30]
    × Seasonal Risk Factor            [1.00 to 1.25]
    × Worker Resilience Modifier      [0.90 to 1.10]
    × Multi-App Discount              [0.90 if dual-platform, 1.00 if single]
```

**Factor Definitions**

| Factor | Range | Data Source | Logic |
|---|---|---|---|
| Pin-Code Waterlogging Score | 0.85 – 1.30 | IMD 3-year historical flood data per pin code | Zones with frequent past flooding carry higher scores |
| Seasonal Risk Factor | 1.00 – 1.25 | Calendar + IMD seasonal forecast | Peak monsoon months and severe winter pollution seasons increase this factor |
| Worker Resilience Modifier | 0.90 – 1.10 | Mock platform delivery history | Workers who continued delivering during past borderline disruptions carry lower actual income loss risk |
| Multi-App Discount | 0.90 or 1.00 | Worker onboarding declaration | Dual-platform workers have partial income redundancy and receive a 10% discount |

**Example Calculation**

Worker on Shield tier, Dharavi (pin code 400017), Mumbai, July:

```
Rs. 49 × 1.28 (waterlogging) × 1.25 (peak monsoon) × 0.95 (resilient) × 0.90 (dual-app) = Rs. 67/week
```

A worker in a low-disruption zone of Pune on the same plan during the same period would pay Rs. 44. Same product — fairer price.

**Seasonal Premium Lock**

Before monsoon season, ClaimPulse offers workers the option to lock their premium at a fixed rate for 12 weeks. Workers receive cost certainty; the platform receives advance policy commitments — a standard actuarial mechanism applied to the gig worker context.

> **Design challenge acknowledged:** Hyper-local pricing produces more accurate risk profiles but also creates zones where actuarially correct premiums exceed what the target user can afford. The Worker Resilience Modifier and Multi-App Discount are deliberate mechanisms to keep premiums accessible for high-risk zones while maintaining a financially viable product. The tension between actuarial accuracy and affordability required explicit design decisions rather than pure model optimisation.

---

## Parametric Trigger System

Every trigger in ClaimPulse requires **two independent data sources** to confirm before a payout is initiated. A single API signal is never sufficient — a rain alert at 3 AM does not cause income loss. Dual-source validation ensures payouts fire only when disruptions have actually affected the worker's earning capacity.

### Trigger 1 — Heavy Rainfall

| Field | Detail |
|---|---|
| Primary source | OpenWeatherMap API — precipitation per pin-code grid cell |
| Threshold | Rainfall ≥ 50mm/hour sustained for ≥ 2 hours |
| Cross-validation | Mock Zomato/Swiggy API showing order volume drop > 60% in same pin code |
| Payout | 100% of daily coverage cap |
| Rationale | Light rain does not stop deliveries. Payout fires only when order volume confirms workers are actually unable to earn. |

### Trigger 2 — Extreme Heat

| Field | Detail |
|---|---|
| Primary source | OpenWeatherMap API — temperature and heat index |
| Threshold | Temperature ≥ 44°C with Heat Index alert for ≥ 4 hours during peak hours (11 AM – 4 PM) |
| Cross-validation | Worker GPS showing inactivity for 3+ hours during the flagged heat window |
| Payout | 60% of daily coverage cap (partial — early and late hours remain workable) |
| Rationale | High ambient temperature alone does not stop all deliveries. GPS inactivity during the heat window confirms actual income loss. |

### Trigger 3 — Severe Air Quality

| Field | Detail |
|---|---|
| Primary source | OpenAQ / CPCB API — real-time AQI per city zone |
| Threshold | AQI > 350 (Severe category) sustained for ≥ 3 consecutive hours |
| Cross-validation | Government GRAP Stage 3 or Stage 4 advisory for worker's district (mock API) |
| Payout | 70% of daily coverage cap |
| Rationale | AQI fluctuates hour-to-hour. An official GRAP advisory confirms a government-recognised, sustained event with documented outdoor movement restrictions. |

### Trigger 4 — Flooding and Waterlogging

| Field | Detail |
|---|---|
| Primary source | IMD official waterlogging advisory for specific pin codes |
| Threshold | Official advisory covering worker's registered operating zone |
| Cross-validation | Traffic API confirming road blockage or near-zero vehicle movement in the zone |
| Payout | 100% of daily coverage cap |
| Rationale | IMD alerts can cover broad areas. Traffic data confirms the specific streets in the worker's zone are impassable. |

### Trigger 5 — Civic Disruption and Platform Outage

| Field | Detail |
|---|---|
| Primary source (Bandh) | NewsAPI — keyword detection ("bandh", "curfew", "strike") from 3+ verified sources |
| Primary source (Outage) | Mock Zomato/Swiggy API — zero order assignments for ≥ 90 minutes in a city |
| Threshold | Verified disruption covering worker's zone for ≥ 3 hours |
| Cross-validation (Bandh) | Traffic API confirming road blockages in affected districts |
| Cross-validation (Outage) | Competing platform status check — if operational, partial payout only |
| Payout | 100% for single-platform workers; 50% for dual-platform workers when only one platform is down |
| Rationale | Platform outages are a novel, entirely uninsured income risk in India. Zomato and Swiggy experienced multiple major outages in 2024, each representing uncompensated worker income loss at scale. This trigger addresses a genuine market gap that no existing product covers. |

---

## Zero-Touch Claims Experience

The most critical design decision in ClaimPulse is that **workers never file a claim**. Detection, validation, fraud check, payout calculation, and transfer are fully automated. A delivery partner mid-shift will not stop to open an insurance app during a disruption. The product delivers value only if it works without requiring anything from the worker.

**What the worker experiences during a rain disruption:**

```
2:47 PM — Trigger detected and cross-validated

WhatsApp to worker:
"Heavy rain detected in your zone (Koramangala, Bengaluru).
Your Shield coverage is now active. No action required.
We are monitoring your earnings window automatically."

---

5:12 PM — Disruption window closed, fraud check passed, payout processed

WhatsApp to worker:
"Payout processed: Rs. 320 will be credited to your UPI by 6 PM.
Policy #GS-2026-04821 | Event: Heavy Rain | Duration: 2.5 hours
Coverage used: Rs. 320 of Rs. 1,400 weekly cap.
To dispute this amount, reply DISPUTE."
```

Two messages. No app opened. No form submitted. Full value delivered.

### Supporting UX Features

**Dispute Resolution:** Workers who believe their payout was calculated incorrectly reply "DISPUTE" on WhatsApp or tap a single in-app button. Human review within four hours; corrected payout issued if validated. This mechanism is not just a UX feature — it is the trust foundation that drives peer referrals among delivery worker networks.

**Coverage Pause:** Workers pause coverage for one week via a single in-app action — eliminating the most common reason workers cancel insurance (temporary inactivity) without requiring re-enrollment.

**Proactive Risk Nudge:** When the forecasting model predicts a high-disruption week, workers on lower-tier plans receive a timely upgrade prompt with a clear cost-benefit breakdown.

**Weekly Summary:** Every Sunday, workers receive a WhatsApp summary showing weekly earnings, income protected, events covered, next week's premium, and the disruption forecast. Insurance value is made tangible and visible every week — not invisible until a claim occurs.

---

## Fraud Detection System

Parametric insurance is uniquely vulnerable to fraud because payouts trigger automatically on external data. ClaimPulse addresses **six fraud patterns specific to the delivery worker context**, structured as a two-layer detection pipeline.

### Fraud Pattern 1 — GPS Spoofing

**Attack vector:** Worker uses a GPS spoofing application to appear in a disruption-affected zone while resting at home.

**Detection methods:**
- Impossible travel detection: GPS location change > 500km in under one hour → immediate flag.
- Coordinate variance analysis: genuine GPS movement produces natural micro-variations. Spoofing tools produce unnaturally static or perfectly linear coordinates detected by the Isolation Forest model.
- Network tower vs. GPS mismatch: cellular network registration (which cannot be easily spoofed) is compared against GPS-reported location. A mismatch is a high-confidence fraud signal.

### Fraud Pattern 2 — Fake Weather Claims

**Attack vector:** Worker files a claim on mild-condition days hoping for auto-approval based on past disruption similarity.

**Detection methods:**
- All claims validated against live, real-time API data at the moment of filing. Historical data is never used to approve claims.
- Peer-group reality check: if the majority of workers in the same zone completed deliveries normally during the claimed window, an individual total-loss claim is a statistical outlier and is flagged.

### Fraud Pattern 3 — Coordinated Claim Farming

**Attack vector:** A group of workers coordinate to file claims simultaneously for an event that affected only some of them.

**Detection methods:**
- Network graph analysis: claims within a narrow time window from workers sharing a referral chain, device network prefix, or social registration pattern are flagged as a potential coordinated cluster.
- Identical claim amounts across multiple workers in the same 30-minute window are treated as anomalies. Isolation Forest assigns high fraud scores to temporal clustering combined with social graph correlation.

### Fraud Pattern 4 — Platform Outage Abuse

**Attack vector:** Worker who voluntarily went offline files a claim for an outage that occurred during their absence.

**Detection method:** Pre-trigger activity validation. The system checks whether the worker was actively receiving orders in the 90-minute window before the outage began. Workers already offline before the event are ineligible.

### Fraud Pattern 5 — Duplicate Account Claims

**Attack vector:** Worker registers two accounts using different phone numbers but the same UPI ID to double-claim a disruption event.

**Detection methods:** Multi-layer deduplication at registration. System checks for shared UPI IDs, shared device fingerprints, shared Zomato/Swiggy Partner IDs, and matching GPS history patterns across all accounts. Duplicate accounts are blocked before the first claim is filed.

### Fraud Pattern 6 — Threshold Gaming

**Attack vector:** Worker files claims on days with conditions just below trigger thresholds, hoping for leniency or system rounding.

**Detection method:** Strict threshold enforcement with a complete audit trail. Every claim attempt is logged with the exact API value at the time of filing. Workers who repeatedly attempt claims just below threshold across multiple weeks are flagged for pattern-based review.

### Fraud Detection Pipeline

```
Incoming claim
        |
        v
Layer 1 — Rule-based pre-filter
  Threshold met? (verified against live API at filing time)
  Duplicate check (composite key: worker_id + trigger_event_id + date)
  GPS zone match (worker location vs. disruption zone)
  Pre-trigger activity window (was worker active before the event?)
        |
        v  [Passes rules]
Layer 2 — Isolation Forest anomaly scoring
  GPS coordinate variance analysis
  Peer-group correlation (zone-wide inactivity comparison)
  Temporal clustering detection (coordinated fraud)
  Network graph linkage check
  Outputs: Fraud Score 0 to 100
        |
   _____|_____________________________
  |             |                    |
Score < 40   Score 40–70         Score > 70
Auto-approve  Light review        Human queue
(< 2 min)    (30 min SLA)        (4 hr SLA)
```

---

## Adversarial Defense & Anti-Spoofing Strategy

> **This section directly addresses the Market Crash Scenario issued on March 19, 2026:**
> A syndicate of 500 delivery workers in a tier-1 city organised via Telegram groups used advanced GPS-spoofing applications to fake their locations into red-alert weather zones, triggering mass false payouts and draining the liquidity pool. Simple GPS verification is officially obsolete.

---

### 1. The Differentiation — Genuine Worker vs. Bad Actor

A genuinely stranded delivery partner and a GPS-spoofing bad actor produce fundamentally different data signatures across multiple channels simultaneously. ClaimPulse's detection does not rely on GPS as a trusted source — it treats GPS as one signal among many, any single one of which can be faked, but which collectively cannot all be faked at once without triggering detectable inconsistencies.

**Signal stack used for differentiation:**

| Signal | Genuine Stranded Worker | GPS-Spoofing Bad Actor |
|---|---|---|
| GPS coordinates | Micro-drift, natural variance, location-consistent movement | Statically locked or perfectly linear — unnaturally precise |
| Cellular network tower ID | Matches GPS-reported pin code | Mismatches GPS — phone registered at home cell tower, not claimed rain zone |
| Accelerometer / gyroscope | Movement consistent with sheltering in place or navigating in rain | No movement, no vibration — device is stationary at home |
| Order acceptance history (pre-trigger) | Actively online and receiving orders before disruption hit | Offline or low activity before the disruption window opened |
| App session data | Active session, location updates streaming during disruption | Stale session or update frequency drops — spoofing apps do not maintain realistic GPS update cadence |
| Peer-group consistency | Surrounded by 40+ workers in the same zone who also stopped working | Isolated data point — no other workers in claimed zone show corresponding inactivity |

The rule: **a claim is approved only when GPS + cellular tower + accelerometer + peer-group data are all mutually consistent.** Faking GPS alone is easy. Faking GPS while simultaneously spoofing cell tower registration, device motion data, and app session behaviour — in a way that is also statistically consistent with 40 surrounding workers — is not operationally feasible for a fraud syndicate.

---

### 2. The Data — Beyond GPS Coordinates

The following specific data points form the anti-spoofing detection stack, collected via the ClaimPulse mobile app with worker consent at onboarding.

**Device-Level Signals:**
- **Cellular network tower ID and signal strength** — registered via Android TelephonyManager. Tower ID is bound to the physical location of the antenna, not the GPS chip, and cannot be faked by a software GPS spoofing application.
- **Accelerometer and gyroscope readings** — genuine workers in a disruption event show motion signatures: walking to shelter, sitting in a chai stall, occasional device movement. A stationary device at home shows a flat, motionless signature inconsistent with claimed disruption exposure.
- **App GPS update frequency** — legitimate GPS produces location updates at 1–4 second intervals with natural variance. Many spoofing applications inject location at fixed, regular intervals (e.g., exactly every 3 seconds) — statistically detectable as non-human.
- **Device fingerprint** — hardware identifiers, screen resolution, installed app profile, and OS version are hashed at registration and compared across all accounts. Syndicate members often use the same device or spoofing tool, producing matching fingerprint clusters.

**Network-Level Signals:**
- **IP geolocation vs. GPS location** — IP geolocation is coarse but directionally reliable. A worker claiming to be in Andheri East whose IP resolves to a Thane ISP node is a consistency flag.
- **VPN detection** — use of a VPN at the time of a claim is logged as an elevated fraud signal, particularly when combined with GPS-reported location inside a disruption zone.

**Behavioural and Temporal Signals:**
- **Pre-trigger activity window** — the system checks whether the worker was actively online and receiving orders in the 90-minute window before the trigger fired. Workers offline before the disruption are ineligible for that event's payout.
- **Coordinated filing timestamp clustering** — if 40+ workers file claims within a 3-minute window from the same pin code, this is statistically inconsistent with a genuine parametric trigger (which fires claims progressively, not all at once). Tight manual clustering is a syndicate signature.
- **Telegram and social graph correlation** — workers who share referral codes, were onboarded within 48 hours of each other, or share device network prefixes are flagged as a potential social cluster. A coordinated fraud event involving members of a known cluster triggers a temporary hold on all cluster claims for manual review.
- **Historical claim frequency vs. disruption event frequency** — the system tracks each worker's personal claim rate relative to the objective frequency of confirmed disruptions in their zone. A worker claiming 4 disruption events in a week where the zone recorded 1 confirmed event is an immediate anomaly flag.

---

### 3. The UX Balance — Flagging Without Penalising Honest Workers

The challenge: a genuine worker experiencing a real disruption may also experience a network drop, GPS signal loss, or phone restart — all of which produce data artifacts that superficially resemble spoofing signals. The system must be adversarially robust without becoming adversarial toward honest workers.

**ClaimPulse's three-tier flagging approach:**

**Tier 1 — Auto-Approve (Fraud Score 0–39):** No friction. Worker receives payout and notification automatically.

**Tier 2 — Silent Review (Fraud Score 40–69):** The claim is not rejected and the worker is not notified of a flag. The system initiates a 30-minute background verification using secondary signals (tower ID, accelerometer pattern, peer-group check). If secondary signals are consistent, the claim auto-approves within 30 minutes with no worker-facing difference from a Tier 1 outcome. The worker experiences a slight delay — not a rejection. If secondary signals confirm fraud, the claim escalates to Tier 3.

**Tier 3 — Transparent Human Review (Fraud Score 70+):** The worker receives a neutral WhatsApp message: *"We're running a quick check on your coverage activation. You'll hear from us in 4 hours. If you have questions, reply HELP."* No accusation. If the human review team does not resolve the claim within four hours, the claim auto-approves with a 10% goodwill bonus — ClaimPulse's operational delays are never transferred to honest workers as financial uncertainty.

**Network Drop Handling (Genuine Bad Weather):**

A common honest-worker scenario: severe rain causes intermittent mobile data loss. The worker's GPS updates stop for 20 minutes, then resume from a slightly inconsistent location as the device reconnects via a different tower. This is a known pattern of genuine network degradation — not spoofing.

ClaimPulse handles this via **Weather-Correlated Connectivity Tolerance**: if the trigger event is confirmed (e.g., 50mm/hour rainfall in the zone) and other workers in the same pin code also show GPS update gaps during the same window, the intermittent data is attributed to network degradation. The peer-group is the ground truth, not the individual device.

**Appeals:** Any worker whose claim is rejected may appeal via WhatsApp or in-app within 72 hours. The worker is informed of the specific data inconsistency that triggered the rejection — without exposing the full detection logic. Successful appeals result in a corrected payout with a goodwill bonus.

---

## Instant Payout System

Traditional insurance claim settlement takes 14 to 30 days — functionally useless for a delivery worker who lost income today. ClaimPulse's payout SLA is **under two hours** from trigger detection to UPI credit.

### Payout Calculation

```
Payout Amount = Weekly Coverage Cap × (Hours Lost / Average Daily Working Hours)

Example:
Worker on Shield plan | Heavy Rain | 2.5 hours lost out of 8 working hours
= Rs. 1,400 × (2.5 / 8) = Rs. 437
```

If the disruption lasts more than four hours, a duration bonus of 20 percent of the base payout is applied.

### Payout Edge Case Handling

| Scenario | System Response |
|---|---|
| Worker's UPI ID is inactive or incorrect | Payout held; worker notified via SMS to update UPI within 48 hours |
| Payment gateway temporarily unavailable | Claim marked PENDING; auto-retried every 30 minutes for up to 6 hours |
| Worker disputes payout amount | Dispute flagged; human review within 4 hours; corrected payout issued if validated |
| Network failure mid-transfer | Idempotency key prevents double-payment; transaction re-verified on next retry |
| Worker has no UPI | Fallback to bank transfer via IMPS |

---

## Dashboards

### Worker Dashboard (Mobile PWA)

Design principle: a delivery partner should understand their entire insurance situation in under five seconds, on a small screen, without reading closely.

```
ClaimPulse                                         [Account]
Shield Plan | Active | March 16 – 22
---------------------------------------------------------
THIS WEEK

  Earnings:          Rs. 5,840
  Income Protected:  Rs. 437
  Events Covered:    1

---------------------------------------------------------
NEXT PREMIUM

  Rs. 67 — auto-debit this Monday
  [Upgrade Plan]                    [Pause This Week]

---------------------------------------------------------
NEXT WEEK FORECAST             HIGH DISRUPTION RISK
  Cyclone warning active in your zone
  78% estimated disruption probability

---------------------------------------------------------
RECENT PAYOUTS

  March 16  |  Heavy Rain     |  Rs. 437  |  Paid
  March 9   |  AQI Alert      |  Rs. 224  |  Paid

  [View Full History]             [Dispute a Payout]
```

The income-protected figure is displayed alongside earnings — making the product's value visible every week, not invisible until a claim occurs. The next-week risk forecast is surfaced proactively so workers can make informed decisions about upgrading their coverage tier before a high-risk period begins.

### Admin and Insurer Dashboard (Desktop Web)

```
ClaimPulse Admin Dashboard                   Week of March 16–22, 2026
------------------------------------------------------------------------
KEY METRICS

  Active Workers    |  Premiums Collected  |  Payouts Issued  |  Loss Ratio
  12,847            |  Rs. 7,23,400        |  Rs. 1,84,200    |  25.5%
  +4.2% WoW         |  +6.1% WoW           |  +12% WoW        |  [Watch]

------------------------------------------------------------------------
NEXT WEEK FORECAST  (AI-Generated)

  Mumbai     —  84% rain disruption probability
               Predicted claims: 2,340 workers
               Estimated payout exposure: Rs. 8,40,000

  Delhi      —  71% AQI disruption probability
               Predicted claims: 1,890 workers
               Estimated payout exposure: Rs. 5,10,000

  Bengaluru  —  18% disruption probability (Low)
               Estimated payout exposure: Rs. 90,000

------------------------------------------------------------------------
CAPITAL RESERVE ALERT — ACTION REQUIRED

  Mumbai next-week exposure:   Rs. 8,40,000
  Current reserve fund:        Rs. 6,20,000
  Projected shortfall:         Rs. 2,20,000

  Recommended: Top up reserve fund before Sunday
  or activate reinsurance cover for the Mumbai zone.

  [Approve Reserve Top-Up]     [View Forecast Details]     [Dismiss]

------------------------------------------------------------------------
FRAUD DETECTION SUMMARY

  Total claims this week:      1,247
  Auto-approved:               1,089  (87.3%)
  Under review:                  134  (10.7%)
  Rejected:                       24  (1.9%)
    -- GPS spoofing detected:       11
    -- Duplicate accounts:           8
    -- Threshold gaming:             5
  Estimated fraud prevented:   Rs. 14,800

------------------------------------------------------------------------
[Pin-Code Risk Heatmap]    [Export Weekly Report]    [Manage Policies]
```

**Capital Reserve Alert — Design Rationale:** Parametric insurance carries concentrated payout risk — a single weather event can trigger thousands of simultaneous claims. ClaimPulse's forecasting model generates next-week payout exposure estimates by city zone. When projected exposure exceeds reserve balance, the system surfaces an actionable alert **before** the risk window opens — not after claims have already been filed. This feature demonstrates an understanding of insurance operations as a financial instrument, not just a technology product.

---

## Platform Decision

**Decision: Progressive Web App (PWA) for workers; standard web application for admin.**

| Factor | Rationale |
|---|---|
| Device profile | Majority of delivery partners use budget Android smartphones as their primary and often only connected device |
| No app store dependency | A PWA installs directly from a browser link — no Play Store download, no storage allocation beyond app cache |
| Offline capability | Service Workers cache policy details, payout history, and claim status for access during low or no connectivity |
| WhatsApp-first interaction | All critical interactions — alerts, confirmations, disputes — are delivered via WhatsApp Business API, eliminating dependency on app engagement entirely |
| Data consumption | Budget mobile data plans are the norm; a PWA consumes significantly less data than a native application |

The insurer and admin interface is delivered as a standard web application optimised for desktop use.

---

## AI and ML Architecture — How It Actually Works

ClaimPulse uses three distinct AI/ML components, each with a specific job, specific inputs, and a specific output that connects to the next stage of the product flow.

### 1. Premium Calculation Model — XGBoost Gradient Boosted Trees

**What it does:** Calculates a personalised weekly premium multiplier for each worker, recalculated every Monday.

**Why this model:** XGBoost handles the mix of structured tabular inputs (pin-code scores, seasonal indices, worker history) efficiently and produces interpretable feature importance scores — critical for pricing transparency and regulatory explainability.

**Input features:**
- Pin-code level waterlogging frequency (IMD historical data, 3 years)
- City-level seasonal risk index (calendar + IMD forecast)
- Worker's average weekly active hours (mock platform API)
- Multi-platform registration status (single vs. dual app)
- Zone-level historical claim frequency

**Output:** Multiplier applied to the base tier premium (e.g., 1.28 for a high-risk pin code). Final premium capped to prevent unaffordable pricing.

**Training data:** IMD historical rainfall and flood data, CPCB AQI archives, and synthetic worker profiles for model initialisation. Model retrained monthly as real claim data accumulates.

---

### 2. Fraud Detection Model — Rule Filter + Isolation Forest

**What it does:** Every claim passes through a two-layer pipeline. The rule layer catches deterministic fraud. The Isolation Forest layer scores statistical anomalies and outputs a continuous fraud score (0–100) that routes the claim to auto-approve, review, or human queue.

**Why this architecture:**
- The rule layer is fast (< 50ms) and handles known fraud patterns with near-zero latency without model inference.
- Isolation Forest is an unsupervised anomaly detection algorithm — it does not require labeled fraud examples to function. This is critical at launch when no historical fraud dataset exists. It learns what "normal" looks like and flags deviations.

**Isolation Forest inputs per claim:**
- GPS coordinate variance score
- Cellular tower ID match (boolean)
- Accelerometer movement signature (active / stationary / inconsistent)
- Peer-group inactivity ratio in same zone at same time
- Temporal clustering score (how tightly this claim groups with others)
- Social graph proximity to other claimants in the same window

**Output:** Fraud score 0–100. Thresholds: < 40 auto-approve, 40–70 light review, > 70 human queue.

---

### 3. Disruption Forecasting Model — Facebook Prophet (Phase 3)

**What it does:** Generates next-week disruption probability estimates by city zone. Outputs feed both the admin capital reserve alert and the worker-facing risk nudge notification.

**Why Prophet:** Prophet handles seasonal time-series data (weekly, monthly, annual weather cycles) well, supports known holiday/event effects (e.g., industrial strike calendars), and produces interpretable confidence intervals rather than opaque probabilities.

**Inputs:** Historical weather patterns, CPCB AQI archives, IMD seasonal forecasts, historical claim frequency by zone and week.

**Outputs:**
- City-zone disruption probability for the coming 7 days
- Estimated claim count and payout exposure for capital reserve planning
- Worker-facing risk nudge trigger (if probability > 65%, send upgrade prompt)

---

## Codebase Architecture & Tech Stack

ClaimPulse is architected as a modern, decoupled monolithic application with separate frontend and backend services.

**1. Frontend (Worker & Admin Portal)**
- React 18 + Vite for lightning-fast builds
- TailwindCSS for responsive, token-based design
- React Router DOM for structured navigation
- Axios for API communication

**2. Backend (Core API & ML Inference)**
- **Framework:** Python FastAPI (highly asynchronous, automatic OpenAPI docs)
- **Database:** SQLite with SQLAlchemy ORM (easily swappable to PostgreSQL)
- **Background Tasks:** Native FastAPI background tasks (e.g., continuous polling for weather alerts via `trigger_monitor.py`)

**3. Machine Learning & Fraud Pipeline**
- Embedded directly within the backend (`backend/ml/`)
- Uses predictive modeling for premiums (`premium_model.py`) and region disruption probabilities (`forecast_model.py`)
- Python-based scripts to generate synthetic/real-world training data (`train_on_real_data.py`)

**Data integrations:** OpenWeatherMap API (rainfall, temperature, heat index), OpenAQ API (AQI), NewsAPI (civic disruption keyword detection), Mocked Platform APIs (Zomato/Swiggy order volume & health), Mock traffic APIs.

---

## How to Run Locally

### Prerequisites
- Python 3.9+
- Node.js 18+ & npm

### 1. Start the Backend API
The backend automatically creates the SQLite database and begins the event/trigger polling loop on startup.

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`

# Install dependencies
pip install -r requirements.txt
pip install fastapi uvicorn sqlalchemy pydantic python-dotenv requests setuptools passlib

# Setup environment variables
cp .env.example .env
# (Optional) Add your real OpenWeatherMap / OpenAQ API keys to .env 
# The system falls back to mock APIs natively if keys are missing

# Run the server
uvicorn main:app --reload --port 8000
```
> The API documentation will be available at `http://localhost:8000/docs`.

### 2. Start the Frontend
In a new terminal window:

```bash
cd frontend

# Install dependencies
npm install

# Start the Vite development server
npm run dev
```
> The application will run on `http://localhost:5173`.

---

## Challenges We Ran Into

**Dual-source trigger validation without overfiring or underfiring.** A single API signal produces too many false positives — a rain alert at 3 AM does not cause income loss. Requiring two independent signals reduces false positives but risks missing real events when one data source is delayed. Calibrating the threshold combinations for each of the five trigger types required modelling multiple disruption scenarios to find the balance between coverage reliability and payout precision.

**Fraud detection without a labelled training dataset.** At launch, there is no historical claim data on which to train a supervised fraud classifier. The Isolation Forest model addresses this — it is unsupervised and requires no fraud labels — but choosing the right input feature set to make it effective against delivery-specific fraud patterns required careful feature engineering rather than off-the-shelf model application.

**The anti-spoofing problem at scale.** The Market Crash scenario forced a fundamental rethink of the fraud detection architecture. GPS cannot be trusted as a primary signal, but GPS-adjacent signals (cellular tower ID, accelerometer, app session cadence) are not standard inputs in any insurance fraud detection literature. Building a coherent multi-signal detection stack from first principles — while ensuring honest workers experiencing genuine network degradation are not penalised — was the most architecturally complex challenge in Phase 1.

**Weekly pricing at pin-code granularity without unaffordable premiums.** Hyper-local pricing produces accurate risk profiles but creates zones where actuarially correct premiums exceed what target users can afford. The Worker Resilience Modifier and Multi-App Discount are deliberate mechanisms to maintain accessibility for high-risk zones — the tension between actuarial accuracy and affordability required explicit design trade-offs rather than pure optimisation.

---

## Accomplishments We're Proud Of

**Platform outage as an insurable event.** No existing insurance product in India covers income loss caused by a delivery platform's server outage. ClaimPulse's Trigger 5 specifically addresses this: if Zomato goes down across a city for 90+ minutes and the worker was demonstrably active when the outage began, ClaimPulse pays. This is a genuine product innovation, not a repackaging of existing parametric structures.

**A fraud architecture that does not punish honest workers.** The three-tier flagging system means a worker whose claim is under investigation experiences at most a 30-minute delay — not a rejection notice. The four-hour human review SLA with an automatic goodwill bonus if breached ensures ClaimPulse's operational constraints are never transferred to the worker as financial uncertainty.

**The anti-spoofing multi-signal stack.** Making GPS spoofing alone insufficient — requiring fraudsters to simultaneously fake cellular tower registration, device motion data, app session behaviour, and statistical consistency with 40 surrounding workers — is a meaningful architectural step beyond the GPS-check approach the Market Crash scenario demonstrated is obsolete.

**Capital reserve alert in the admin dashboard.** Most insurance product submissions focus entirely on the worker-facing experience. ClaimPulse's admin dashboard includes a forward-looking capital reserve alert that flags projected payout exposure shortfalls before the risk window opens. This reflects an understanding of how parametric insurance products operate as financial instruments — not just as technology products.

---

## What We Learned

Parametric insurance is deceptively simple in concept and operationally complex in execution. The trigger fires, the payout processes — but between those two events is a fraud detection layer, a payout calculation engine, an edge case matrix, and a UX design challenge (communicating financial products to users with near-zero insurance literacy, over WhatsApp) that each require as much design attention as the core trigger logic.

The Market Crash scenario reinforced a key principle: any parameter that can be measured can be gamed, and the correct response is not to find a single unfakeable parameter but to require multiple independent signals to be simultaneously consistent. Fraudsters can fake one data source. Requiring five to align coherently raises the operational cost of fraud beyond what a syndicate can sustain at scale.

Building for users who do not want to use your product — who have never engaged with insurance, do not plan to engage with insurance, and will only notice it when it pays them — requires designing primarily for invisibility. The zero-touch claim flow is not a convenience feature. It is the product's fundamental value proposition.

---

## Project Roadmap & What's Next

| Phase | Duration | Scope |
|---|---|---|
| Phase 1 — Ideation and Foundation | March 4 – March 20 | Persona definition, premium model design, trigger specification, fraud and anti-spoofing strategy, dashboard wireframes, README |
| Phase 2 — Automation and Protection | March 21 – April 4 | Worker registration, policy engine, dynamic pricing implementation, 5 automated triggers with live API integration, zero-touch claim flow |
| Phase 3 — Scale and Optimisation | April 5 – April 17 | Advanced fraud detection with anti-spoofing deployed, Razorpay payout integration, worker and admin dashboards, disruption forecasting model, final pitch deck |

### Phase 1 Task Status

| Task | Status |
|---|---|
| Persona research and scenario mapping | Complete |
| Hyper-local weekly premium model | Complete |
| 5 dual-validated parametric triggers | Complete |
| Zero-touch claim flow design | Complete |
| Fraud detection strategy (6 vectors) | Complete |
| Adversarial defense & anti-spoofing strategy | Complete |
| Payout system design and edge case mapping | Complete |
| Dashboard wireframes (worker and admin) | Complete |
| 2-minute strategy video | In Progress |

### Beyond the Hackathon

ClaimPulse's architecture is segment-agnostic. The same parametric engine, fraud detection stack, and weekly pricing model can be extended to e-commerce delivery partners (Amazon/Flipkart) and grocery Q-commerce workers (Zepto/Blinkit) with persona-specific trigger calibration. The platform outage trigger has no equivalent in the market for any gig worker segment — representing a genuine addressable gap in each vertical.

The regulatory pathway in India runs through IRDAI's sandbox framework for parametric products, which has approved climate-linked parametric structures for agriculture. The same regulatory logic applies to urban gig worker income insurance, and the framework exists to support a compliant product launch.

India's gig workforce is projected to reach 23.5 million workers by 2030. ClaimPulse is designed to be the financial infrastructure layer that makes income security accessible for all of them.

---

## Coverage Exclusions

ClaimPulse covers a single, clearly defined risk: **income lost because an external, uncontrollable disruption prevented the worker from completing deliveries.**

The following are explicitly excluded from coverage under all plans:

- Health insurance or medical expense reimbursement
- Accidental injury compensation
- Vehicle repair, damage, or breakdown coverage
- Life insurance or accidental death benefits
- Income loss caused by the worker's voluntary inactivity, personal decisions, or actions

These exclusions are not limitations of ambition — they are deliberate product boundaries that keep the coverage scope measurable, the risk model clean, and the premiums affordable for a population earning Rs. 4,000 to Rs. 7,000 per week.

---

---

*Guidewire DEVTrails 2026 — ClaimPulse*
