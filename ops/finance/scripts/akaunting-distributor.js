#!/usr/bin/env node

/**
 * Akaunting Partner Profit Distributor
 * 
 * Rules:
 * - Stream A (WorkforceOS): 20% Dev Reserve, then 25% split to 4 partners.
 * - Stream B (Other): 15% Sales Incentive to closer, then 25% split to 4 partners.
 */

const API_TOKEN = process.env.AKAUNTING_API_TOKEN;
const BOOKS_URL = process.env.BOOKS_URL || 'https://books.zaadcore.cloud';

if (!API_TOKEN) {
    console.error('Error: AKAUNTING_API_TOKEN is not set.');
    console.error('Make sure you have loaded your secrets: source ~/.zaadcore/secrets.env');
    process.exit(1);
}

async function fetchPaidInvoices() {
    const response = await fetch(`${BOOKS_URL}/api/common/invoices?search=status:paid&limit=100`, {
        headers: {
            'Authorization': `Bearer ${API_TOKEN}`,
            'Accept': 'application/json',
            'X-Company-Id': '1' // Assuming company ID 1
        }
    });

    if (!response.ok) {
        throw new Error(`Akaunting API error: ${response.status} ${response.statusText}`);
    }

    const data = await response.json();
    return data.data; // Akaunting returns { data: [...] }
}

function distribute(invoices) {
    const partners = ['Jasim', 'Muhzin', 'Haami', 'Aslam'];
    const summary = {
        totalRevenue: 0,
        devReserve: 0,
        salesIncentives: { Jasim: 0, Muhzin: 0, Haami: 0, Aslam: 0 },
        partnerSplits: { Jasim: 0, Muhzin: 0, Haami: 0, Aslam: 0 },
        invoicesProcessed: 0
    };

    invoices.forEach(inv => {
        const amount = parseFloat(inv.amount);
        const category = inv.category ? inv.category.name : '';
        const tags = inv.tags ? inv.tags.map(t => t.name.toLowerCase()) : [];
        
        summary.totalRevenue += amount;
        summary.invoicesProcessed++;

        let distributableAmount = amount;

        // --- Stream A Logic ---
        if (category.includes('Stream A') || category.includes('WorkforceOS')) {
            const reserve = amount * 0.20;
            summary.devReserve += reserve;
            distributableAmount -= reserve;
            console.log(`[Stream A] Invoice ${inv.invoice_number}: ${amount} AED -> Reserve: ${reserve}`);
        } 
        // --- Stream B Logic ---
        else if (category.includes('Stream B') || category.includes('Services')) {
            const closerTag = tags.find(t => t.startsWith('closer-'));
            if (closerTag) {
                const partnerName = closerTag.replace('closer-', '').charAt(0).toUpperCase() + closerTag.replace('closer-', '').slice(1);
                if (summary.salesIncentives[partnerName] !== undefined) {
                    const incentive = amount * 0.15;
                    summary.salesIncentives[partnerName] += incentive;
                    distributableAmount -= incentive;
                    console.log(`[Stream B] Invoice ${inv.invoice_number}: ${amount} AED -> Incentive (${partnerName}): ${incentive}`);
                }
            } else {
                console.log(`[Stream B] Invoice ${inv.invoice_number}: ${amount} AED -> No closer found, 100% split.`);
            }
        } else {
            console.log(`[Other] Invoice ${inv.invoice_number}: ${amount} AED -> Defaulting to 100% split.`);
        }

        // --- Final 25% Split ---
        const splitPerPartner = distributableAmount / 4;
        partners.forEach(p => {
            summary.partnerSplits[p] += splitPerPartner;
        });
    });

    return summary;
}

async function main() {
    console.log(`--- Akaunting Distribution Report ---`);
    console.log(`Target: ${BOOKS_URL}`);
    
    try {
        const invoices = await fetchPaidInvoices();
        console.log(`Fetched ${invoices.length} paid invoices.\n`);
        
        const report = distribute(invoices);
        
        console.log(`\n--- Summary ---`);
        console.log(`Total Revenue: ${report.totalRevenue.toFixed(2)} AED`);
        console.log(`Dev Reserve (20% A): ${report.devReserve.toFixed(2)} AED`);
        
        console.log(`\nSales Incentives (15% B):`);
        Object.entries(report.salesIncentives).forEach(([name, amount]) => {
            if (amount > 0) console.log(`  - ${name}: ${amount.toFixed(2)} AED`);
        });

        console.log(`\nNet Partner Payouts (25% split):`);
        Object.entries(report.partnerSplits).forEach(([name, amount]) => {
            const total = amount + (report.salesIncentives[name] || 0);
            console.log(`  - ${name}: ${total.toFixed(2)} AED (${amount.toFixed(2)} split + ${report.salesIncentives[name].toFixed(2)} incentive)`);
        });

    } catch (error) {
        console.error('Error running distributor:', error.message);
    }
}

main();
