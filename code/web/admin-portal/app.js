const systemCards = [
  {
    name: "Docs",
    category: "Knowledge",
    description: "Outline workspace for company structure, operating notes, and partner-safe documentation.",
    href: "https://docs.zaadcore.cloud",
    accent: "var(--cyan)",
    status: "live",
    cta: "Open docs",
  },
  {
    name: "Books",
    category: "Finance",
    description: "Akaunting for invoices, expenses, and reporting. The app is ready on the VPS; public DNS is still missing.",
    href: "https://books.zaadcore.cloud",
    accent: "var(--amber)",
    status: "pending",
    cta: "Open books",
  },
  {
    name: "GitHub",
    category: "Code",
    description: "Source control, repos, issues, and pull requests for Zaadcore projects.",
    href: "https://github.com/zaadcore",
    accent: "var(--coral)",
    status: "external",
    cta: "Open GitHub",
  },
  {
    name: "Hostinger",
    category: "Infra",
    description: "Domain, VPS, and DNS control plane. Use this for records, snapshots, and VPS account management.",
    href: "https://hpanel.hostinger.com/",
    accent: "var(--mint)",
    status: "external",
    cta: "Open hPanel",
  },
  {
    name: "Root Repo",
    category: "Workspace",
    description: "Operational source of truth for code, infra, ops, client work, and templates under the Zaadcore tree.",
    href: "https://github.com/zaadcore",
    accent: "#89a8ff",
    status: "external",
    cta: "Open repos",
  },
  {
    name: "Admin Route",
    category: "Next",
    description: "Reserve admin.zaadcore.cloud as the shared launch surface and place SSO in front when the access layer is ready.",
    href: "#",
    accent: "#c28cff",
    status: "pending",
    cta: "Plan route",
  },
];

const buckets = [
  {
    name: "Code",
    label: "Build",
    description: "Web, API, mobile, and experiments live in the repo and stay versioned there.",
    accent: "var(--cyan)",
  },
  {
    name: "Clients",
    label: "Delivery",
    description: "One folder per client, one repeatable structure per engagement.",
    accent: "var(--mint)",
  },
  {
    name: "Ops",
    label: "Run",
    description: "SOPs, legal, finance references, and HR process live here.",
    accent: "var(--amber)",
  },
  {
    name: "Marketing",
    label: "Reach",
    description: "Brand, content, and assets stay separate from product and infra work.",
    accent: "var(--coral)",
  },
  {
    name: "Infra",
    label: "Host",
    description: "DNS, GitHub rules, VPS notes, and deployment surface for production.",
    accent: "#89a8ff",
  },
];

const nextSteps = [
  {
    title: "Add finance DNS",
    body: "Create the books A record pointing at 82.29.162.140, then enable the books Caddy block.",
    accent: "var(--amber)",
  },
  {
    title: "Reserve admin host",
    body: "Add admin.zaadcore.cloud as the dedicated entrypoint for this portal instead of overloading other apps.",
    accent: "var(--cyan)",
  },
  {
    title: "Add SSO later",
    body: "Front the portal and internal apps with a shared identity layer once the access model is stable.",
    accent: "var(--mint)",
  },
  {
    title: "Keep boundaries hard",
    body: "Do not rebuild documentation, accounting, or infra control inside this portal. Link out to the right system.",
    accent: "var(--coral)",
  },
];

const statusMap = {
  live: {
    label: "ready",
    className: "status-live",
  },
  pending: {
    label: "pending",
    className: "status-pending",
  },
  external: {
    label: "external",
    className: "status-external",
  },
};

function renderSystemCards() {
  const grid = document.querySelector("#system-grid");

  grid.innerHTML = systemCards
    .map((item) => {
      const status = statusMap[item.status];
      const linkAttributes = item.href === "#" ? 'aria-disabled="true"' : 'target="_blank" rel="noreferrer"';
      const linkLabel = item.href === "#" ? "Route not deployed yet" : item.cta;

      return `
        <article class="system-card" style="--accent: ${item.accent}">
          <div class="status-row">
            <span class="system-meta">${item.category}</span>
            <span class="status-pill ${status.className}">${status.label}</span>
          </div>
          <div>
            <h4>${item.name}</h4>
          </div>
          <p class="system-description">${item.description}</p>
          <a class="launch-link" href="${item.href}" ${linkAttributes}>${linkLabel}</a>
        </article>
      `;
    })
    .join("");
}

function renderBuckets() {
  const grid = document.querySelector("#bucket-grid");

  grid.innerHTML = buckets
    .map(
      (item) => `
        <article class="bucket-card" style="--accent: ${item.accent}">
          <span class="bucket-label">${item.label}</span>
          <h4>${item.name}</h4>
          <p>${item.description}</p>
        </article>
      `
    )
    .join("");
}

function renderNextSteps() {
  const grid = document.querySelector("#next-grid");

  grid.innerHTML = nextSteps
    .map(
      (item, index) => `
        <article class="next-card" style="--accent: ${item.accent}">
          <span class="next-step-index">0${index + 1}</span>
          <h4>${item.title}</h4>
          <p>${item.body}</p>
        </article>
      `
    )
    .join("");
}

async function renderLedger() {
  const container = document.querySelector("#ledger-rows");
  if (!container) return;

  try {
    const response = await fetch("https://fin.zaadcore.cloud/api/ledger");
    if (!response.ok) throw new Error("API Offline");
    const data = await response.json();
    
    container.innerHTML = data.partners
      .map((partner) => {
        const total = partner.share + partner.incentive;
        return `
          <div class="ledger-row">
            <div class="partner-name">${partner.name}</div>
            <div class="amount">${partner.share.toLocaleString()} AED</div>
            <div class="amount">${partner.incentive.toLocaleString()} AED</div>
            <div class="amount total-amount">${total.toLocaleString()} AED</div>
          </div>
        `;
      })
      .join("");
  } catch (err) {
    console.warn("Using mock data: ZaadFin Engine not yet deployed.");
    // Fallback to mock data for now
    const mockPartners = [
      { name: "Jasim", share: 12450.0, incentive: 0 },
      { name: "Muhzin", share: 12450.0, incentive: 0 },
      { name: "Haami", share: 12450.0, incentive: 4500.0 },
      { name: "Aslam", share: 12450.0, incentive: 1200.0 },
    ];
    
    container.innerHTML = mockPartners
      .map((partner) => {
        const total = partner.share + partner.incentive;
        return `
          <div class="ledger-row">
            <div class="partner-name">${partner.name}</div>
            <div class="amount">${partner.share.toLocaleString()} AED</div>
            <div class="amount">${partner.incentive.toLocaleString()} AED</div>
            <div class="amount total-amount">${total.toLocaleString()} AED</div>
          </div>
        `;
      })
      .join("");
  }
}

renderSystemCards();
renderBuckets();
renderNextSteps();
renderLedger();