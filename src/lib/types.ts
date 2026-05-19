export type RagStatus = "Green" | "Amber" | "Red";

export type QualityResult = {
  check_id: string;
  domain: string;
  check_name: string;
  severity: string;
  rag_status: RagStatus;
  records_checked: number;
  records_failed: number;
  failure_rate: number;
  owner: string;
  region: string;
  run_timestamp: string;
};

export type ExceptionItem = {
  exception_id: string;
  domain: string;
  issue_type: string;
  severity: string;
  status: string;
  owner: string;
  region: string;
  source_system: string;
  opened_at: string;
  age_days: number;
  sla_days: number;
  root_cause: string;
  recommended_action: string;
};

export type KpiSnapshot = {
  snapshot_date: string;
  domain: string;
  quality_score: number;
};

export type ReconciliationBreak = {
  position_id: string;
  client_id: string;
  security_id: string;
  portfolio_id: string;
  region: string;
  quantity: number;
  market_value: number;
  close_price: number;
  expected_value: number;
  break_amount: number;
  breach: boolean;
  source_system: string;
};

export type DashboardData = {
  quality: QualityResult[];
  exceptions: ExceptionItem[];
  kpi: KpiSnapshot[];
  recon: ReconciliationBreak[];
};
