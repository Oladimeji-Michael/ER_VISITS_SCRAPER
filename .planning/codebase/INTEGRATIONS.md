# External Integrations

**Analysis Date:** 2026-04-27

## APIs & External Services

**Web Scraping:**
- AHRQ HCUP Fast Stats - Primary data source for ER visits data
  - URL: `https://datatools.ahrq.gov/hcup-fast-stats/`
  - Endpoint: DownloadTable_StatePayerED Excel file
  - SDK/Client: requests library for HTTP requests
  - Auth: Not required (public data)

**Document Viewing:**
- Microsoft Office Online - For viewing Excel files via web interface
  - URL: `https://view.officeapps.live.com/`
  - Purpose: Excel file preview
  - Auth: Not required

## Data Storage

**Databases:**
- Not applicable - Uses local Excel files for data storage

**File Storage:**
- Local filesystem - Stores data in `data/` directory structure
  - `data/raw/` - Original scraped data
  - `data/cleaned/` - Processed and validated data
  - `data/reports/` - Generated reports
  - `data/logs/` - Application logs

**Caching:**
- Not detected - No caching mechanism implemented

## Authentication & Identity

**Auth Provider:**
- Not applicable - No authentication required for public data sources

## Monitoring & Observability

**Error Tracking:**
- Built-in logging - Custom logging implementation
  - Location: `data/logs/` directory

**Logs:**
- Custom logging - Writes log files to local filesystem

## CI/CD & Deployment

**Hosting:**
- GitHub - Code repository hosting
  - Skills deployed as GitHub repository

**CI Pipeline:**
- Not detected - No automated CI/CD pipelines found

## Environment Configuration

**Required env vars:**
- Not required - No environment variables detected

**Secrets location:**
- Not applicable - No secrets or API keys needed

## Webhooks & Callbacks

**Incoming:**
- Not detected - No webhook endpoints

**Outgoing:**
- Not detected - No outgoing webhooks

---

*Integration audit: 2026-04-27*