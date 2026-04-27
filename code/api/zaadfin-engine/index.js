const express = require('express');
const mysql = require('mysql2/promise');
require('dotenv').config();

const app = express();
const port = process.env.PORT || 3001;

// Partnership Rules (PDF Agreement)
const RULES = {
  RESERVE_PERCENT: 0.20, // 20% Development Reserve for Stream A
  INCENTIVE_PERCENT: 0.15, // 15% Sales Incentive for Stream B
  PARTNER_SPLIT: 0.25, // 25% equal split
  PARTNERS: ['Jasim', 'Muhzin', 'Haami', 'Aslam']
};

async function getLedger() {
  const connection = await mysql.createConnection({
    host: process.env.DB_HOST || 'localhost',
    user: process.env.DB_USERNAME,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
  });

  const prefix = process.env.DB_PREFIX || 'zdc_';

  // 1. Fetch Paid Invoices (Documents of type 'invoice' with status 'paid' or 'partial')
  // Note: We'll calculate based on the total paid amount in transactions if needed, 
  // but for now we assume full payment if status is 'paid'.
  const [invoices] = await connection.execute(`
    SELECT d.id, d.document_number, d.amount, c.name as category_name, d.status
    FROM ${prefix}documents d
    LEFT JOIN ${prefix}categories c ON d.category_id = c.id
    WHERE d.type = 'invoice' AND d.status IN ('paid', 'partial')
  `);

  let partnersData = RULES.PARTNERS.reduce((acc, name) => {
    acc[name] = { name, share: 0, incentive: 0 };
    return acc;
  }, {});

  let reservesTotal = 0;

  for (const inv of invoices) {
    const amount = parseFloat(inv.amount);
    const category = inv.category_name || '';

    // Determine Stream
    if (category.toLowerCase().includes('workforceos') || category.toLowerCase().includes('stream a')) {
      // Stream A: 20% Reserve, 80% split equally
      const reserve = amount * RULES.RESERVE_PERCENT;
      const distributable = amount - reserve;
      reservesTotal += reserve;

      const perPartner = distributable * RULES.PARTNER_SPLIT;
      RULES.PARTNERS.forEach(p => partnersData[p].share += perPartner);

    } else {
      // Default to Stream B: 15% Incentive to closer, 85% split equally
      const incentive = amount * RULES.INCENTIVE_PERCENT;
      const distributable = amount - incentive;

      // TODO: Lookup closer from tags in zdc_mediables or custom fields
      // For now, default closer is Jasim if not specified
      const closer = 'Jasim'; 
      partnersData[closer].incentive += incentive;

      const perPartner = distributable * RULES.PARTNER_SPLIT;
      RULES.PARTNERS.forEach(p => partnersData[p].share += perPartner);
    }
  }

  await connection.end();

  return {
    partners: Object.values(partnersData),
    reserves: reservesTotal,
    lastUpdate: new Date().toISOString()
  };
}

app.get('/api/ledger', async (req, res) => {
  try {
    const data = await getLedger();
    res.json(data);
  } catch (err) {
    console.error('ZaadFin Error:', err);
    res.status(500).json({ error: err.message });
  }
});

app.listen(port, () => {
  console.log(`ZaadFin Engine running on port ${port}`);
});
