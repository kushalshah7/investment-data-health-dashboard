create table clients (
  client_id text primary key,
  client_name text,
  region text,
  country text,
  onboarding_date date,
  client_status text,
  owner_team text,
  last_updated_at timestamp
);

create table securities (
  security_id text,
  isin text,
  ticker text,
  security_name text,
  asset_class text,
  currency text,
  exchange text,
  issuer text,
  reference_data_status text,
  last_updated_at timestamp
);
