import { promises as fs } from "fs";
import path from "path";
import type { DashboardData } from "./types";

const processedDir = path.join(process.cwd(), "data", "processed");

function parseCsv(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let value = "";
  let row: string[] = [];
  let quoted = false;

  for (let index = 0; index < text.length; index += 1) {
    const char = text[index];
    const next = text[index + 1];
    if (char === '"' && quoted && next === '"') {
      value += '"';
      index += 1;
    } else if (char === '"') {
      quoted = !quoted;
    } else if (char === "," && !quoted) {
      row.push(value);
      value = "";
    } else if ((char === "\n" || char === "\r") && !quoted) {
      if (char === "\r" && next === "\n") index += 1;
      row.push(value);
      if (row.some((cell) => cell.length > 0)) rows.push(row);
      row = [];
      value = "";
    } else {
      value += char;
    }
  }

  if (value.length > 0 || row.length > 0) {
    row.push(value);
    rows.push(row);
  }

  const [headers, ...records] = rows;
  return records.map((record) =>
    Object.fromEntries(headers.map((header, index) => [header, record[index] ?? ""]))
  );
}

async function loadCsv(name: string) {
  return parseCsv(await fs.readFile(path.join(processedDir, name), "utf8"));
}

function numberValue(value: string) {
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : 0;
}

export async function readDashboardData(): Promise<DashboardData> {
  const [qualityRows, exceptionRows, kpiRows, reconRows] = await Promise.all([
    loadCsv("data_quality_results.csv"),
    loadCsv("exception_backlog.csv"),
    loadCsv("kpi_daily_snapshot.csv"),
    loadCsv("reconciliation_breaks.csv")
  ]);

  return {
    quality: qualityRows.map((row) => ({
      check_id: row.check_id,
      domain: row.domain,
      check_name: row.check_name,
      severity: row.severity,
      rag_status: row.rag_status as "Green" | "Amber" | "Red",
      records_checked: numberValue(row.records_checked),
      records_failed: numberValue(row.records_failed),
      failure_rate: numberValue(row.failure_rate),
      owner: row.owner,
      region: row.region,
      run_timestamp: row.run_timestamp
    })),
    exceptions: exceptionRows.map((row) => ({
      exception_id: row.exception_id,
      domain: row.domain,
      issue_type: row.issue_type,
      severity: row.severity,
      status: row.status,
      owner: row.owner,
      region: row.region,
      source_system: row.source_system,
      opened_at: row.opened_at,
      age_days: numberValue(row.age_days),
      sla_days: numberValue(row.sla_days),
      root_cause: row.root_cause,
      recommended_action: row.recommended_action
    })),
    kpi: kpiRows.map((row) => ({
      snapshot_date: row.snapshot_date,
      domain: row.domain,
      quality_score: numberValue(row.quality_score)
    })),
    recon: reconRows.map((row) => ({
      position_id: row.position_id,
      client_id: row.client_id,
      security_id: row.security_id,
      portfolio_id: row.portfolio_id,
      region: row.region,
      quantity: numberValue(row.quantity),
      market_value: numberValue(row.market_value),
      close_price: numberValue(row.close_price),
      expected_value: numberValue(row.expected_value),
      break_amount: numberValue(row.break_amount),
      breach: row.breach === "True" || row.breach === "true",
      source_system: row.source_system
    }))
  };
}
