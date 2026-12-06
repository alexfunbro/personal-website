## T1. Requirements baseline and Agile plan

### 1.1 Target audience and user goals

| Audience | Goal on the site |
|---|---|
| Teachers / TSIS examiner | Check that required content, three languages and engineering evidence are present |
| Recruiters and internship coordinators (e.g. QA / software internships in Almaty) | Quickly see education, skills, projects and a safe contact method |
| Master's admission committees abroad | Understand academic background, interests (astrophysics, data) and plans |
| Classmates, friends, family in Kazakhstan | Read about me in Kazakh or Russian |

### 1.2 Scope, constraints, risks and exclusions

**In scope:** a static multi-page personal website (Home, Education, Projects, Interests, Plans, Contact, 404) in Kazakh, Russian and English; responsive layout; client-side contact form that opens the visitor's mail client; deployment to InfinityFree with HTTPS.

**Constraints:** free tools only (Bolt.new free tokens, InfinityFree free hosting and subdomain, no purchased domain); InfinityFree runs PHP/static files only (no Node.js), so the site must have no build step; one-day timeline before the deadline (6 Dec 2026, 23:59); individual work.

**Exclusions:** authentication and private areas (optional — deliberately not implemented, see design decision D3), server-side form handling, analytics/tracking, CMS, blog.

**Risks:**

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | AI generator invents facts (awards, grades) | High | High | "Do not invent facts" rule in prompt and AGENTS.md; manual content review (T2) |
| R-02 | Bolt generates a React/Vite app that cannot run on InfinityFree | Medium | High | Hosting constraint stated first in the prompt; reviewed generated files |
| R-03 | Poor Kazakh machine translation | Medium | Medium | Manual review of every kk string; consistent terminology table |
| R-04 | Free token limit on Bolt runs out | Medium | Medium | One large, well-specified initial prompt; small targeted follow-ups |
| R-05 | Oversharing personal data | Low | High | Public/private/omitted classification (T2) |
| R-06 | InfinityFree free SSL/propagation delay | Medium | Medium | Deploy early; use the subdomain's HTTPS version and record limitations |

### 1.3 Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Home page shows a short introduction and a visible language selector | Must |
| FR-02 | Education page presents KBTU, major (Information Systems) and previous high school | Must |
| FR-03 | Learning portfolio lists completed subjects with accurate one-line descriptions | Must |
| FR-04 | Interests page lists hobbies, achievements and extracurricular activities | Must |
| FR-05 | Projects page shows evidence of skills; external links only when safe to publish | Must |
| FR-06 | Plans page describes future study and career plans | Must |
| FR-07 | Contact page provides professional links, a validated contact form (mailto, no server) and a short privacy statement | Must |
| FR-08 | All content, navigation, buttons, validation messages, titles and meta descriptions exist in Kazakh, Russian and English | Must |
| FR-09 | A language switcher is present on every page; the choice persists across pages and reloads and updates `<html lang>` | Must |
| FR-10 | A custom trilingual 404 page links back to Home | Should |

### 1.4 Non-functional requirements

| ID | Category | Requirement (measurable) |
|---|---|---|
| NFR-01 | Responsiveness | Layout usable without horizontal scrolling from 320 px to 1920 px; hamburger menu below 768 px |
| NFR-02 | Usability | Any page reachable from any other page in ≤ 2 clicks; active page highlighted in navigation |
| NFR-03 | Accessibility | Semantic landmarks, skip link, alt text, visible focus, full keyboard navigation, WCAG 2.1 AA colour contrast, `prefers-reduced-motion` respected |
| NFR-04 | Privacy | No phone number, home address, grades, ID numbers or documents published |
| NFR-05 | Security | HTTPS only; no secrets in source; no inline event handlers; user input never inserted via `innerHTML`; Content-Security-Policy meta tag |
| NFR-06 | Performance | No JS framework; each page < 500 KB total transfer; Lighthouse performance ≥ 90 on desktop |
| NFR-07 | Maintainability | All strings in one dictionary file (`js/i18n.js`) with stable keys; one stylesheet with CSS custom properties; README.md and AGENTS.md describe conventions |
| NFR-08 | Internationalisation | UTF-8 everywhere; all Kazakh letters (ә ғ қ ң ө ұ ү һ і) render on the deployed site |

### 1.5 User stories and acceptance criteria

| Story | Acceptance criteria (Given / When / Then) | Traces to |
|---|---|---|
| **US-01** As a recruiter, I want to see who Iskander is on the first screen, so that I can decide whether to read further. | **AC-01** Given I open the home page, when it loads, then I see name, study programme and a one-paragraph intro above the fold. | FR-01 |
| **US-02** As a Kazakh-speaking visitor, I want to switch the site to Kazakh, so that I can read in my language. | **AC-02** Given any page is open, when I click "KZ", then all visible text, the page title and `<html lang>` change to Kazakh. **AC-03** Given I chose Kazakh, when I open another page or reload, then the site stays in Kazakh. | FR-08, FR-09 |
| **US-03** As an admissions officer, I want to see education and completed subjects, so that I can evaluate academic background. | **AC-04** Given I open Education, when the page loads, then KBTU, Information Systems major, expected graduation year and previous high school are shown, and a list of subjects with descriptions. | FR-02, FR-03 |
| **US-04** As a teacher, I want to browse projects, so that I can see evidence of skills. | **AC-05** Given I open Projects, when the page loads, then each project shows a title, my role, technologies and status; external links open over HTTPS in a new tab with `rel="noopener"`. | FR-05 |
| **US-05** As a visitor, I want to contact Iskander without seeing his phone number, so that I can reach him safely. | **AC-06** Given I submit the form with an empty or invalid field, when I press Send, then a message in the current language explains the error and focus moves to the field. **AC-07** Given all fields are valid, when I press Send, then my mail client opens with the message pre-filled. | FR-07, NFR-04 |
| **US-06** As a phone user, I want the site to work on a small screen, so that I can read it on the go. | **AC-08** Given a 375 px wide screen, when I open any page, then there is no horizontal scroll and the hamburger menu opens and closes the navigation. | NFR-01 |
| **US-07** As a keyboard / screen-reader user, I want accessible navigation, so that I can use the site without a mouse. | **AC-09** Given I press Tab on page load, then a "Skip to content" link appears first and every interactive element shows a visible focus outline. | NFR-03 |
| **US-08** As a visitor who followed a broken link, I want a helpful error page, so that I am not lost. | **AC-10** Given I open a non-existent URL, when the server returns 404, then a trilingual 404 page with a link Home is shown. | FR-10 |

### 1.6 Prioritised backlog and iterations

| # | Backlog item | Priority | Iteration |
|---|---|---|---|
| B1 | Requirements, stories, privacy classification | Must | It. 1 |
| B2 | Sitemap, wireframes, UML, i18n design | Must | It. 1 |
| B3 | Initial Bolt generation of all pages + i18n engine | Must | It. 1 |
| B4 | Fill real content, review translations | Must | It. 2 |
| B5 | Contact form validation in three languages | Must | It. 2 |
| B6 | Agentic code review and fixes | Must | It. 2 |
| B7 | Testing (automated + manual + user test) | Must | It. 2 |
| B8 | Deployment to InfinityFree, HTTPS, launch checks | Must | It. 2 |
| B9 | Dark mode, animations | Could | It. 2 |
| B10 | Authenticated private photo area | Won't (this release) | — |

**Iteration 1 (planning, design, first generation)** delivered B1–B3. **Iteration 2 (content, quality, launch)** delivered B4–B9.

**Checkpoint log (what changed after each supervision checkpoint):**

| Checkpoint | Change recorded |
|---|---|
| CP-01 Requirements | Authentication moved to "Won't" because a cosmetic login earns no credit and there is no private content worth protecting; NFR-06 made measurable (Lighthouse ≥ 90). |
| CP-02 Design | Chose single dictionary file over three separate HTML copies per language (D1). Added 404 page (FR-10). |
| CP-03 Prototype | Bolt's first output reviewed: {{CP3_CHANGES}} |
| CP-04 Quality | Agentic review findings applied (see T7); defects from testing fixed (see T6). |
| CP-05 Launch | Deployed to InfinityFree; HTTPS verified; limitations recorded (T8). |
