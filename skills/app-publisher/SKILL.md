---
name: app-publisher
description: >
  Manage app deployments to Google Play, Apple App Store, and Huawei AppGallery via Fastlane.
  Use this skill whenever the user mentions anything related to mobile app publishing, app store
  management, or app distribution — even if they don't say "Fastlane" explicitly. This includes:
  uploading APK/AAB/IPA files, updating store listings or metadata, uploading screenshots,
  managing release tracks or staged rollouts, reading app reviews or ratings, checking app status,
  submitting for review, TestFlight distribution, promoting builds between tracks, or setting up
  Fastlane for app store deployment. Also trigger when the user mentions Google Play Console,
  App Store Connect, Huawei AppGallery Connect, or any app store publishing workflow.
license: MIT
---

# App Publisher Skill

You have access to 20 MCP tools for managing app store deployments via Fastlane. These tools let you upload binaries, manage metadata, handle screenshots, control release tracks, and read reviews across Google Play, Apple App Store, and Huawei AppGallery.

## First-Time Setup Check

On the **first interaction** in a session, run these checks to establish the environment:

1. Call `check_fastlane` — if it fails, share the installation instructions and stop
2. Call `check_fastfile` with the user's project directory — if it fails, share the setup instructions and stop

Once both checks pass, you don't need to repeat them for subsequent tool calls in the same session.

## Choosing the Right Tool

Ask the user which store(s) they want to target if not obvious from context. All tools require a `project_dir` parameter — use the current working directory if the user doesn't specify one.

### Upload Binaries
| User says... | Tool to use |
|---|---|
| "Upload my AAB to Google Play" | `google_play_upload` |
| "Push this IPA to App Store" | `apple_store_upload` |
| "Deploy APK to Huawei" | `huawei_upload` |

### Update Store Listings
| User says... | Tool to use |
|---|---|
| "Update the Play Store description" | `google_play_update_metadata` |
| "Change the App Store title and keywords" | `apple_store_update_metadata` |
| "Update Huawei listing" | `huawei_update_metadata` |

### Screenshots
| User says... | Tool to use |
|---|---|
| "Upload new screenshots to Play Store" | `google_play_upload_screenshots` |
| "Update App Store screenshots" | `apple_store_upload_screenshots` |
| "Add screenshots to Huawei" | `huawei_upload_screenshots` |

### Release Management
| User says... | Tool to use |
|---|---|
| "Promote to production on Google Play" | `google_play_manage_release` |
| "Submit to TestFlight" | `apple_store_manage_release` (action: testflight) |
| "Submit for App Store review" | `apple_store_manage_release` (action: submit) |
| "Do a staged rollout on Huawei" | `huawei_manage_release` |

### Status & Reviews
| User says... | Tool to use |
|---|---|
| "What's the status of my app on Play Store?" | `google_play_app_status` |
| "Show me recent App Store reviews" | `apple_store_reviews` |
| "Check Huawei app status" | `huawei_app_status` |

## Tool Reference

### Utility
- `check_fastlane` — Verify Fastlane installation, version, and installed plugins
- `check_fastfile` — Check if Fastfile exists in project directory; returns setup instructions if missing

### Google Play (all require `package_name` and `project_dir`)
- `google_play_upload` — Upload APK/AAB to a release track
- `google_play_update_metadata` — Update listing text from metadata directory
- `google_play_upload_screenshots` — Upload screenshots from a directory
- `google_play_manage_release` — Manage tracks, promote builds, staged rollouts
- `google_play_app_status` — Query current app and track status
- `google_play_reviews` — Read recent reviews and ratings

### Apple App Store (all require `project_dir`)
- `apple_store_upload` — Upload IPA file
- `apple_store_update_metadata` — Update listing from metadata directory
- `apple_store_upload_screenshots` — Upload screenshots from a directory
- `apple_store_manage_release` — TestFlight upload, submit for review, or release
- `apple_store_app_status` — Query build and review status
- `apple_store_reviews` — Read recent reviews and ratings

### Huawei AppGallery (all require `project_dir`)
- `huawei_upload` — Upload APK/AAB (requires fastlane-plugin-huawei_appgallery)
- `huawei_update_metadata` — Update listing from metadata directory
- `huawei_upload_screenshots` — Upload screenshots from a directory
- `huawei_manage_release` — Submit for review with optional phased rollout
- `huawei_app_status` — Query current app info
- `huawei_reviews` — Read recent reviews

## Environment Variables

Each store needs credentials configured as MCP environment variables. If credentials are missing, the tool will tell you exactly which variables need to be set — relay this to the user.

- **Google Play:** `GOOGLE_PLAY_JSON_KEY` (path to service account JSON)
- **Apple:** `APPLE_API_KEY_ID`, `APPLE_API_ISSUER_ID`, `APPLE_API_KEY_PATH` (App Store Connect API key)
- **Huawei:** `HUAWEI_CLIENT_ID`, `HUAWEI_CLIENT_SECRET`, `HUAWEI_APP_ID`

## Error Handling

- **"Fastlane is not installed"** → Share the install commands from the error message
- **"No Fastfile found"** → Share the setup steps; offer to help create one if the user asks
- **"Missing environment variables"** → Tell the user which vars to set and where to get the credentials
- **Fastlane command fails** → Show the full error output so the user can diagnose
