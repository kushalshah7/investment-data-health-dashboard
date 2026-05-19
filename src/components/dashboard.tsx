"use client";

import { useMemo, useState } from "react";
import { Fragment } from "react";
import type { DashboardData, ExceptionItem, KpiSnapshot, QualityResult, ReconciliationBreak } from "@/lib/types";

type View = "overview" | "domain" | "exceptions" | "recon" | "lineage" | "controls";

const views: { id: View; label: string }[] = [
  { id: "overview", label: "Executive Overview" },
  { id: "domain", label: "Domain Health" },
  { id: "exceptions", label: "Exception Backlog" },
  { id: "recon", label: "Reconciliation Monitor" },
  { id: "lineage", label: "Lineage & Ownership" },
  { id: "controls", label: "Control Run History" }
];

const ragColors = {
  Green: "#168a45",
  Amber: "#d38b00",
  Red: "#c7362f"
};

function unique(values: string[]) {
  return Array.from(new Set(values)).sort();
}

function formatNumber(value: number) {
  return new Intl.NumberFormat("en-US").format(Math.round(value));
}

function formatMoney(value: number) {
  return `$${(value / 1_000_000).toFixed(1)}M`;
}

function avg(values: number[]) {
  return values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : 0;
}

function MetricCard({ label, value, note, tone }: { label: string; value: string; note: string; tone?: "good" | "warn" | "bad" }) {
  return (
    <section className={`metric ${tone ?? ""}`}>
      <span>{label}</span>
      <strong>{value}</strong>
      <p>{note}</p>
    </section>
  );
}

function Segmented({
  label,
  values,
  selected,
  onChange
}: {
  label: string;
  values: string[];
  selected: string[];
  onChange: (next: string[]) => void;
}) {
  return (
    <section className="filterGroup">
      <div className="filterLabel">
        <span>{label}</span>
        <button type="button" onClick={() => onChange(values)}>
          All
        </button>
      </div>
      <div className="chips">
        {values.map((value) => {
          const active = selected.includes(value);
          return (
            <button
              type="button"
              key={value}
              className={active ? "chip active" : "chip"}
              onClick={() =>
                onChange(active ? selected.filter((item) => item !== value) : [...selected, value])
              }
            >
              {value}
            </button>
          );
        })}
      </div>
    </section>
  );
}

function BarChart({ rows, valueLabel = "value" }: { rows: { label: string; value: number; color?: string }[]; valueLabel?: string }) {
  const max = Math.max(...rows.map((row) => row.value), 1);
  return (
    <div className="barChart">
      {rows.map((row) => (
        <div className="barRow" key={row.label}>
          <span>{row.label}</span>
          <div className="barTrack">
            <div className="barFill" style={{ width: `${(row.value / max) * 100}%`, background: row.color ?? "#2f6fed" }} />
          </div>
          <strong>
            {row.value.toFixed(valueLabel === "rate" ? 1 : 0)}
            {valueLabel === "rate" ? "%" : ""}
          </strong>
        </div>
      ))}
    </div>
  );
}

function TrendChart({ rows }: { rows: KpiSnapshot[] }) {
  const trend = Object.values(
    rows.reduce<Record<string, { date: string; scores: number[] }>>((acc, row) => {
      acc[row.snapshot_date] ??= { date: row.snapshot_date, scores: [] };
      acc[row.snapshot_date].scores.push(row.quality_score);
      return acc;
    }, {})
  ).map((row) => ({ date: row.date, score: avg(row.scores) }));
  const min = Math.min(...trend.map((row) => row.score), 90);
  const max = Math.max(...trend.map((row) => row.score), 100);
  const points = trend
    .map((row, index) => {
      const x = (index / Math.max(trend.length - 1, 1)) * 100;
      const y = 100 - ((row.score - min) / Math.max(max - min, 1)) * 88 - 6;
      return `${x},${y}`;
    })
    .join(" ");

  return (
    <div className="trend">
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-label="Daily quality score trend">
        <defs>
          <linearGradient id="trendGradient" x1="0" x2="1" y1="0" y2="0">
            <stop offset="0%" stopColor="#2f6fed" />
            <stop offset="100%" stopColor="#15a36d" />
          </linearGradient>
        </defs>
        <polyline points={points} fill="none" stroke="url(#trendGradient)" strokeWidth="3" vectorEffect="non-scaling-stroke" />
      </svg>
      <div className="trendScale">
        <span>{min.toFixed(1)}%</span>
        <span>{max.toFixed(1)}%</span>
      </div>
    </div>
  );
}

function Heatmap({ rows }: { rows: QualityResult[] }) {
  const domains = unique(rows.map((row) => row.domain));
  const regions = unique(rows.map((row) => row.region));
  return (
    <div className="heatmap" style={{ gridTemplateColumns: `180px repeat(${regions.length}, 1fr)` }}>
      <span />
      {regions.map((region) => (
        <strong key={region}>{region}</strong>
      ))}
      {domains.map((domain) => (
        <Fragment key={domain}>
          <b key={`${domain}-label`}>{domain}</b>
          {regions.map((region) => {
            const rate = avg(rows.filter((row) => row.domain === domain && row.region === region).map((row) => row.failure_rate));
            const color = rate > 12 ? "#c7362f" : rate > 4 ? "#d38b00" : "#168a45";
            return (
              <span key={`${domain}-${region}`} style={{ background: color }}>
                {rate.toFixed(1)}%
              </span>
            );
          })}
        </Fragment>
      ))}
    </div>
  );
}

function DataTable<T extends Record<string, string | number | boolean>>({
  rows,
  columns
}: {
  rows: T[];
  columns: { key: keyof T; label: string; format?: (value: T[keyof T]) => string }[];
}) {
  return (
    <div className="tableWrap">
      <table>
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={String(column.key)}>{column.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={index}>
              {columns.map((column) => (
                <td key={String(column.key)}>{column.format ? column.format(row[column.key]) : String(row[column.key])}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Dashboard({ initialData }: { initialData: DashboardData }) {
  const [view, setView] = useState<View>("overview");
  const [regions, setRegions] = useState(() => unique(initialData.quality.map((row) => row.region)));
  const [domains, setDomains] = useState(() => unique(initialData.quality.map((row) => row.domain)));
  const [owners, setOwners] = useState<string[]>([]);

  const allRegions = useMemo(() => unique(initialData.quality.map((row) => row.region)), [initialData.quality]);
  const allDomains = useMemo(() => unique(initialData.quality.map((row) => row.domain)), [initialData.quality]);
  const allOwners = useMemo(() => unique(initialData.quality.map((row) => row.owner)), [initialData.quality]);

  const data = useMemo(() => {
    const quality = initialData.quality.filter(
      (row) =>
        (regions.length === 0 || regions.includes(row.region)) &&
        (domains.length === 0 || domains.includes(row.domain)) &&
        (owners.length === 0 || owners.includes(row.owner))
    );
    const exceptions = initialData.exceptions.filter(
      (row) =>
        (regions.length === 0 || regions.includes(row.region)) &&
        (domains.length === 0 || domains.includes(row.domain)) &&
        (owners.length === 0 || owners.includes(row.owner))
    );
    const recon = initialData.recon.filter((row) => regions.length === 0 || regions.includes(row.region));
    const kpi = initialData.kpi.filter((row) => domains.length === 0 || domains.includes(row.domain));
    return { quality, exceptions, recon, kpi };
  }, [domains, initialData, owners, regions]);

  const openExceptions = data.exceptions.filter((item) => item.status !== "Resolved");
  const breaches = openExceptions.filter((item) => item.age_days > item.sla_days);
  const health =
    100 -
    (data.quality.reduce((sum, row) => sum + row.records_failed, 0) /
      Math.max(data.quality.reduce((sum, row) => sum + row.records_checked, 0), 1)) *
      100;
  const worstDomain =
    Object.entries(
      data.quality.reduce<Record<string, number[]>>((acc, row) => {
        acc[row.domain] ??= [];
        acc[row.domain].push(row.failure_rate);
        return acc;
      }, {})
    ).sort((a, b) => avg(b[1]) - avg(a[1]))[0]?.[0] ?? "No data";

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span>IM</span>
          <div>
            <strong>Investment Data</strong>
            <p>Health Control Room</p>
          </div>
        </div>
        <nav>
          {views.map((item) => (
            <button key={item.id} className={view === item.id ? "active" : ""} onClick={() => setView(item.id)}>
              {item.label}
            </button>
          ))}
        </nav>
        <Segmented label="Region" values={allRegions} selected={regions} onChange={setRegions} />
        <Segmented label="Domain" values={allDomains} selected={domains} onChange={setDomains} />
        <Segmented label="Owner" values={allOwners} selected={owners} onChange={setOwners} />
      </aside>

      <section className="content">
        <header className="hero">
          <div>
            <p>Investment Operations Dashboard</p>
            <h1>Data health, exceptions, reconciliation, and ownership in one review surface.</h1>
          </div>
          <div className="heroBadge">
            <span>Latest refresh</span>
            <strong>{new Date(data.quality[0]?.run_timestamp ?? Date.now()).toLocaleString()}</strong>
          </div>
        </header>

        {view === "overview" && (
          <>
            <section className="metricsGrid">
              <MetricCard label="Overall Health" value={`${health.toFixed(1)}%`} note="Weighted by failed records" tone={health >= 95 ? "good" : health >= 85 ? "warn" : "bad"} />
              <MetricCard label="Records Checked" value={formatNumber(data.quality.reduce((sum, row) => sum + row.records_checked, 0))} note="Across selected controls" />
              <MetricCard label="Open Exceptions" value={formatNumber(openExceptions.length)} note="Resolved items excluded" />
              <MetricCard label="SLA Breaches" value={formatNumber(breaches.length)} note="Open and past target" tone={breaches.length ? "bad" : "good"} />
              <MetricCard label="Worst Domain" value={worstDomain} note="Highest average failure rate" tone="warn" />
              <MetricCard label="Recon Break Rate" value={`${(data.recon.filter((row) => row.breach).length / Math.max(data.recon.length, 1) * 100).toFixed(1)}%`} note="Position-to-price tolerance" />
            </section>
            <section className="grid two">
              <article className="panel">
                <h2>RAG Failure Heatmap</h2>
                <Heatmap rows={data.quality} />
              </article>
              <article className="panel">
                <h2>Quality Score Trend</h2>
                <TrendChart rows={data.kpi} />
              </article>
            </section>
            <section className="grid two">
              <article className="panel">
                <h2>Top Recurring Issues</h2>
                <BarChart rows={issueRows(data.exceptions).slice(0, 6)} />
              </article>
              <article className="panel">
                <h2>Domain Failure Rates</h2>
                <BarChart rows={domainRows(data.quality)} valueLabel="rate" />
              </article>
            </section>
          </>
        )}

        {view === "domain" && (
          <section className="panel">
            <h2>Domain Health</h2>
            <BarChart rows={controlRows(data.quality).slice(0, 12)} valueLabel="rate" />
            <DataTable rows={data.quality.slice().sort((a, b) => b.failure_rate - a.failure_rate).slice(0, 18)} columns={[
              { key: "domain", label: "Domain" },
              { key: "check_name", label: "Control" },
              { key: "rag_status", label: "RAG" },
              { key: "records_failed", label: "Failed" },
              { key: "failure_rate", label: "Failure %", format: (value) => `${Number(value).toFixed(1)}%` },
              { key: "owner", label: "Owner" },
              { key: "region", label: "Region" }
            ]} />
          </section>
        )}

        {view === "exceptions" && (
          <section className="panel">
            <h2>Exception Backlog</h2>
            <div className="metricsGrid compact">
              <MetricCard label="Open" value={formatNumber(openExceptions.length)} note="Requires action" />
              <MetricCard label="In Progress" value={formatNumber(data.exceptions.filter((item) => item.status === "In Progress").length)} note="Owned remediation" />
              <MetricCard label="Resolved" value={formatNumber(data.exceptions.filter((item) => item.status === "Resolved").length)} note="Closed evidence" />
              <MetricCard label="Breached" value={formatNumber(breaches.length)} note="Past SLA" tone="bad" />
            </div>
            <BarChart rows={ownerRows(openExceptions)} />
            <DataTable rows={openExceptions.slice().sort((a, b) => b.age_days - a.age_days).slice(0, 20)} columns={[
              { key: "exception_id", label: "ID" },
              { key: "domain", label: "Domain" },
              { key: "issue_type", label: "Issue" },
              { key: "severity", label: "Severity" },
              { key: "owner", label: "Owner" },
              { key: "age_days", label: "Age" },
              { key: "sla_days", label: "SLA" },
              { key: "recommended_action", label: "Action" }
            ]} />
          </section>
        )}

        {view === "recon" && (
          <section className="panel">
            <h2>Reconciliation Monitor</h2>
            <section className="metricsGrid compact">
              <MetricCard label="Break Rate" value={`${(data.recon.filter((row) => row.breach).length / Math.max(data.recon.length, 1) * 100).toFixed(1)}%`} note="Tolerance breaches" />
              <MetricCard label="Break Amount" value={formatMoney(data.recon.reduce((sum, row) => sum + row.break_amount, 0))} note="Absolute exposure" />
              <MetricCard label="Impacted Positions" value={formatNumber(data.recon.filter((row) => row.breach).length)} note="Above threshold" />
            </section>
            <BarChart rows={securityRows(data.recon).slice(0, 12)} />
            <DataTable rows={data.recon.slice().sort((a, b) => b.break_amount - a.break_amount).slice(0, 24)} columns={[
              { key: "position_id", label: "Position" },
              { key: "security_id", label: "Security" },
              { key: "portfolio_id", label: "Portfolio" },
              { key: "region", label: "Region" },
              { key: "market_value", label: "Market Value", format: (value) => formatMoney(Number(value)) },
              { key: "break_amount", label: "Break Amount", format: (value) => formatMoney(Number(value)) },
              { key: "source_system", label: "Source" }
            ]} />
          </section>
        )}

        {view === "lineage" && (
          <section className="panel lineage">
            <h2>Data Lineage & Ownership</h2>
            <div className="lineageFlow">
              {["Source Systems", "Raw Extracts", "SQLite Staging", "Python Quality Engine", "KPI Snapshots", "React Dashboard"].map((step) => (
                <div key={step}>{step}</div>
              ))}
            </div>
            <DataTable rows={ownershipRows(data.quality)} columns={[
              { key: "domain", label: "Domain" },
              { key: "owner", label: "Owner" },
              { key: "controls", label: "Controls" },
              { key: "records", label: "Records Checked", format: (value) => formatNumber(Number(value)) },
              { key: "failure", label: "Avg Failure", format: (value) => `${Number(value).toFixed(1)}%` }
            ]} />
          </section>
        )}

        {view === "controls" && (
          <section className="panel">
            <h2>Control Run History</h2>
            <BarChart rows={controlRows(data.quality).slice(0, 16)} valueLabel="rate" />
            <DataTable rows={data.quality.slice().sort((a, b) => b.records_failed - a.records_failed)} columns={[
              { key: "check_id", label: "Check ID" },
              { key: "domain", label: "Domain" },
              { key: "check_name", label: "Control" },
              { key: "severity", label: "Severity" },
              { key: "rag_status", label: "RAG" },
              { key: "records_checked", label: "Checked", format: (value) => formatNumber(Number(value)) },
              { key: "records_failed", label: "Failed", format: (value) => formatNumber(Number(value)) }
            ]} />
          </section>
        )}
      </section>
    </main>
  );
}

function issueRows(rows: ExceptionItem[]) {
  return Object.entries(
    rows.reduce<Record<string, number>>((acc, row) => {
      acc[row.issue_type] = (acc[row.issue_type] ?? 0) + 1;
      return acc;
    }, {})
  )
    .map(([label, value]) => ({ label, value }))
    .sort((a, b) => b.value - a.value);
}

function ownerRows(rows: ExceptionItem[]) {
  return Object.entries(
    rows.reduce<Record<string, number>>((acc, row) => {
      acc[row.owner] = (acc[row.owner] ?? 0) + 1;
      return acc;
    }, {})
  )
    .map(([label, value]) => ({ label, value }))
    .sort((a, b) => b.value - a.value);
}

function domainRows(rows: QualityResult[]) {
  return Object.entries(
    rows.reduce<Record<string, number[]>>((acc, row) => {
      acc[row.domain] ??= [];
      acc[row.domain].push(row.failure_rate);
      return acc;
    }, {})
  )
    .map(([label, values]) => ({ label, value: avg(values), color: avg(values) > 12 ? ragColors.Red : avg(values) > 4 ? ragColors.Amber : ragColors.Green }))
    .sort((a, b) => b.value - a.value);
}

function controlRows(rows: QualityResult[]) {
  return rows
    .map((row) => ({
      label: `${row.domain.replace(" Data", "")}: ${row.check_name.split(" - ")[0]}`,
      value: row.failure_rate,
      color: ragColors[row.rag_status]
    }))
    .sort((a, b) => b.value - a.value);
}

function securityRows(rows: ReconciliationBreak[]) {
  return Object.entries(
    rows.reduce<Record<string, number>>((acc, row) => {
      acc[row.security_id] = (acc[row.security_id] ?? 0) + row.break_amount;
      return acc;
    }, {})
  )
    .map(([label, value]) => ({ label, value: value / 1_000_000 }))
    .sort((a, b) => b.value - a.value);
}

function ownershipRows(rows: QualityResult[]) {
  return Object.values(
    rows.reduce<Record<string, { domain: string; owner: string; controls: number; records: number; failures: number[] }>>((acc, row) => {
      const key = `${row.domain}-${row.owner}`;
      acc[key] ??= { domain: row.domain, owner: row.owner, controls: 0, records: 0, failures: [] };
      acc[key].controls += 1;
      acc[key].records += row.records_checked;
      acc[key].failures.push(row.failure_rate);
      return acc;
    }, {})
  ).map((row) => ({
    domain: row.domain,
    owner: row.owner,
    controls: row.controls,
    records: row.records,
    failure: avg(row.failures)
  }));
}
