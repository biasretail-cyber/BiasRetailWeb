require("/opt/outline/build/server/scripts/bootstrap");

const { createContext } = require("/opt/outline/build/server/context");
const { sequelize } = require("/opt/outline/build/server/storage/database");
const types = require("/opt/outline/build/shared/types");
const models = require("/opt/outline/build/server/models");
const documentCreator = require("/opt/outline/build/server/commands/documentCreator").default;

const getModel = (name) => (models.default && models.default[name]) || models[name];

const Team = getModel("Team");
const User = getModel("User");
const Collection = getModel("Collection");
const Document = getModel("Document");

const collections = [
  {
    name: "Company",
    description: "Company overview, domains, and operating conventions.",
    docs: [
      {
        title: "Overview",
        text: `# Zaadcore

Zaadcore is the umbrella workspace for code, client work, internal operations, marketing, and infrastructure.

## What lives here

- Code: software projects across web, API, mobile, and experiments.
- Clients: one folder per client engagement.
- Ops: SOPs, legal, finance, and HR.
- Marketing: brand, content, and assets.
- Infra: VPS, DNS, GitHub, and hosting operations.

## How the system is split

- Git is the operational workspace for code, infra, and sensitive internal detail.
- Docs is the read and edit surface for team-facing documentation.
- Books is the system of record for invoices, expenses, and reports.
`
      },
      {
        title: "Domains & Services",
        text: `# Domains & Services

## Active services

- https://docs.zaadcore.cloud — Outline workspace for documentation.
- https://books.zaadcore.cloud — Akaunting bookkeeping and finance system.

## Planned subdomains

- zaadcore.cloud — marketing site.
- app.zaadcore.cloud — reserved for a future product.
- api.zaadcore.cloud — reserved for a future backend.

## Rule of thumb

Use docs.zaadcore.cloud for shared documentation and books.zaadcore.cloud for money workflows. Keep code, infra, and secret-bearing details in Git.
`
      },
      {
        title: "Conventions",
        text: `# Conventions

## Naming

- Client folders use lowercase hyphenated slugs.
- Branches use feat/, fix/, chore/, or client/<client>/<short>.

## Source of truth

- Documentation for people belongs in docs.zaadcore.cloud.
- Bookkeeping belongs in books.zaadcore.cloud.
- Secrets never belong in docs, chat, or Git.

## Working model

Start in the right bucket, prefer templates when they exist, and keep each document in a single canonical home.
`
      }
    ]
  },
  {
    name: "Code",
    description: "Software projects across all engineering buckets.",
    docs: [
      {
        title: "Overview",
        text: `# Code

Zaadcore software work is split into four buckets:

- Web — websites, landing pages, and frontends.
- API — backends and services.
- Mobile — iOS and Android work.
- Experiments — R&D, prototypes, and throwaway exploration.

Each project should live in the correct bucket and start from a standard project skeleton when possible.
`
      },
      {
        title: "Starting a New Project",
        text: `# Starting a New Project

## Default flow

1. Copy the new-project template into the correct code bucket.
2. Fill in the README, local rules, and environment shape.
3. Initialize Git.
4. Create the repository in the Zaadcore GitHub organization.
5. Push main and continue from there.

## Guardrails

- Keep secrets out of Git.
- Keep repo names short and clear.
- Add project-specific rules only where the project needs them.
`
      },
      {
        title: "Project Buckets",
        text: `# Project Buckets

## Web

Public sites, landing pages, dashboards, and browser-based interfaces.

## API

Application backends, internal services, webhooks, and supporting infrastructure code.

## Mobile

Native and cross-platform mobile apps.

## Experiments

Prototypes, proofs of concept, and research work that may or may not graduate into a product.
`
      }
    ]
  },
  {
    name: "Clients",
    description: "Client-facing project structure and operating flow.",
    docs: [
      {
        title: "Overview",
        text: `# Clients

Each client gets a dedicated folder and a clean working structure.

## Core rule

Use one lowercase hyphenated slug per client and keep all client-specific documents, deliverables, and communication inside that client folder.
`
      },
      {
        title: "Starting a New Client",
        text: `# Starting a New Client

## Default flow

1. Copy the client template.
2. Rename it to the client slug.
3. Fill in the README and any client-specific operating notes.
4. Use the docs, deliverables, and communications folders consistently.

The goal is one repeatable workspace per client, not a pile of ad hoc files.
`
      },
      {
        title: "Finished Engagements",
        text: `# Finished Engagements

Completed client work should be moved into archive rather than deleted.

This keeps historical context available without cluttering active client work.
`
      }
    ]
  },
  {
    name: "Marketing",
    description: "Brand, content, and publishing structure.",
    docs: [
      {
        title: "Overview",
        text: `# Marketing

Marketing work is split across three areas:

- Brand — logo, colors, typography, and voice.
- Content — blog posts, newsletters, and social drafts.
- Assets — images, video, and source files.

The goal is to keep creative assets, publishing plans, and brand rules easy to find.
`
      },
      {
        title: "Brand Basics",
        text: `# Brand Basics

    This page is the editable brand source for repo-synced theme tokens.

    ## Editable theme tokens

    Keep the labels exactly as written and only change the values after the colon.

    - Primary color: #56d6ff
    - Secondary color: #84f5cc
    - Accent color: #ff8c7a
    - Warm accent color: #ffc56e
    - Background color: #07111f
    - Background accent color: #0e2237
    - Surface color: rgba(10, 27, 44, 0.82)
    - Surface strong color: rgba(7, 18, 31, 0.92)
    - Border color: rgba(149, 194, 255, 0.18)
    - Text color: #edf4ff
    - Muted text color: #98aac2
    - Heading font: Space Grotesk
    - Body font: Space Grotesk
    - Mono font: IBM Plex Mono

    ## Notes

    - Use hex or rgba color values.
    - Use the exact font family name you want the UI to use.
    - After editing this page in Outline, run the repo mirror or wait for the sync job.
    - The mirrored Markdown stays generated. The editable source is this Outline page.
`
      },
      {
        title: "Social Channels",
        text: `# Social Channels

## Current channels

- Instagram: zaadcore
- X / Twitter: to be defined
- LinkedIn: to be defined

Use this space to clarify who owns each channel, what gets posted where, and the current publishing rhythm.
`
      }
    ]
  },
  {
    name: "Ops",
    description: "Internal operations across SOPs, finance, legal, and HR.",
    docs: [
      {
        title: "Overview",
        text: `# Ops

Operations covers the business plumbing that keeps Zaadcore running.

## Main areas

- SOPs
- Legal
- Finance
- HR

Operational detail that is sensitive stays in Git. Team-readable policy and process can live here.
`
      },
      {
        title: "Finance",
        text: `# Finance

The system of record is Akaunting at https://books.zaadcore.cloud.

## What lives in Git versus Books

- Books holds the real invoices, expenses, bills, and reports.
- Git holds templates, reference categories, tax tracking, and exported archival snapshots.

## Workflow

Issue invoices and log expenses in Akaunting. Use Git only for supporting templates and long-term exported records.
`
      },
      {
        title: "SOPs, Legal & HR",
        text: `# SOPs, Legal & HR

## SOPs

Standard operating procedures for recurring work, handoffs, and internal routines.

## Legal

Contracts, NDAs, privacy policies, and entity documents.

## HR

Team onboarding, offboarding, and internal people operations.

Sensitive operational records should remain in Git or the appropriate system of record, not in broadly visible docs.
`
      }
    ]
  },
  {
    name: "Infra",
    description: "Hosting, GitHub, DNS, and production environment overview.",
    docs: [
      {
        title: "Overview",
        text: `# Infra

Infrastructure covers the cloud side of Zaadcore.

## Main areas

- Hostinger VPS and domain management
- GitHub organization and repository conventions
- DNS records as text

Detailed machine-facing infrastructure notes stay in Git. This collection is the high-level map.
`
      },
      {
        title: "DNS Map",
        text: `# DNS Map

## Current records of note

- docs.zaadcore.cloud -> 82.29.162.140
- books.zaadcore.cloud -> 82.29.162.140
- www.zaadcore.cloud -> zaadcore.cloud

## Planned endpoints

- zaadcore.cloud for the marketing site
- app.zaadcore.cloud for a future product
- api.zaadcore.cloud for a future backend
`
      },
      {
        title: "GitHub & Repo Rules",
        text: `# GitHub & Repo Rules

## Defaults

- Organization: zaadcore
- Default branch: main
- Commit style: imperative mood

## Branch naming

- feat/<short>
- fix/<short>
- chore/<short>
- client/<client>/<short>

## Important rule

Do not force-push main.
`
      }
    ]
  }
];

async function ensureCollection(ctx, user, team, spec) {
  let collection = await Collection.findOne({
    where: { teamId: team.id, name: spec.name },
    transaction: ctx.state.transaction,
  });

  if (!collection) {
    collection = await Collection.createWithCtx(
      ctx,
      {
        name: spec.name,
        description: spec.description,
        teamId: team.id,
        createdById: user.id,
        sort: Collection.DEFAULT_SORT,
        permission: types.CollectionPermission.ReadWrite,
      },
      undefined,
      {}
    );
    console.log(`created collection: ${spec.name}`);
  } else {
    console.log(`existing collection: ${spec.name}`);
  }

  for (let index = 0; index < spec.docs.length; index += 1) {
    const doc = spec.docs[index];
    const existing = await Document.unscoped().findOne({
      where: {
        teamId: team.id,
        collectionId: collection.id,
        title: doc.title,
      },
      transaction: ctx.state.transaction,
    });

    if (existing) {
      console.log(`existing doc: ${spec.name} / ${doc.title}`);
      continue;
    }

    await documentCreator(ctx, {
      title: doc.title,
      text: doc.text,
      collectionId: collection.id,
      publish: true,
      index,
      parentDocumentId: null,
    });

    console.log(`created doc: ${spec.name} / ${doc.title}`);
  }
}

async function main() {
  const team = await Team.findOne({ order: [["createdAt", "ASC"]] });
  const user = await User.findOne({
    where: team ? { teamId: team.id } : undefined,
    order: [["createdAt", "ASC"]],
  });

  if (!team || !user) {
    throw new Error("Cannot seed sidebar without an existing team and user.");
  }

  for (const spec of collections) {
    await sequelize.transaction(async (transaction) => {
      const ctx = createContext({ user, ip: "127.0.0.1", transaction });
      await ensureCollection(ctx, user, team, spec);
    });
  }

  const collectionCount = await Collection.count({ where: { teamId: team.id } });
  const documentCount = await Document.count({ where: { teamId: team.id } });

  console.log(`done: collections=${collectionCount} documents=${documentCount}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });