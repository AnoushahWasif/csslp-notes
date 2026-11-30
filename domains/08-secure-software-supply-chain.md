# Domain 8: Secure Software Supply Chain

Exam weight: 10%

## 8.1 Supply chain risk management

<a name="t-8-1-1"></a>
**ISO/IEC 27036**

Information security for supplier relationships.

> On the exam: What it is: the ISO standard for information security in supplier relationships, covering the whole lifecycle: planning, selecting suppliers, contracting, managing, and ending the relationship. Part 4 covers cloud services.
Scenario cue: 'which ISO standard guides managing security with suppliers across the relationship?' → ISO/IEC 27036.
Don't confuse: 27001 = your own ISMS; 27034 = application security; 27036 = suppliers; ISO 28000 = physical supply chain security.

<details><summary>Lesson (24 Nov 2026)</summary>

**Domain 8: Secure Software Supply Chain — Batch 1: 8.1 + 8.2.1–2 (10 topics)**

*Domain angle: modern software is assembled from others' components, services and models — know what's inside, trust but verify suppliers, protect yourself in contracts.*

**1. ISO/IEC 27036 (8.1.1)**

"Information security for **supplier relationships**", multi-part: **1** overview · **2** requirements · **3** **ICT supply chain** (hardware, software, services) · **4** **cloud services**. Whole relationship lifecycle: planning, selection, agreement, management, **termination**. Complements ISO 27001 supplier controls.

*Hook: 27036 = the ISO rulebook for working safely with suppliers.*

**2. NIST SP 800-161 (8.1.2)**

"Cybersecurity Supply Chain Risk Management (**C-SCRM**) Practices" (Rev 1, 2022). Three levels: **enterprise**, **mission/business process**, **operational (system)**. Into the NIST RMF (800-37) + the **SR control family** (800-53). US federal; supports **EO 14028**.

*Hook: 800-161 = NIST's supply chain manual; 27036 = ISO's.*

**3. Component identification and selection (8.1.3)**

Identify everything (open-source + commercial libs, internal libs, services, containers, **AI models**). Select on: **active maintenance** (recent releases, >1 maintainer) · security track record + fix speed · **license compatibility** · **provenance** (signed, reproducible) · reputation (popularity ≠ proof) · **minimal functionality** · **OpenSSF Scorecard**. Keep an **approved component list**.

**4. Component risk assessment (8.1.4)**

Known CVEs + exploitability · **how used** (reachable? exposed?) · privileges + data touched · **maintainer health** (abandoned / single maintainer = risky) · license risk · supplier risk (financial, geopolitical) · criticality. Outcome: **accept, mitigate (wrap/sandbox/patch), replace, avoid**.

**5. SBOM (8.1.5)**

**Machine-readable inventory** of every component: names, **versions**, suppliers, **dependency relationships**. Formats: **SPDX** (Linux Foundation; ISO standard) · **CycloneDX** (OWASP) · (SWID tags). **NTIA minimum elements:** supplier name, component name, version, other unique identifiers, dependency relationship, SBOM author, timestamp. **Generated at build** (SCA). Answers "where do we use this?" in minutes (Log4j); license compliance; increasingly **required by buyers** (US government).

**6. VEX (8.1.6)**

**Vulnerability Exploitability eXchange:** machine-readable statement of whether a product is **actually affected**. Statuses: **not affected** (justification: code not present / **never called**) · **affected** (actions) · **fixed** · **under investigation**. SBOM = what's inside; **VEX = whether the CVE matters** → fewer false alarms.

*Hook: SBOM = the ingredient list; VEX = the allergy note ("contains peanuts, but safe for you" or "yes, avoid").*

**7. Transitive dependencies (8.1.7)**

Dependencies of your dependencies — never chosen directly, often most of the code; hidden risk (Log4j usually transitive). Controls: SCA/SBOM cover the **full tree** · **lockfiles** · **overrides** to force fixed versions · fewer dependencies.

*Hook: you invited one friend, and they brought ten strangers.*

**8. Monitoring for changes and vulnerabilities (8.1.8)**

Doesn't end at release: **new CVEs vs the SBOM**, new versions, **end-of-life**, **maintainer changes/takeovers**, **compromised packages**, **license changes**. Sources: SCA alerts (Dependabot), vendor advisories, NVD, OSV, GitHub Advisories, **CISA KEV**; defined response process.

**9. Certifications (8.2.1)**

Third-party evidence: **ISO 27001** (certified ISMS) · **SOC 2** (attestation, not certification) · **FedRAMP** (US federal cloud) · **Common Criteria** (EAL) · **FIPS 140** · **PCI DSS** · **CSA STAR**. Check **scope**, **validity dates**, **issuer**; not a guarantee.

**10. Cloud Controls Matrix (CCM) (8.2.2)**

**Cloud Security Alliance** control framework for cloud, mapped to ISO 27001, NIST, PCI DSS. **CAIQ** (Consensus Assessments Initiative Questionnaire) = yes/no questionnaire from the CCM to **assess cloud providers**. Answers published in the **CSA STAR registry** (self-assessment or third-party audit).

*Hook: CCM = the cloud security checklist; CAIQ = the questions you ask the provider from it.*

**On the exam**

- ISO standard for supplier relationships → **27036** · NIST C-SCRM → **800-161**
- Find every product with a new library CVE in an hour → **SBOM** · formats → **SPDX + CycloneDX**
- Vulnerable function never called → **VEX** ("not affected") · library pulled in by another → **transitive**
- Maintainer account taken over → **monitoring** · ISO 27001 only for HR → check **scope**
- Questionnaire from CSA's cloud framework → **CAIQ** (CCM)
- **Traps:** SBOM alone doesn't say if a CVE matters (VEX does); certificate ≠ guarantee; supply chain work continues after release.

**Quick check + your answers**

1. Find affected products within an hour → **SBOM** ✅

2. "Includes the library, function never called" → **VEX** ✅

3. Yes/no questionnaire from CSA's cloud framework → **CAIQ** ✅

**Quick check:** (1) Find products with a new library CVE within an hour: what's needed? (2) 'Includes the library but function never called': document type? (3) Yes/no questionnaire from CSA's cloud framework?

**Answer:** SBOM; VEX; CAIQ. All correct.

</details>

<a name="t-8-1-2"></a>
**NIST SP 800-161**

Cybersecurity supply chain risk management (C-SCRM).

> On the exam: What it is: NIST's guidance on cybersecurity supply chain risk management (C-SCRM) for organizations: identifying, assessing and mitigating risks from suppliers, products and services across their lifecycle, at organization, mission and system levels.
Scenario cue: 'which NIST publication focuses on supply chain risk management?' → SP 800-161.
Don't confuse: 800-218 (SSDF) = how to build software securely; 800-161 = how to manage supplier and supply chain risk; 800-53 SR family = supply chain controls.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

<a name="t-8-1-3"></a>
**Component identification and selection**

Choose components based on security, support and reputation.

> On the exam: What it means: choose components using criteria: security history, active maintenance, community size, license, origin, support.
Scenario cue: 'two libraries do the same job; one is abandoned with open CVEs' → choose the maintained one.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

<a name="t-8-1-4"></a>
**Component risk assessment**

Mitigate or accept each component's risk.

> On the exam: What it means: evaluate each component's risk, then decide: mitigate (patch, wrap, isolate), accept (documented), or replace.
Scenario cue: 'a needed library has a vulnerability with no patch' → mitigate with compensating controls or replace; document acceptance if neither is possible.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

<a name="t-8-1-5"></a>
**SBOM**

Software bill of materials: list of all components and versions. Formats: SPDX, CycloneDX.

> On the exam: Lets you instantly answer 'are we affected by this new CVE?'. Often required in US government contracts.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

<a name="t-8-1-6"></a>
**VEX**

States whether a known vulnerability in a component actually affects the product.

> On the exam: What it is: Vulnerability Exploitability eXchange, a statement saying whether a known vulnerability in a component actually affects your product (affected, not affected, fixed, under investigation).
Scenario cue: 'customers panic about a CVE in a library you include but never call' → publish a VEX saying 'not affected'.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

<a name="t-8-1-7"></a>
**Transitive dependencies**

Dependencies of your dependencies; often where hidden risk lives.

> On the exam: What it is: indirect dependencies, the libraries your libraries use. Most open-source code in an app is transitive.
Scenario cue: 'vulnerable library not in our dependency list but in production' → it came in transitively; SCA must scan the full tree.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

<a name="t-8-1-8"></a>
**Monitoring for changes and vulnerabilities**

Continuously watch components for new CVEs and updates.

> On the exam: What it means: components that were safe when shipped become vulnerable later, so keep watching CVE feeds against your SBOM and watch for ownership or maintainer changes.
Scenario cue: 'a popular package got a new maintainer who added malicious code' → monitor for changes, pin versions.

Covered in the section lesson under [ISO/IEC 27036](#t-8-1-1).

## 8.2 Third-party software security

<a name="t-8-2-1"></a>
**Certifications**

ISO 27001, SOC 2 (Type I = design at a point in time, Type II = effectiveness over a period), FedRAMP, Common Criteria, FIPS 140.

> On the exam: Type II is stronger evidence than Type I. Certifications show process quality, not bug-free software.

<details><summary>Lesson (24 Nov 2026)</summary>

**Domain 8: Secure Software Supply Chain — Batch 1: 8.1 + 8.2.1–2 (10 topics)**

*Domain angle: modern software is assembled from others' components, services and models — know what's inside, trust but verify suppliers, protect yourself in contracts.*

**1. ISO/IEC 27036 (8.1.1)**

"Information security for **supplier relationships**", multi-part: **1** overview · **2** requirements · **3** **ICT supply chain** (hardware, software, services) · **4** **cloud services**. Whole relationship lifecycle: planning, selection, agreement, management, **termination**. Complements ISO 27001 supplier controls.

*Hook: 27036 = the ISO rulebook for working safely with suppliers.*

**2. NIST SP 800-161 (8.1.2)**

"Cybersecurity Supply Chain Risk Management (**C-SCRM**) Practices" (Rev 1, 2022). Three levels: **enterprise**, **mission/business process**, **operational (system)**. Into the NIST RMF (800-37) + the **SR control family** (800-53). US federal; supports **EO 14028**.

*Hook: 800-161 = NIST's supply chain manual; 27036 = ISO's.*

**3. Component identification and selection (8.1.3)**

Identify everything (open-source + commercial libs, internal libs, services, containers, **AI models**). Select on: **active maintenance** (recent releases, >1 maintainer) · security track record + fix speed · **license compatibility** · **provenance** (signed, reproducible) · reputation (popularity ≠ proof) · **minimal functionality** · **OpenSSF Scorecard**. Keep an **approved component list**.

**4. Component risk assessment (8.1.4)**

Known CVEs + exploitability · **how used** (reachable? exposed?) · privileges + data touched · **maintainer health** (abandoned / single maintainer = risky) · license risk · supplier risk (financial, geopolitical) · criticality. Outcome: **accept, mitigate (wrap/sandbox/patch), replace, avoid**.

**5. SBOM (8.1.5)**

**Machine-readable inventory** of every component: names, **versions**, suppliers, **dependency relationships**. Formats: **SPDX** (Linux Foundation; ISO standard) · **CycloneDX** (OWASP) · (SWID tags). **NTIA minimum elements:** supplier name, component name, version, other unique identifiers, dependency relationship, SBOM author, timestamp. **Generated at build** (SCA). Answers "where do we use this?" in minutes (Log4j); license compliance; increasingly **required by buyers** (US government).

**6. VEX (8.1.6)**

**Vulnerability Exploitability eXchange:** machine-readable statement of whether a product is **actually affected**. Statuses: **not affected** (justification: code not present / **never called**) · **affected** (actions) · **fixed** · **under investigation**. SBOM = what's inside; **VEX = whether the CVE matters** → fewer false alarms.

*Hook: SBOM = the ingredient list; VEX = the allergy note ("contains peanuts, but safe for you" or "yes, avoid").*

**7. Transitive dependencies (8.1.7)**

Dependencies of your dependencies — never chosen directly, often most of the code; hidden risk (Log4j usually transitive). Controls: SCA/SBOM cover the **full tree** · **lockfiles** · **overrides** to force fixed versions · fewer dependencies.

*Hook: you invited one friend, and they brought ten strangers.*

**8. Monitoring for changes and vulnerabilities (8.1.8)**

Doesn't end at release: **new CVEs vs the SBOM**, new versions, **end-of-life**, **maintainer changes/takeovers**, **compromised packages**, **license changes**. Sources: SCA alerts (Dependabot), vendor advisories, NVD, OSV, GitHub Advisories, **CISA KEV**; defined response process.

**9. Certifications (8.2.1)**

Third-party evidence: **ISO 27001** (certified ISMS) · **SOC 2** (attestation, not certification) · **FedRAMP** (US federal cloud) · **Common Criteria** (EAL) · **FIPS 140** · **PCI DSS** · **CSA STAR**. Check **scope**, **validity dates**, **issuer**; not a guarantee.

**10. Cloud Controls Matrix (CCM) (8.2.2)**

**Cloud Security Alliance** control framework for cloud, mapped to ISO 27001, NIST, PCI DSS. **CAIQ** (Consensus Assessments Initiative Questionnaire) = yes/no questionnaire from the CCM to **assess cloud providers**. Answers published in the **CSA STAR registry** (self-assessment or third-party audit).

*Hook: CCM = the cloud security checklist; CAIQ = the questions you ask the provider from it.*

**On the exam**

- ISO standard for supplier relationships → **27036** · NIST C-SCRM → **800-161**
- Find every product with a new library CVE in an hour → **SBOM** · formats → **SPDX + CycloneDX**
- Vulnerable function never called → **VEX** ("not affected") · library pulled in by another → **transitive**
- Maintainer account taken over → **monitoring** · ISO 27001 only for HR → check **scope**
- Questionnaire from CSA's cloud framework → **CAIQ** (CCM)
- **Traps:** SBOM alone doesn't say if a CVE matters (VEX does); certificate ≠ guarantee; supply chain work continues after release.

**Quick check + your answers**

1. Find affected products within an hour → **SBOM** ✅

2. "Includes the library, function never called" → **VEX** ✅

3. Yes/no questionnaire from CSA's cloud framework → **CAIQ** ✅

**Quick check:** (1) Find products with a new library CVE within an hour: what's needed? (2) 'Includes the library but function never called': document type? (3) Yes/no questionnaire from CSA's cloud framework?

**Answer:** SBOM; VEX; CAIQ. All correct.

</details>

<a name="t-8-2-2"></a>
**Cloud Controls Matrix (CCM)**

Cloud Security Alliance's cloud control framework; CAIQ questionnaire, STAR registry.

> On the exam: What it is: the Cloud Security Alliance's framework of cloud security controls, mapped to other standards. CAIQ is its questionnaire; STAR is the public registry where providers publish assessments.
Scenario cue: 'standard way to assess a cloud provider's controls' → CSA CCM/CAIQ.

Covered in the section lesson under [Certifications](#t-8-2-1).

<a name="t-8-2-3"></a>
**Origin and support**

Who builds it, where, how it's maintained, and how long it's supported.

> On the exam: What it means: know who makes the software, where, who owns the company, how long it will be supported and how fast it fixes issues.
Scenario cue: 'critical library maintained by one anonymous volunteer' → origin and support risk.

<details><summary>Lesson (24 Nov 2026)</summary>

**Batch 2: rest of 8.2 + all of 8.3 (15 topics)**

**1. Origin and support (8.2.3)**

Vendor identity, **country + ownership** (foreign ownership/control risk), where developed · still supported? (**end-of-life / end-of-support**, patch cadence, support contracts) · **vendor viability** (bankruptcy → no patches → code escrow) · unsupported = no security patches → replace or isolate.

**2. SSAE 18 and SOC reports (8.2.4)**

**SSAE 18** = US AICPA attestation standard (ISAE 3402 = international SOC 1 equivalent). **SOC 1** = controls relevant to customers' **financial reporting** (for auditors) · **SOC 2** = **Trust Services Criteria**: **security** (always) + optional availability, processing integrity, confidentiality, privacy; **restricted use (NDA)** · **SOC 3** = short **public** summary. **Type I** = design at a point in time (**photo**) · **Type II** = operating effectiveness over a period, usually 6–12 months (**video**, much stronger). Also check: **CUECs** (complementary user entity controls — what you must do) · **bridge letter** (gap since the period ended) · **subservice organizations** (inclusive vs carved out).

*Hook: SOC 1 = the books; SOC 2 = security (detailed, NDA); SOC 3 = the public brochure; Type I = photo, Type II = video.*

**8.3 angle: prove where every piece came from and that nobody tampered with it.**

**3. Pedigree vs provenance (8.3.1)**

**Pedigree** = origin + history: who wrote it, where from, what it's derived from (lineage, components). **Provenance** = **chain of custody**: verifiable record of where it's been and who handled it from creation through build to delivery, backed by signatures/attestations. **SLSA** = build provenance framework.

*Hook: pedigree = the family tree; provenance = the travel log with stamps.*

**4. Secure transfer (8.3.2)**

Encrypted channels (TLS, SFTP) · **signed packages** + hashes published on a **separate channel** · **recipient verifies** before install · trusted distribution channels (official repos, app stores) · tamper-evident packaging for physical media.

**5. System interconnections (8.3.3)**

**ISA (Interconnection Security Agreement)** = technical terms (what connects, data flows, controls, incident reporting) · **MOU/MOA** = business terms + responsibilities · **NIST SP 800-47** (managing information exchanges) · least privilege, segmentation, monitoring, periodic review, **termination procedure**.

*Hook: ISA = the technical handshake; MOU = the business handshake.*

**6. Code repository security (8.3.4)**

MFA/SSO · least-privilege roles · **branch protection + required reviews** · **signed commits** · **secret scanning + push protection** · audit logs · protect CI tokens + deploy keys · control forks/visibility · dependency review · back up repos · remove access on departure.

**7. Build environment security (8.3.5)**

Hardened, isolated, **ephemeral** builders; minimal tools; no unneeded internet; builds on controlled platforms, **not laptops**; signing keys in an HSM; platform generates **tamper-proof provenance**. **SLSA build levels:** **L1** provenance exists · **L2** hosted platform + **signed** provenance · **L3** **hardened** platform, isolated builds, **unforgeable** provenance. (SolarWinds lesson.)

*Hook: SLSA 1 = there's a receipt; 2 = the receipt is signed; 3 = the receipt can't be forged.*

**8. Hashed and signed components (8.3.6)**

Verify **hash** (integrity) + **signature** (authenticity) of every component before use — packages, containers, firmware, **AI models** · **lockfiles with hashes** (pip hash-checking, npm integrity) · **Sigstore** (cosign + public transparency log) · reject unsigned/mismatched.

**9. Right to audit (8.3.7)**

**Contract clause** to audit the supplier's controls (on-site/remote, documents, third-party auditor; frequency, notice); **flow down** to subcontractors; often satisfied by SOC 2/certifications. **Not in the contract → can't demand it later.**

**10. Export controls (8.3.8)**

**EAR** (US **Commerce**; **dual-use** incl. **encryption** software) · **ITAR** (US **State**; defense/military items) · **Wassenaar Arrangement** (multinational) · **sanctions lists** (OFAC). Affects distributing crypto, foreign developers, cloud regions, customers.

*Hook: EAR = everyday dual-use (Commerce); ITAR = weapons (State).*

**11. Authenticity and anti-counterfeiting (8.3.9)**

Buy from **authorized distributors / OEM** (avoid gray market) · verify signatures, certificates of authenticity, serials, holograms · **hardware attestation (TPM)** · inspect for tampering. Counterfeits can hide **backdoors** or fail.

**12. Supply chain goals (8.3.10)**

**Integrity** · **authenticity** · **availability** (continuity) · **confidentiality** (shared code, designs, data) · **traceability/transparency** (SBOM, provenance) · **resilience** (alternative suppliers).

**13. Supply chain threats (8.3.11)**

Compromised build — **SolarWinds (2020)** · hijacked update channel — **NotPetya** via accounting software update (2017) · malicious maintainer/takeover — **xz Utils (2024)**, **event-stream (2018)** · compromised MSP — **Kaseya (2021)** · vulnerable components — **Log4j (2021)** · dependency confusion, typosquatting, slopsquatting, counterfeit hardware, supplier insiders.

**14. Termination access controls (8.3.12)**

At relationship end: **revoke all access** (accounts, VPN, API keys, certificates, shared secrets) · **rotate credentials they knew** · return or **destroy data** (certificate of destruction) · return assets · confirm **subcontractors** removed · planned in the contract (exit plan).

**15. Custom code extension checks (8.3.13)**

Vendor/third-party customizations, **plugins**, scripts, add-ons (CMS, ERP, browser extensions) reviewed + tested like your own code (review/SAST, **permissions requested**, maintainer, updates); often bypass the main product's security; include in the **SBOM**.

**On the exam**

- Controls worked over the past year → **SOC 2 Type II** · public summary → **SOC 3** · financial reporting → **SOC 1** · what the customer must do → **CUECs**
- Where it came from / derived from → **pedigree** · verifiable chain of custody → **provenance**
- Technical terms for connecting two orgs → **ISA** · hardened platform + unforgeable provenance → **SLSA L3**
- Inspect the supplier's controls → **right to audit** · exporting encryption (US) → **EAR** · military → **ITAR**
- Trusted maintainer inserts backdoor (xz Utils) → **malicious maintainer** · VPN still active after contract end → **termination access controls**
- Third-party plugin with excessive permissions → **custom code extension checks**
- **Traps:** pedigree ≠ provenance; Type I is only a photo; right to audit must be in the contract upfront.

**Quick check + your answers**

1. Proof controls worked over the last 12 months → **SOC 2 Type II** ✅

2. Verifiable record of every system/person that handled it → **provenance** ✅

3. Contract ended, VPN accounts + API keys still active → **termination access controls** (revoke + rotate) ✅

**Quick check:** (1) Proof supplier controls worked over the last 12 months: which report? (2) Verifiable record of every system/person that handled the software: pedigree or provenance? (3) Contract ended, VPN + API keys still active: what should have happened?

**Answer:** SOC 2 Type II; provenance; termination access controls. All correct.

</details>

<a name="t-8-2-4"></a>
**SSAE 18 and SOC reports**

SSAE 18 is the US auditing standard for service organization audits (ISAE 3402 is the international version). SOC 1: controls affecting customers' financial reporting. SOC 2: Trust Services Criteria: security, availability, processing integrity, confidentiality, privacy (detailed, restricted). SOC 3: public summary of SOC 2.

> On the exam: Type I: controls designed properly at a point in time. Type II: controls operated effectively over a period (usually 6-12 months), stronger evidence.
Scenario cue: 'assess a SaaS provider's security controls over time' → SOC 2 Type II.

Covered in the section lesson under [Origin and support](#t-8-2-3).

## 8.3 Pedigree and provenance

<a name="t-8-3-1"></a>
**Pedigree vs provenance**

Pedigree = the component's history and lineage. Provenance = its origin and chain of custody.

> On the exam: Pedigree: the component's history: where it came from, what it's derived from, how it changed. Provenance: verifiable record of origin and chain of custody: who built it, from what source, how, and who handled it since.
Scenario cue: 'prove this binary was built from this exact source by our pipeline' → provenance (e.g., SLSA attestation).

<details><summary>Lesson (24 Nov 2026)</summary>

**Batch 2: rest of 8.2 + all of 8.3 (15 topics)**

**1. Origin and support (8.2.3)**

Vendor identity, **country + ownership** (foreign ownership/control risk), where developed · still supported? (**end-of-life / end-of-support**, patch cadence, support contracts) · **vendor viability** (bankruptcy → no patches → code escrow) · unsupported = no security patches → replace or isolate.

**2. SSAE 18 and SOC reports (8.2.4)**

**SSAE 18** = US AICPA attestation standard (ISAE 3402 = international SOC 1 equivalent). **SOC 1** = controls relevant to customers' **financial reporting** (for auditors) · **SOC 2** = **Trust Services Criteria**: **security** (always) + optional availability, processing integrity, confidentiality, privacy; **restricted use (NDA)** · **SOC 3** = short **public** summary. **Type I** = design at a point in time (**photo**) · **Type II** = operating effectiveness over a period, usually 6–12 months (**video**, much stronger). Also check: **CUECs** (complementary user entity controls — what you must do) · **bridge letter** (gap since the period ended) · **subservice organizations** (inclusive vs carved out).

*Hook: SOC 1 = the books; SOC 2 = security (detailed, NDA); SOC 3 = the public brochure; Type I = photo, Type II = video.*

**8.3 angle: prove where every piece came from and that nobody tampered with it.**

**3. Pedigree vs provenance (8.3.1)**

**Pedigree** = origin + history: who wrote it, where from, what it's derived from (lineage, components). **Provenance** = **chain of custody**: verifiable record of where it's been and who handled it from creation through build to delivery, backed by signatures/attestations. **SLSA** = build provenance framework.

*Hook: pedigree = the family tree; provenance = the travel log with stamps.*

**4. Secure transfer (8.3.2)**

Encrypted channels (TLS, SFTP) · **signed packages** + hashes published on a **separate channel** · **recipient verifies** before install · trusted distribution channels (official repos, app stores) · tamper-evident packaging for physical media.

**5. System interconnections (8.3.3)**

**ISA (Interconnection Security Agreement)** = technical terms (what connects, data flows, controls, incident reporting) · **MOU/MOA** = business terms + responsibilities · **NIST SP 800-47** (managing information exchanges) · least privilege, segmentation, monitoring, periodic review, **termination procedure**.

*Hook: ISA = the technical handshake; MOU = the business handshake.*

**6. Code repository security (8.3.4)**

MFA/SSO · least-privilege roles · **branch protection + required reviews** · **signed commits** · **secret scanning + push protection** · audit logs · protect CI tokens + deploy keys · control forks/visibility · dependency review · back up repos · remove access on departure.

**7. Build environment security (8.3.5)**

Hardened, isolated, **ephemeral** builders; minimal tools; no unneeded internet; builds on controlled platforms, **not laptops**; signing keys in an HSM; platform generates **tamper-proof provenance**. **SLSA build levels:** **L1** provenance exists · **L2** hosted platform + **signed** provenance · **L3** **hardened** platform, isolated builds, **unforgeable** provenance. (SolarWinds lesson.)

*Hook: SLSA 1 = there's a receipt; 2 = the receipt is signed; 3 = the receipt can't be forged.*

**8. Hashed and signed components (8.3.6)**

Verify **hash** (integrity) + **signature** (authenticity) of every component before use — packages, containers, firmware, **AI models** · **lockfiles with hashes** (pip hash-checking, npm integrity) · **Sigstore** (cosign + public transparency log) · reject unsigned/mismatched.

**9. Right to audit (8.3.7)**

**Contract clause** to audit the supplier's controls (on-site/remote, documents, third-party auditor; frequency, notice); **flow down** to subcontractors; often satisfied by SOC 2/certifications. **Not in the contract → can't demand it later.**

**10. Export controls (8.3.8)**

**EAR** (US **Commerce**; **dual-use** incl. **encryption** software) · **ITAR** (US **State**; defense/military items) · **Wassenaar Arrangement** (multinational) · **sanctions lists** (OFAC). Affects distributing crypto, foreign developers, cloud regions, customers.

*Hook: EAR = everyday dual-use (Commerce); ITAR = weapons (State).*

**11. Authenticity and anti-counterfeiting (8.3.9)**

Buy from **authorized distributors / OEM** (avoid gray market) · verify signatures, certificates of authenticity, serials, holograms · **hardware attestation (TPM)** · inspect for tampering. Counterfeits can hide **backdoors** or fail.

**12. Supply chain goals (8.3.10)**

**Integrity** · **authenticity** · **availability** (continuity) · **confidentiality** (shared code, designs, data) · **traceability/transparency** (SBOM, provenance) · **resilience** (alternative suppliers).

**13. Supply chain threats (8.3.11)**

Compromised build — **SolarWinds (2020)** · hijacked update channel — **NotPetya** via accounting software update (2017) · malicious maintainer/takeover — **xz Utils (2024)**, **event-stream (2018)** · compromised MSP — **Kaseya (2021)** · vulnerable components — **Log4j (2021)** · dependency confusion, typosquatting, slopsquatting, counterfeit hardware, supplier insiders.

**14. Termination access controls (8.3.12)**

At relationship end: **revoke all access** (accounts, VPN, API keys, certificates, shared secrets) · **rotate credentials they knew** · return or **destroy data** (certificate of destruction) · return assets · confirm **subcontractors** removed · planned in the contract (exit plan).

**15. Custom code extension checks (8.3.13)**

Vendor/third-party customizations, **plugins**, scripts, add-ons (CMS, ERP, browser extensions) reviewed + tested like your own code (review/SAST, **permissions requested**, maintainer, updates); often bypass the main product's security; include in the **SBOM**.

**On the exam**

- Controls worked over the past year → **SOC 2 Type II** · public summary → **SOC 3** · financial reporting → **SOC 1** · what the customer must do → **CUECs**
- Where it came from / derived from → **pedigree** · verifiable chain of custody → **provenance**
- Technical terms for connecting two orgs → **ISA** · hardened platform + unforgeable provenance → **SLSA L3**
- Inspect the supplier's controls → **right to audit** · exporting encryption (US) → **EAR** · military → **ITAR**
- Trusted maintainer inserts backdoor (xz Utils) → **malicious maintainer** · VPN still active after contract end → **termination access controls**
- Third-party plugin with excessive permissions → **custom code extension checks**
- **Traps:** pedigree ≠ provenance; Type I is only a photo; right to audit must be in the contract upfront.

**Quick check + your answers**

1. Proof controls worked over the last 12 months → **SOC 2 Type II** ✅

2. Verifiable record of every system/person that handled it → **provenance** ✅

3. Contract ended, VPN accounts + API keys still active → **termination access controls** (revoke + rotate) ✅

**Quick check:** (1) Proof supplier controls worked over the last 12 months: which report? (2) Verifiable record of every system/person that handled the software: pedigree or provenance? (3) Contract ended, VPN + API keys still active: what should have happened?

**Answer:** SOC 2 Type II; provenance; termination access controls. All correct.

</details>

<a name="t-8-3-2"></a>
**Secure transfer**

Chain of custody, authenticity and integrity when software moves between parties.

> On the exam: What it means: when software moves between parties, protect integrity and authenticity: encrypted channels, signed packages, hash verification, documented chain of custody.
Scenario cue: 'a downloaded installer's hash doesn't match the published hash' → don't install; it may be tampered.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-3"></a>
**System interconnections**

Formal agreements (ISA, MOU) for connected systems.

> On the exam: What it means: connecting your systems with a supplier's requires formal agreements: ISA (Interconnection Security Agreement: technical security details) and MOU/MOA (responsibilities).
Scenario cue: 'a vendor's network connects to ours without documented controls' → need an ISA.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-4"></a>
**Code repository security**

Access control, MFA, branch protection, signed commits.

> On the exam: Controls: MFA for all contributors, least-privilege access, protected branches, required code reviews, signed commits, secret scanning, audit logs.
Scenario cue: 'attacker with a stolen developer password pushed malicious code' → MFA and required reviews would stop it.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-5"></a>
**Build environment security**

Isolated, hardened, hermetic builds; SLSA levels.

> On the exam: Controls: isolated, hardened, ephemeral build servers; no manual access; dependencies from trusted sources; signed outputs; provenance records. SLSA levels describe increasing build integrity.
Scenario cue: 'SolarWinds-style attack inserting code during build' → build environment security.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-6"></a>
**Hashed and signed components**

Verify hashes and signatures before using components.

> On the exam: A hash proves integrity only if you got it from a trusted channel; a signature also proves origin.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-7"></a>
**Right to audit**

Contract clause allowing you to audit the supplier.

> On the exam: What it is: a contract clause letting you (or an auditor you choose) inspect the supplier's security practices.
Rule: negotiate it before signing; it's very hard to add later.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-8"></a>
**Export controls**

Laws restricting export of certain software and technology, especially strong cryptography: US EAR (Commerce Department) and ITAR (defense items); the Wassenaar Arrangement coordinates controls among many countries.

> On the exam: Scenario cue: 'shipping encryption software to another country' → check export control requirements before delivery.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-9"></a>
**Authenticity and anti-counterfeiting**

Making sure software is genuine and from the real publisher: buy from authorized sources, verify code signatures, license checks, product registration, application allow-listing.

> On the exam: Scenario cue: 'cheap software from an unofficial reseller' → counterfeit risk; may contain malware.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-10"></a>
**Supply chain goals**

Conformance (built to requirements and standards), trustworthiness (no vulnerabilities, accidental or malicious), authenticity (genuine, not counterfeit or pirated). Meeting all three gives predictable execution.

> On the exam: Scenario cue: 'software matches its spec but contains an implanted backdoor' → trustworthiness failed.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-11"></a>
**Supply chain threats**

Product and data threats: tampering, malicious code insertion, counterfeiting, piracy, data theft. Process threats: bypassing legitimate channels, insecure code transfer, export violations, misconfiguration. People threats: malicious insiders, poorly trained staff.

> On the exam: Scenario cue: 'malicious code inserted into a vendor's update' → supply chain tampering.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-12"></a>
**Termination access controls**

Remove developers' and suppliers' access to code, repositories and systems as soon as they leave or change roles, and when software is handed over to another party.

> On the exam: Why: disgruntled former staff can plant logic bombs or backdoors.
Scenario cue: 'a contractor whose contract ended still has repository access' → termination access control failure.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

<a name="t-8-3-13"></a>
**Custom code extension checks**

When acquired software is customized or extended, the new code must go through threat modeling, code review, integration testing and secure storage with need-to-know access.

> On the exam: Scenario cue: 'secure COTS product, but an in-house plugin added SQL injection' → custom extensions weren't reviewed.

Covered in the section lesson under [Pedigree vs provenance](#t-8-3-1).

## 8.4 Supplier security in acquisition

<a name="t-8-4-1"></a>
**Auditing supplier compliance**

Verify suppliers follow secure development practices.

> On the exam: What it means: verify the supplier really follows secure development practices, through audits, evidence (SSDF attestation, test reports) or third-party reports, not just their claims.

<details><summary>Lesson (24 Nov 2026)</summary>

**8.4 Supplier security in acquisition (17 topics)**

*Angle: when you buy, outsource or subscribe, security must be built into the deal — choosing the supplier, the contract terms, the costs, and watching them afterwards.*

**Before and during the contract**

**1. Acquisition phases (8.4.7):** **Planning** (needs, **security requirements**, risk, make/buy) → **Contracting** (**RFP with security requirements**, evaluate bids, negotiate SLAs, **right to audit**, escrow) → **Monitoring + acceptance** (verify deliverables, **acceptance testing**, ongoing monitoring) → **Follow-on** (support, updates, renewals, termination/transition). *Hook: plan it → sign it → check it → keep it (or end it).*

**2. Make, buy or outsource (8.4.8):** **make** = full control, own secure SDLC, custom (cost, time, skills) · **buy (COTS)** = fast, vendor maintains (less control, generic, dependency, black box) · **outsource** = skills (contract security requirements, oversight, **IP ownership**, escrow). Factors: cost, time, skills, control, risk, **strategic importance** (core differentiator → make).

**3. Supplier pre-qualification (8.4.13):** screen before bids: questionnaires, certifications, **financial stability**, references, track record, **secure development maturity** (SAMM/BSIMM, **NIST SSDF attestation** required by US government), insurance.

**4. Acquisition models (8.4.14):** purchase (perpetual) · subscription/SaaS · lease · open source (you handle/pay for support) · custom development · cloud pay-per-use · managed service — each shifts responsibility + risk.

**5. Supplier claims verification (8.4.15):** don't trust marketing ("military-grade", "unhackable"); evidence (SOC 2, pen test reports, **certifications with scope**, SBOM), own tests, POC trials, references. Trust but verify.

**6. Security track record (8.4.4):** past breaches, vulnerability counts + **fix speed**, transparency (advisories, VDP/bug bounty), certifications, how past incidents were handled.

**Contract terms that protect you**

**7. Vulnerability and incident notification (8.4.2):** supplier must notify vulns + incidents **within a defined time** (e.g. 24–72 h) with details + cooperation; align with your legal duties (GDPR gives **you** 72 h → supplier must tell you **faster**).

**8. Maintenance and support (8.4.3):** security patches for a defined period, **response times by severity**, **end-of-life notice**, version support policy, compatible patches.

**9. Scope of testing (8.4.5):** what the supplier tests (SAST, DAST, pen tests; frequency, independence) + **what you may test** (permission to pen test; cloud policies); share results; in/out of scope.

**10. SIEM log integration (8.4.6):** supplier/cloud must provide **security logs** (audit, access) in usable format/API for **your SIEM**, with retention, timeliness, completeness — put it in the contract (many SaaS limit it).

**11. Auditing supplier compliance (8.4.1):** periodic verification: questionnaires (**SIG, CAIQ**), **SOC 2**, certifications, audits (right to audit), pen test reports; **risk-based frequency**; track remediation; security ratings services.

**12. Managed services and SLAs (8.4.17):** MSP/MSSP/cloud: availability, response/resolution, **security responsibilities** (shared-responsibility matrix, **RACI** = Responsible, Accountable, Consulted, Informed), incident notification, reporting, audit rights, penalties, **data location + ownership**, **exit/transition**. MSPs = high-value targets (**Kaseya**) → least privilege, MFA, monitor their activity.

**Outsourcing, costs and product types**

**13. Outsourcing risks and controls (8.4.9):** risks: loss of control/visibility, data exposure, **offshoring** (jurisdiction, export rules), IP theft, malicious code, quality, **vendor lock-in**, **fourth parties** (unvetted subcontractors). Controls: contract security requirements, background checks, **required secure SDLC**, your own code reviews, right to audit, **code escrow**, **DPA** (data processing agreement), least privilege, monitoring, exit plan.

**14. CAPEX vs OPEX (8.4.10):** **CAPEX** = big upfront long-term assets (servers, perpetual licenses), **depreciated** · **OPEX** = ongoing pay-as-you-go (cloud, SaaS, support), expensed yearly. **Cloud shifts CAPEX → OPEX.** *Hook: CAPEX = buying the car; OPEX = paying for a taxi each month.*

**15. ROI, ROSI, TCO (8.4.11):** **ROI** = (gain − cost) ÷ cost · **ROSI** = (risk reduction − control cost) ÷ control cost, risk reduction = **ALE before − ALE after** (ALE = SLE × ARO). Example: ALE $100k → $20k (reduction $80k), control $20k → (80 − 20) ÷ 20 = **300%** (a percentage, not dollars). **TCO** = whole lifetime: purchase + implementation + training + maintenance/support + operations + upgrades + **decommissioning**.

**16. COTS security considerations (8.4.12):** black box → depend on **vendor patches**; ask for **SBOM** + secure-development evidence; test (DAST, pen tests with permission); **configure securely** (don't trust defaults); monitor advisories; harden integrations; limit privileges; license terms may restrict testing/reverse engineering.

**17. COTS, GOTS, MOTS (8.4.16):** **COTS** = commercial off-the-shelf, unmodified · **GOTS** = government off-the-shelf (by/for a government, shared between agencies) · **MOTS** = modified COTS for one buyer (secure + test your modifications; may affect vendor support). *Hook: C = commercial (as sold), G = government, M = modified.*

**On the exam**

- Needs → RFP → acceptance testing → support/renewal → **acquisition phases** · core differentiator, full control → **make**
- Screen before the RFP → **pre-qualification** · "military-grade encryption" → **verify claims**
- Breaches reported within 24 h → **incident notification** clause · SaaS audit logs into your SIEM → **SIEM log integration**
- Outsourcer secretly subcontracts → **fourth-party** risk · servers → monthly cloud → **CAPEX → OPEX**
- ALE $100k → $20k, control $20k → ROSI **300%** · purchase + training + maintenance + decommissioning → **TCO**
- Commercial product customized for one buyer → **MOTS** · built for a government agency → **GOTS**
- **Traps:** ROSI uses risk reduction, not total ALE; TCO ≫ price; COTS = dependence on vendor patches.

**Quick check + your answers**

1. Control $20k/yr, ALE $100k → $20k: ROSI → you said "$300" → **300%** (percentage, not dollars) ✅

2. Own servers → monthly cloud → **CAPEX → OPEX** ✅

3. Commercial product customized for one buyer → **MOTS** ✅

**Quick check:** (1) Control $20k/yr, ALE $100k → $20k: ROSI? (2) Own servers → monthly cloud: financial shift? (3) Commercial product customized for one buyer: name?

**Answer:** 300% (said $300); CAPEX → OPEX; MOTS. Correct.

</details>

<a name="t-8-4-2"></a>
**Vulnerability and incident notification**

Supplier must report, coordinate and respond to issues.

> On the exam: What it means: the contract requires the supplier to tell you about vulnerabilities and incidents within set timeframes, coordinate fixes and disclosure, and report progress.
Scenario cue: 'you learned about the vendor's breach from the news' → missing notification clause.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-3"></a>
**Maintenance and support**

Community vs commercial support; licensing terms.

> On the exam: What it means: how the product will be maintained: patch frequency, support hours, response times, end-of-life notice. Community open source has no guaranteed support; commercial support is contractual.
Scenario cue: 'critical system relies on an open-source tool with no support contract' → consider commercial support or internal ownership.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-4"></a>
**Security track record**

Past vulnerabilities and how quickly they were handled.

> On the exam: What it means: check the supplier's history: past breaches, number and severity of vulnerabilities, how quickly and openly they fixed them.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-5"></a>
**Scope of testing**

Who tests what under the shared responsibility model.

> On the exam: What it means: agree who tests what. In the cloud's shared responsibility model, the provider tests its infrastructure; you test your apps and configurations. Get permission before pentesting a provider.
Scenario cue: 'can we pentest our SaaS provider?' → only within their rules and contract.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-6"></a>
**SIEM log integration**

Supplier's product must send usable logs to your SIEM.

> On the exam: What it means: the supplier's product must produce logs you can send to your SIEM, in a usable format.
Scenario cue: 'a SaaS app gives no access to audit logs' → monitoring blind spot; require log access in the contract.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-7"></a>
**Acquisition phases**

Planning, contracting, monitoring and acceptance, follow-on.

> On the exam: Phases: 1) Planning: define needs and security requirements, assess risk. 2) Contracting: put security requirements in the RFP and contract, evaluate bidders. 3) Monitoring and acceptance: verify delivery meets requirements, acceptance testing. 4) Follow-on: maintenance, support, patches, and finally retirement.
Scenario cue: 'when should security requirements be defined in buying software?' → planning, before vendors are asked to bid.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-8"></a>
**Make, buy or outsource**

Make: build in-house (full control, higher cost). Buy: commercial off-the-shelf software (COTS) (faster, less control, vendor dependency). Outsource: a third party builds or runs it.

> On the exam: Security angle: buying or outsourcing transfers the work, never the accountability. Requirements must be in contracts.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-9"></a>
**Outsourcing risks and controls**

Risks: less visibility, IP loss, insecure coding, foreign jurisdiction, subcontractors, insider threats at the vendor.

> On the exam: Controls: security requirements and SLAs in the contract, right to audit, code reviews and testing of delivered code, code escrow, background checks, NDAs, limit access to data.
Scenario cue: 'offshore team builds the app' → verify code independently before acceptance.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-10"></a>
**CAPEX vs OPEX**

CAPEX (capital expenditure): up-front purchase of long-term assets (servers, perpetual licenses). OPEX (operational expenditure): ongoing costs (subscriptions, cloud, support, staff).

> On the exam: Scenario cue: 'moving from on-premises servers to the cloud' → shifts cost from CAPEX to OPEX.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-11"></a>
**ROI, ROSI and TCO**

ROI: (gain − cost) / cost. ROSI: return on security investment = (risk reduction (ALE saved) − cost of control) / cost of control. TCO: total cost of ownership over the whole life: purchase, implementation, training, maintenance, support, retirement.

> On the exam: Scenario cue: 'justify a security tool to management' → show ROSI in business terms.
Trap: compare options by TCO, not purchase price.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-12"></a>
**COTS security considerations**

Commercial off-the-shelf software: you usually can't see or change the code.

> On the exam: Controls: vendor assessment, certifications (Common Criteria), SOC reports, pentests of the deployed product, secure configuration, patch SLAs, escrow, and isolating it if risk is high.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-13"></a>
**Supplier pre-qualification**

Assess a supplier before choosing them: organization (financial history, conflicts of interest, foreign ownership/control/influence (FOCI), compliance, SLAs, past performance), people (security skills and training), processes (secure development lifecycle, vulnerability and patch track record).

> On the exam: Scenario cue: 'a foreign government has influence over the vendor' → FOCI risk.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-14"></a>
**Acquisition models**

Direct purchase, OEM licensing (software bundled with hardware), partnering/alliances, outsourcing (including offshoring), and managed services.

> On the exam: Security: each model shifts work, never accountability. Offshoring adds jurisdiction and export issues.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-15"></a>
**Supplier claims verification**

Never just trust supplier claims: check vulnerability history, verify features by testing (black-box testing if no source), use independent third parties. Get vendor permission before testing software you don't own.

> On the exam: Trap: reverse engineering vendor code without permission can break the license and the law.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-16"></a>
**COTS, GOTS and MOTS**

COTS: commercial off-the-shelf. GOTS: government off-the-shelf (built for government). MOTS: modified off-the-shelf (COTS customized for you).

> On the exam: Security: modifications need the same reviews as custom code and may void vendor support.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

<a name="t-8-4-17"></a>
**Managed services and SLAs**

Moving operations to a provider (managed security, hosting). SLAs define measurable service levels and penalties.

> On the exam: Scenario cue: 'provider repeatedly misses response times' → enforce SLA penalties; SLAs need measurable metrics.

Covered in the section lesson under [Auditing supplier compliance](#t-8-4-1).

## 8.5 Contractual requirements

<a name="t-8-5-1"></a>
**Intellectual property ownership**

Who owns custom code and derivatives.

> On the exam: What it means: the contract must state who owns custom code, modifications and derived work. Without it, the developer or vendor may own it.
Scenario cue: 'after an outsourced project, the vendor claims ownership of the code' → missing IP clause.

<details><summary>Lesson (24 Nov 2026)</summary>

**8.5 Contractual requirements (10) + 8.AI (3) — the final 13 topics of the CSSLP**

*8.5 angle: the contract is your last line of defense with a supplier — who owns what, who pays when things go wrong, what happens if the supplier disappears.*

**1. Intellectual property ownership (8.5.1)**

By default the **creator owns copyright** → an outsourced developer could own code you paid for unless the contract says otherwise. Contract must state: ownership of **custom code/deliverables** (**work for hire** or explicit **IP assignment**) · how supplier's **background IP** is licensed to you · ownership of **your data** + derivatives · (AI-generated code ownership, 7.AI).

**2. Code escrow (8.5.2)**

**Source code** (+ build instructions, docs, dependencies) deposited with a **neutral third-party escrow agent**; **released to you on trigger events** (vendor **bankrupt**, out of business, **discontinues** product, fails support duties). **Escrow verification** (can it actually be built?) + keep deposits current. Protects **business continuity**.

*Hook: a spare house key kept with a trusted neighbor, handed over only if the owner disappears.*

**3. Liability and indemnification (8.5.3)**

**Liability** = who pays when things go wrong; **limitation-of-liability** caps (often = fees paid), indirect-damage exclusions → negotiate higher caps for **data breaches**. **Indemnification ("hold harmless")** = one party covers the other's losses from **third-party claims** (vendor covers you if sued over its code: patent infringement, breach).

*Hook: liability = who pays for the damage; indemnification = who protects you when someone else sues.*

**4. Warranty (8.5.4)**

Supplier's **promise** the software works as specified for a period: no material defects, matches docs, **no malicious code / hidden backdoors**, OSS licenses respected. Remedies: repair, replace, refund. **"As is" = no warranty** (common for COTS + open source).

**5. EULA (8.5.5)**

End User License Agreement: permitted use, **restrictions** (often **no reverse engineering**, redistribution, benchmarking), scope (users/devices), **telemetry/data collection**, warranty disclaimers, liability limits, termination; **click-wrap / shrink-wrap**. Security: may **forbid security testing**; telemetry privacy.

**6. SLA and NDA (8.5.6)**

**SLA** (7.13) = measurable commitments with penalties. **NDA** = protects confidential info shared (designs, code, **vulnerability details**, **SOC 2 reports**); **mutual** or **one-way**; duties usually **survive** the contract.

**7. Software licensing models (8.5.7)**

**Perpetual** (pay once; maintenance extra) · **subscription** · **per user** / **per seat/device** · **concurrent/floating** (max simultaneous users, license server) · **site/enterprise** · **usage-based** (per API call/compute) · **node-locked** (one machine) · **open source**. Over-deployment → vendor audits + fines.

**8. Maintenance and support agreements (8.5.8)**

Bug fixes, **security patches**, upgrades, support hours/channels, **response/resolution times by severity**, escalation, **end-of-life notice**, duration/renewal, cost (often yearly % of license). Key for security: **guaranteed security-patch timeline**.

**9. Types of intellectual property (8.5.9)**

**Patent** = invention/process (new, non-obvious, useful), ~**20 years**, must **publicly disclose** · **Copyright** = original **expression** (source code, docs), **automatic**, long (author's life + 70) · **Trademark** = brand names/logos, renewable **indefinitely** while used · **Trade secret** = confidential valuable info (algorithms, unpublished code) protected by **secrecy** (NDAs, access control), **no registration, no expiry**, **lost if it leaks** or is lawfully reverse-engineered. Software: code = copyright; novel algorithm = patent (public) or trade secret (hidden).

*Hook: patent = the invention (20 years, made public); copyright = the written expression (automatic); trademark = the brand; trade secret = the recipe locked in the safe (forever, if it stays secret).*

**10. Open source licenses (8.5.10)**

**Permissive:** **MIT**, **BSD** (use in closed source, keep notice) · **Apache 2.0** (+ **explicit patent grant**). **Copyleft:** **GPL** (distribute derivatives → release **your source under GPL**; "viral") · **LGPL** (weaker: **link** from closed code OK; changes **to the library** shared) · **AGPL** (**network use / SaaS counts** as distribution) · **MPL** (file-level). Risks: **license contamination**, missed obligations (attribution, source offer), incompatibility. Controls: **SCA license scanning**, **approved-licenses list**. **No license = all rights reserved** (can't use).

*Hook: permissive = "keep my name"; GPL = "share alike"; AGPL = "share alike, even if you only serve it on the web."*

**11. AI-BOM (8.AI.1)**

AI bill of materials: **models** (name, version, source) + **weights** (hashes) · **training/fine-tuning datasets** (sources, licenses, PII) · **ML libraries/frameworks** · prompts/config · third-party AI APIs · evaluation results. For provenance, **license compliance**, vuln response, **regulatory transparency** (EU AI Act). CycloneDX ML-BOM, SPDX AI profile.

*Hook: the SBOM's ingredient list, plus the model and the data it was raised on.*

**12. Model poisoning and backdoors (8.AI.2)**

Tampered training data or weights → bad behavior **on cue**: **backdoor/trojan** = normal except when a **hidden trigger** (phrase/image) appears → leaks data / wrong answer. Sources: poisoned public datasets, **malicious pretrained models** on public hubs, compromised fine-tuning pipeline. **Pickle files can run code on load → prefer safetensors.** Defenses: trusted sources, **verify hashes/signatures**, **scan model files**, data provenance, trigger testing, **sandboxed loading**.

*Hook: a backdoored model is a sleeper agent — perfectly normal until it hears the code word.*

**13. Selecting open-source models (8.AI.3)**

**Provenance** + publisher reputation (verified orgs) · **license** (some "open" models restrict commercial use / acceptable use) · **model card** (intended use, limitations, training data, evaluations, bias) · **safetensors** + **scan** · **evaluate yourself** (safety, bias, robustness) in a **sandbox** · community activity/updates · resource needs · **pin version + hash** · record in the **AI-BOM**.

**On the exam**

- Contractor wrote the code → ownership per contract (**work for hire / IP assignment**) · vendor bankrupt, buyer gets source from third party → **code escrow**
- Vendor covers you if sued over its code → **indemnification** · "as is" → **no warranty** · no reverse engineering/benchmarking → **EULA** restrictions
- Max 50 simultaneous users → **concurrent (floating)** · algorithm kept secret → **trade secret** · public, ~20 years → **patent**
- MIT in closed source → **yes** (keep notice) · distributed modified GPL → release source under GPL · modified AGPL offered as web service → **must release source**
- Inventory of models, weights, datasets → **AI-BOM** · normal until trigger phrase → **backdoor/trojan (model poisoning)** · model file runs code on load → **pickle** → **safetensors**
- **Traps:** GPL triggers on distribution (AGPL also network use); no license ≠ free to use; "as is" = no warranty; key escrow (7.4) ≠ code escrow.

**Final quick check + your answers**

1. Vendor bankrupt, buyer gets source from a neutral third party → **code escrow** ✅

2. Modified AGPL offered only as a web service → **yes, release the source** ✅

3. Model works normally but leaks data on a specific phrase → **model poisoning (backdoor/trojan)** ✅

**Quick check:** (1) Vendor bankrupt, buyer gets source from neutral third party: arrangement? (2) Modified AGPL offered only as a web service: release source? (3) Model leaks data whenever a specific phrase appears: what is this?

**Answer:** Code escrow; yes (AGPL); model poisoning/backdoor. All correct.

</details>

<a name="t-8-5-2"></a>
**Code escrow**

Source code held by a third party, released if the vendor fails or stops support.

> On the exam: What it is: the vendor's source code is held by a neutral third party and released to you if the vendor goes bankrupt, stops supporting the product or breaches the contract.
Scenario cue: 'critical app from a small vendor that might go out of business' → code escrow.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-3"></a>
**Liability and indemnification**

Who pays when something goes wrong.

> On the exam: Liability: who pays when something goes wrong, and limits on it. Indemnification: one party protects the other from certain claims (e.g., IP infringement).
Scenario cue: 'vendor caps liability at the license fee' → limits how much risk you actually transfer.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-4"></a>
**Warranty**

Vendor guarantees about quality or fitness.

> On the exam: What it is: the vendor's promise about quality or performance for a period. Many software licenses disclaim warranties ('as is'), especially open source.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-5"></a>
**EULA**

End-user license agreement: usage terms and restrictions.

> On the exam: What it is: the End-User License Agreement, the terms for using the software: allowed use, number of users, no reverse engineering, no transfer, liability limits.
Scenario cue: 'a security team wants to reverse engineer vendor software to check it' → may be forbidden by the EULA; get permission.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-6"></a>
**SLA and NDA**

Service commitments; confidentiality obligations.

> On the exam: An SLA carries remedies or penalties; an NDA protects confidential information shared with the vendor.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-7"></a>
**Software licensing models**

Perpetual (buy once), subscription (pay periodically), per user or per device, concurrent users, site license, open source (permissive or copyleft).

> On the exam: Compliance: track licenses (software asset management); unlicensed or over-deployed software causes legal and financial penalties.
Scenario cue: 'audit shows more installations than licenses' → license compliance violation.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-8"></a>
**Maintenance and support agreements**

Contract terms covering updates, patches, bug fixes, support hours, response times, and how long the product will be supported.

> On the exam: Scenario cue: 'vendor takes months to patch a critical flaw' → contract lacked patch timelines and penalties.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-9"></a>
**Types of intellectual property**

Copyright (protects code as expression, automatic), patent (protects a novel invention, must be filed, time-limited), trademark (brand names and logos), trade secret (protected by keeping it secret, e.g., NDAs; lost once disclosed).

> On the exam: Scenario cue: 'protect a proprietary algorithm without public disclosure' → trade secret. 'Protect the product name' → trademark.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

<a name="t-8-5-10"></a>
**Open source licenses**

Permissive (MIT, BSD, Apache: few obligations, Apache includes a patent grant), weak copyleft (LGPL: share changes to the library only), strong copyleft (GPL: distributed derivative works must be open source; AGPL also covers network use). Also freeware, shareware, Creative Commons for content.

> On the exam: Scenario cue: 'commercial product links a GPL library and is distributed' → may have to release its source; legal review needed.

Covered in the section lesson under [Intellectual property ownership](#t-8-5-1).

## 8.AI AI additions in the current outline

<a name="t-8-ai-1"></a>
**AI-BOM**

AI bill of materials: model weights, training datasets, ML libraries.

> On the exam: What it is: an AI bill of materials listing models, versions, weights, training datasets, fine-tuning data and ML libraries.
Scenario cue: 'a popular dataset was found to be poisoned; are we affected?' → an AI-BOM answers it quickly.

<details><summary>Lesson (24 Nov 2026)</summary>

**8.5 Contractual requirements (10) + 8.AI (3) — the final 13 topics of the CSSLP**

*8.5 angle: the contract is your last line of defense with a supplier — who owns what, who pays when things go wrong, what happens if the supplier disappears.*

**1. Intellectual property ownership (8.5.1)**

By default the **creator owns copyright** → an outsourced developer could own code you paid for unless the contract says otherwise. Contract must state: ownership of **custom code/deliverables** (**work for hire** or explicit **IP assignment**) · how supplier's **background IP** is licensed to you · ownership of **your data** + derivatives · (AI-generated code ownership, 7.AI).

**2. Code escrow (8.5.2)**

**Source code** (+ build instructions, docs, dependencies) deposited with a **neutral third-party escrow agent**; **released to you on trigger events** (vendor **bankrupt**, out of business, **discontinues** product, fails support duties). **Escrow verification** (can it actually be built?) + keep deposits current. Protects **business continuity**.

*Hook: a spare house key kept with a trusted neighbor, handed over only if the owner disappears.*

**3. Liability and indemnification (8.5.3)**

**Liability** = who pays when things go wrong; **limitation-of-liability** caps (often = fees paid), indirect-damage exclusions → negotiate higher caps for **data breaches**. **Indemnification ("hold harmless")** = one party covers the other's losses from **third-party claims** (vendor covers you if sued over its code: patent infringement, breach).

*Hook: liability = who pays for the damage; indemnification = who protects you when someone else sues.*

**4. Warranty (8.5.4)**

Supplier's **promise** the software works as specified for a period: no material defects, matches docs, **no malicious code / hidden backdoors**, OSS licenses respected. Remedies: repair, replace, refund. **"As is" = no warranty** (common for COTS + open source).

**5. EULA (8.5.5)**

End User License Agreement: permitted use, **restrictions** (often **no reverse engineering**, redistribution, benchmarking), scope (users/devices), **telemetry/data collection**, warranty disclaimers, liability limits, termination; **click-wrap / shrink-wrap**. Security: may **forbid security testing**; telemetry privacy.

**6. SLA and NDA (8.5.6)**

**SLA** (7.13) = measurable commitments with penalties. **NDA** = protects confidential info shared (designs, code, **vulnerability details**, **SOC 2 reports**); **mutual** or **one-way**; duties usually **survive** the contract.

**7. Software licensing models (8.5.7)**

**Perpetual** (pay once; maintenance extra) · **subscription** · **per user** / **per seat/device** · **concurrent/floating** (max simultaneous users, license server) · **site/enterprise** · **usage-based** (per API call/compute) · **node-locked** (one machine) · **open source**. Over-deployment → vendor audits + fines.

**8. Maintenance and support agreements (8.5.8)**

Bug fixes, **security patches**, upgrades, support hours/channels, **response/resolution times by severity**, escalation, **end-of-life notice**, duration/renewal, cost (often yearly % of license). Key for security: **guaranteed security-patch timeline**.

**9. Types of intellectual property (8.5.9)**

**Patent** = invention/process (new, non-obvious, useful), ~**20 years**, must **publicly disclose** · **Copyright** = original **expression** (source code, docs), **automatic**, long (author's life + 70) · **Trademark** = brand names/logos, renewable **indefinitely** while used · **Trade secret** = confidential valuable info (algorithms, unpublished code) protected by **secrecy** (NDAs, access control), **no registration, no expiry**, **lost if it leaks** or is lawfully reverse-engineered. Software: code = copyright; novel algorithm = patent (public) or trade secret (hidden).

*Hook: patent = the invention (20 years, made public); copyright = the written expression (automatic); trademark = the brand; trade secret = the recipe locked in the safe (forever, if it stays secret).*

**10. Open source licenses (8.5.10)**

**Permissive:** **MIT**, **BSD** (use in closed source, keep notice) · **Apache 2.0** (+ **explicit patent grant**). **Copyleft:** **GPL** (distribute derivatives → release **your source under GPL**; "viral") · **LGPL** (weaker: **link** from closed code OK; changes **to the library** shared) · **AGPL** (**network use / SaaS counts** as distribution) · **MPL** (file-level). Risks: **license contamination**, missed obligations (attribution, source offer), incompatibility. Controls: **SCA license scanning**, **approved-licenses list**. **No license = all rights reserved** (can't use).

*Hook: permissive = "keep my name"; GPL = "share alike"; AGPL = "share alike, even if you only serve it on the web."*

**11. AI-BOM (8.AI.1)**

AI bill of materials: **models** (name, version, source) + **weights** (hashes) · **training/fine-tuning datasets** (sources, licenses, PII) · **ML libraries/frameworks** · prompts/config · third-party AI APIs · evaluation results. For provenance, **license compliance**, vuln response, **regulatory transparency** (EU AI Act). CycloneDX ML-BOM, SPDX AI profile.

*Hook: the SBOM's ingredient list, plus the model and the data it was raised on.*

**12. Model poisoning and backdoors (8.AI.2)**

Tampered training data or weights → bad behavior **on cue**: **backdoor/trojan** = normal except when a **hidden trigger** (phrase/image) appears → leaks data / wrong answer. Sources: poisoned public datasets, **malicious pretrained models** on public hubs, compromised fine-tuning pipeline. **Pickle files can run code on load → prefer safetensors.** Defenses: trusted sources, **verify hashes/signatures**, **scan model files**, data provenance, trigger testing, **sandboxed loading**.

*Hook: a backdoored model is a sleeper agent — perfectly normal until it hears the code word.*

**13. Selecting open-source models (8.AI.3)**

**Provenance** + publisher reputation (verified orgs) · **license** (some "open" models restrict commercial use / acceptable use) · **model card** (intended use, limitations, training data, evaluations, bias) · **safetensors** + **scan** · **evaluate yourself** (safety, bias, robustness) in a **sandbox** · community activity/updates · resource needs · **pin version + hash** · record in the **AI-BOM**.

**On the exam**

- Contractor wrote the code → ownership per contract (**work for hire / IP assignment**) · vendor bankrupt, buyer gets source from third party → **code escrow**
- Vendor covers you if sued over its code → **indemnification** · "as is" → **no warranty** · no reverse engineering/benchmarking → **EULA** restrictions
- Max 50 simultaneous users → **concurrent (floating)** · algorithm kept secret → **trade secret** · public, ~20 years → **patent**
- MIT in closed source → **yes** (keep notice) · distributed modified GPL → release source under GPL · modified AGPL offered as web service → **must release source**
- Inventory of models, weights, datasets → **AI-BOM** · normal until trigger phrase → **backdoor/trojan (model poisoning)** · model file runs code on load → **pickle** → **safetensors**
- **Traps:** GPL triggers on distribution (AGPL also network use); no license ≠ free to use; "as is" = no warranty; key escrow (7.4) ≠ code escrow.

**Final quick check + your answers**

1. Vendor bankrupt, buyer gets source from a neutral third party → **code escrow** ✅

2. Modified AGPL offered only as a web service → **yes, release the source** ✅

3. Model works normally but leaks data on a specific phrase → **model poisoning (backdoor/trojan)** ✅

**Quick check:** (1) Vendor bankrupt, buyer gets source from neutral third party: arrangement? (2) Modified AGPL offered only as a web service: release source? (3) Model leaks data whenever a specific phrase appears: what is this?

**Answer:** Code escrow; yes (AGPL); model poisoning/backdoor. All correct.

</details>

<a name="t-8-ai-2"></a>
**Model poisoning and backdoors**

Malicious behavior hidden in pre-trained models.

> On the exam: What it is: malicious behavior hidden in a model, triggered by a specific input (backdoor), or introduced through poisoned training data.
Defense: get models from trusted sources, verify hashes and signatures, scan model files (some formats like pickle can run code when loaded), test behavior.

Covered in the section lesson under [AI-BOM](#t-8-ai-1).

<a name="t-8-ai-3"></a>
**Selecting open-source models**

Security and bias criteria before adopting a model.

> On the exam: Criteria: trusted source and provenance, license terms, documentation (model cards), known bias and safety evaluations, maintenance, safe file format.

Covered in the section lesson under [AI-BOM](#t-8-ai-1).
