# app-store-mcp

MCP server for managing Google Play, Apple App Store, and Huawei AppGallery deployments via [Fastlane](https://fastlane.tools).

## Features

- **20 tools** across 3 app stores + utility checks
- **Fastlane-powered** — uses battle-tested Fastlane actions under the hood
- **Claude Code plugin** — install with one command
- **Guided setup** — returns setup instructions when Fastlane or Fastfile is missing

## Prerequisites

- Python 3.11+
- [Fastlane](https://docs.fastlane.tools/getting-started/ios/setup/) installed (`brew install fastlane` or `gem install fastlane`)
- For Huawei: `fastlane add_plugin huawei_appgallery`

## Installation

### As Claude Code Plugin

```bash
/plugin marketplace add omert11/app-store-mcp
/plugin install app-store-mcp
```

### Manual Setup

```bash
git clone https://github.com/omert11/app-store-mcp.git
cd app-store-mcp
uv venv && uv pip install -e .
```

Add to Claude Code:

```bash
claude mcp add app-store-mcp -- uv run --directory /path/to/app-store-mcp python server.py
```

## Configuration

Set environment variables for the stores you want to use:

### Google Play

| Variable | Description |
|----------|-------------|
| `GOOGLE_PLAY_JSON_KEY` | Path to service account JSON key |

### Apple App Store

| Variable | Description |
|----------|-------------|
| `APPLE_API_KEY_ID` | App Store Connect API Key ID |
| `APPLE_API_ISSUER_ID` | App Store Connect API Issuer ID |
| `APPLE_API_KEY_PATH` | Path to .p8 key file |

### Huawei AppGallery

| Variable | Description |
|----------|-------------|
| `HUAWEI_CLIENT_ID` | AppGallery client ID |
| `HUAWEI_CLIENT_SECRET` | AppGallery client secret |
| `HUAWEI_APP_ID` | Huawei App ID |

## Tools

### Utility

| Tool | Description |
|------|-------------|
| `check_fastlane` | Check Fastlane installation, version, and plugins |
| `check_fastfile` | Check if Fastfile exists, return setup instructions if not |

### Google Play

| Tool | Description |
|------|-------------|
| `google_play_upload` | Upload APK/AAB |
| `google_play_update_metadata` | Update listing (title, description, keywords) |
| `google_play_upload_screenshots` | Upload screenshots |
| `google_play_manage_release` | Manage tracks (internal/alpha/beta/production) |
| `google_play_app_status` | Query app status |
| `google_play_reviews` | Read reviews/ratings |

### Apple App Store

| Tool | Description |
|------|-------------|
| `apple_store_upload` | Upload IPA |
| `apple_store_update_metadata` | Update listing |
| `apple_store_upload_screenshots` | Upload screenshots |
| `apple_store_manage_release` | Manage releases (TestFlight/submit/release) |
| `apple_store_app_status` | Query app status |
| `apple_store_reviews` | Read reviews/ratings |

### Huawei AppGallery

| Tool | Description |
|------|-------------|
| `huawei_upload` | Upload APK/AAB |
| `huawei_update_metadata` | Update listing |
| `huawei_upload_screenshots` | Upload screenshots |
| `huawei_manage_release` | Manage releases/phased rollout |
| `huawei_app_status` | Query app status |
| `huawei_reviews` | Read reviews |

## Usage Examples

```
"Upload my app.aab to Google Play internal track"
"Update App Store metadata from fastlane/metadata"
"Submit the latest build for App Store review"
"Upload screenshots to Huawei AppGallery"
"Check if Fastlane is installed"
"What's the current status of my app on Google Play?"
```

## License

MIT
