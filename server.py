#!/usr/bin/env python3
"""
MCP Server for App Store Management.

Manages Google Play, Apple App Store, and Huawei AppGallery deployments
via Fastlane. Requires Fastlane to be installed on the system.
"""

import os
import shutil
import subprocess
from typing import Optional

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------

mcp = FastMCP("app_store_mcp")

# ---------------------------------------------------------------------------
# Environment variables
# ---------------------------------------------------------------------------

GOOGLE_PLAY_JSON_KEY = os.environ.get("GOOGLE_PLAY_JSON_KEY", "")
APPLE_API_KEY_ID = os.environ.get("APPLE_API_KEY_ID", "")
APPLE_API_ISSUER_ID = os.environ.get("APPLE_API_ISSUER_ID", "")
APPLE_API_KEY_PATH = os.environ.get("APPLE_API_KEY_PATH", "")
HUAWEI_CLIENT_ID = os.environ.get("HUAWEI_CLIENT_ID", "")
HUAWEI_CLIENT_SECRET = os.environ.get("HUAWEI_CLIENT_SECRET", "")
HUAWEI_APP_ID = os.environ.get("HUAWEI_APP_ID", "")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _ensure_fastlane() -> str | None:
    """Return an error message if Fastlane is not installed, else None."""
    if shutil.which("fastlane") is None:
        return (
            "Error: Fastlane is not installed.\n\n"
            "Install it with one of the following methods:\n"
            "  brew install fastlane\n"
            "  gem install fastlane\n"
            "  # or see https://docs.fastlane.tools/getting-started/ios/setup/"
        )
    return None


def _ensure_fastfile(cwd: str) -> str | None:
    """Return an error message if no Fastfile is found, else None."""
    fastfile_locations = [
        os.path.join(cwd, "fastlane", "Fastfile"),
        os.path.join(cwd, "Fastfile"),
    ]
    for path in fastfile_locations:
        if os.path.isfile(path):
            return None
    return (
        "Error: No Fastfile found in the project directory.\n\n"
        "To set up Fastlane for your project:\n"
        "  1. cd into your project root\n"
        "  2. Run: fastlane init\n"
        "  3. Follow the prompts to configure your lanes\n\n"
        "For Google Play:\n"
        "  fastlane init\n"
        "  # Then add supply lanes for upload/metadata\n\n"
        "For Apple App Store:\n"
        "  fastlane init\n"
        "  # Then add deliver/pilot lanes\n\n"
        "For Huawei AppGallery:\n"
        "  fastlane add_plugin huawei_appgallery\n"
        "  # Then add huawei lanes to your Fastfile"
    )


def _check_env(store: str) -> str | None:
    """Validate required environment variables for a store. Return error or None."""
    missing = []
    if store == "google":
        if not GOOGLE_PLAY_JSON_KEY:
            missing.append("GOOGLE_PLAY_JSON_KEY")
    elif store == "apple":
        if not APPLE_API_KEY_ID:
            missing.append("APPLE_API_KEY_ID")
        if not APPLE_API_ISSUER_ID:
            missing.append("APPLE_API_ISSUER_ID")
        if not APPLE_API_KEY_PATH:
            missing.append("APPLE_API_KEY_PATH")
    elif store == "huawei":
        if not HUAWEI_CLIENT_ID:
            missing.append("HUAWEI_CLIENT_ID")
        if not HUAWEI_CLIENT_SECRET:
            missing.append("HUAWEI_CLIENT_SECRET")
        if not HUAWEI_APP_ID:
            missing.append("HUAWEI_APP_ID")

    if missing:
        vars_str = ", ".join(missing)
        return f"Error: Missing environment variables: {vars_str}. Please configure them in your MCP server settings."
    return None


def _run_fastlane(args: list[str], cwd: str | None = None) -> dict:
    """
    Run a Fastlane command via subprocess.

    Returns dict with keys: success (bool), stdout (str), stderr (str), returncode (int).
    """
    cmd = ["fastlane"] + args
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            cwd=cwd,
            timeout=600,
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": "Error: Fastlane command timed out after 10 minutes.",
            "returncode": -1,
        }
    except FileNotFoundError:
        return {
            "success": False,
            "stdout": "",
            "stderr": "Error: Fastlane executable not found.",
            "returncode": -1,
        }


def _format_result(result: dict) -> str:
    """Format a Fastlane run result into a readable string."""
    if result["success"]:
        return result["stdout"] if result["stdout"] else "Command completed successfully."
    return f"Error (exit code {result['returncode']}):\n{result['stderr']}\n{result['stdout']}"


def _preflight(store: str, cwd: str | None = None) -> str | None:
    """Run all preflight checks. Returns error string or None."""
    err = _ensure_fastlane()
    if err:
        return err
    err = _check_env(store)
    if err:
        return err
    if cwd:
        err = _ensure_fastfile(cwd)
        if err:
            return err
    return None


# ---------------------------------------------------------------------------
# Pydantic input models
# ---------------------------------------------------------------------------


class CheckFastfileInput(BaseModel):
    """Input for checking Fastfile existence."""
    model_config = ConfigDict(str_strip_whitespace=True)
    project_dir: str = Field(..., description="Absolute path to the project directory")


class GooglePlayUploadInput(BaseModel):
    """Input for uploading APK/AAB to Google Play."""
    model_config = ConfigDict(str_strip_whitespace=True)
    file_path: str = Field(..., description="Absolute path to APK or AAB file")
    package_name: str = Field(..., description="Android package name (e.g. com.example.app)")
    track: str = Field(default="internal", description="Release track: internal, alpha, beta, or production")
    project_dir: str = Field(..., description="Absolute path to the project directory with Fastfile")


class GooglePlayMetadataInput(BaseModel):
    """Input for updating Google Play listing metadata."""
    model_config = ConfigDict(str_strip_whitespace=True)
    package_name: str = Field(..., description="Android package name")
    metadata_path: str = Field(..., description="Path to metadata directory (fastlane/metadata/android)")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class GooglePlayScreenshotsInput(BaseModel):
    """Input for uploading screenshots to Google Play."""
    model_config = ConfigDict(str_strip_whitespace=True)
    package_name: str = Field(..., description="Android package name")
    screenshots_path: str = Field(..., description="Path to screenshots directory")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class GooglePlayReleaseInput(BaseModel):
    """Input for managing Google Play release tracks."""
    model_config = ConfigDict(str_strip_whitespace=True)
    package_name: str = Field(..., description="Android package name")
    track: str = Field(..., description="Target track: internal, alpha, beta, or production")
    rollout_percentage: Optional[float] = Field(default=None, description="Rollout percentage (0.0 to 1.0) for staged rollouts", ge=0.0, le=1.0)
    version_code: Optional[str] = Field(default=None, description="Specific version code to promote")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class GooglePlayStatusInput(BaseModel):
    """Input for querying Google Play app status."""
    model_config = ConfigDict(str_strip_whitespace=True)
    package_name: str = Field(..., description="Android package name")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class GooglePlayReviewsInput(BaseModel):
    """Input for reading Google Play reviews."""
    model_config = ConfigDict(str_strip_whitespace=True)
    package_name: str = Field(..., description="Android package name")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class AppleUploadInput(BaseModel):
    """Input for uploading IPA to App Store."""
    model_config = ConfigDict(str_strip_whitespace=True)
    ipa_path: str = Field(..., description="Absolute path to IPA file")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class AppleMetadataInput(BaseModel):
    """Input for updating App Store listing metadata."""
    model_config = ConfigDict(str_strip_whitespace=True)
    metadata_path: str = Field(..., description="Path to metadata directory (fastlane/metadata)")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class AppleScreenshotsInput(BaseModel):
    """Input for uploading screenshots to App Store."""
    model_config = ConfigDict(str_strip_whitespace=True)
    screenshots_path: str = Field(..., description="Path to screenshots directory")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class AppleReleaseInput(BaseModel):
    """Input for managing App Store releases."""
    model_config = ConfigDict(str_strip_whitespace=True)
    action: str = Field(..., description="Release action: 'testflight' to upload to TestFlight, 'submit' to submit for review, 'release' to release approved build")
    build_number: Optional[str] = Field(default=None, description="Specific build number to act on")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class AppleStatusInput(BaseModel):
    """Input for querying App Store app status."""
    model_config = ConfigDict(str_strip_whitespace=True)
    app_id: Optional[str] = Field(default=None, description="App Store app ID (numeric)")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class AppleReviewsInput(BaseModel):
    """Input for reading App Store reviews."""
    model_config = ConfigDict(str_strip_whitespace=True)
    app_id: Optional[str] = Field(default=None, description="App Store app ID (numeric)")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class HuaweiUploadInput(BaseModel):
    """Input for uploading APK/AAB to Huawei AppGallery."""
    model_config = ConfigDict(str_strip_whitespace=True)
    file_path: str = Field(..., description="Absolute path to APK or AAB file")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class HuaweiMetadataInput(BaseModel):
    """Input for updating Huawei AppGallery listing metadata."""
    model_config = ConfigDict(str_strip_whitespace=True)
    metadata_path: str = Field(..., description="Path to metadata directory")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class HuaweiScreenshotsInput(BaseModel):
    """Input for uploading screenshots to Huawei AppGallery."""
    model_config = ConfigDict(str_strip_whitespace=True)
    screenshots_path: str = Field(..., description="Path to screenshots directory")
    project_dir: str = Field(..., description="Absolute path to the project directory")


class HuaweiReleaseInput(BaseModel):
    """Input for managing Huawei AppGallery releases."""
    model_config = ConfigDict(str_strip_whitespace=True)
    phase_percent: Optional[float] = Field(default=None, description="Phased release percentage (0.0 to 1.0)", ge=0.0, le=1.0)
    project_dir: str = Field(..., description="Absolute path to the project directory")


class HuaweiStatusInput(BaseModel):
    """Input for querying Huawei AppGallery app status."""
    model_config = ConfigDict(str_strip_whitespace=True)
    project_dir: str = Field(..., description="Absolute path to the project directory")


class HuaweiReviewsInput(BaseModel):
    """Input for reading Huawei AppGallery reviews."""
    model_config = ConfigDict(str_strip_whitespace=True)
    project_dir: str = Field(..., description="Absolute path to the project directory")


# ---------------------------------------------------------------------------
# Utility tools
# ---------------------------------------------------------------------------


@mcp.tool(
    name="check_fastlane",
    annotations={
        "title": "Check Fastlane Installation",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def check_fastlane() -> str:
    """Check if Fastlane is installed, its version, and installed plugins.

    Returns Fastlane version info and list of installed plugins,
    or installation instructions if Fastlane is not found.
    """
    err = _ensure_fastlane()
    if err:
        return err

    version_result = _run_fastlane(["--version"])
    plugins_result = _run_fastlane(["fastlane-plugin", "list"])

    lines = ["# Fastlane Status\n"]
    lines.append(f"**Version:**\n{version_result['stdout'].strip()}\n")

    if plugins_result["success"]:
        lines.append(f"**Installed Plugins:**\n{plugins_result['stdout'].strip()}")
    else:
        lines.append("**Plugins:** Could not retrieve plugin list.")

    return "\n".join(lines)


@mcp.tool(
    name="check_fastfile",
    annotations={
        "title": "Check Fastfile Existence",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False,
    },
)
def check_fastfile(params: CheckFastfileInput) -> str:
    """Check if a Fastfile exists in the given project directory.

    Returns Fastfile contents if found, or setup instructions if not.

    Args:
        params: Contains project_dir — absolute path to the project directory.
    """
    err = _ensure_fastfile(params.project_dir)
    if err:
        return err

    for loc in [
        os.path.join(params.project_dir, "fastlane", "Fastfile"),
        os.path.join(params.project_dir, "Fastfile"),
    ]:
        if os.path.isfile(loc):
            with open(loc) as f:
                content = f.read()
            return f"# Fastfile Found\n\n**Path:** {loc}\n\n```ruby\n{content}\n```"

    return "Error: Fastfile not found."


# ---------------------------------------------------------------------------
# Google Play tools
# ---------------------------------------------------------------------------


@mcp.tool(
    name="google_play_upload",
    annotations={
        "title": "Upload to Google Play",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
def google_play_upload(params: GooglePlayUploadInput) -> str:
    """Upload an APK or AAB file to Google Play Store.

    Uploads the binary to the specified release track using Fastlane supply.

    Args:
        params: Contains file_path, package_name, track, and project_dir.
    """
    err = _preflight("google", params.project_dir)
    if err:
        return err

    args = [
        "run", "supply",
        "--json_key", GOOGLE_PLAY_JSON_KEY,
        "--package_name", params.package_name,
        "--track", params.track,
    ]
    if params.file_path.endswith(".aab"):
        args += ["--aab", params.file_path]
    else:
        args += ["--apk", params.file_path]

    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="google_play_update_metadata",
    annotations={
        "title": "Update Google Play Metadata",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def google_play_update_metadata(params: GooglePlayMetadataInput) -> str:
    """Update Google Play Store listing metadata (title, description, etc.).

    Reads metadata from the specified directory and uploads it via Fastlane supply.

    Args:
        params: Contains package_name, metadata_path, and project_dir.
    """
    err = _preflight("google", params.project_dir)
    if err:
        return err

    args = [
        "run", "supply",
        "--json_key", GOOGLE_PLAY_JSON_KEY,
        "--package_name", params.package_name,
        "--metadata_path", params.metadata_path,
        "--skip_upload_apk", "true",
        "--skip_upload_aab", "true",
        "--skip_upload_images", "true",
        "--skip_upload_screenshots", "true",
    ]
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="google_play_upload_screenshots",
    annotations={
        "title": "Upload Google Play Screenshots",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def google_play_upload_screenshots(params: GooglePlayScreenshotsInput) -> str:
    """Upload screenshots to Google Play Store listing.

    Args:
        params: Contains package_name, screenshots_path, and project_dir.
    """
    err = _preflight("google", params.project_dir)
    if err:
        return err

    args = [
        "run", "supply",
        "--json_key", GOOGLE_PLAY_JSON_KEY,
        "--package_name", params.package_name,
        "--screenshots_path", params.screenshots_path,
        "--skip_upload_apk", "true",
        "--skip_upload_aab", "true",
        "--skip_upload_metadata", "true",
    ]
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="google_play_manage_release",
    annotations={
        "title": "Manage Google Play Release",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
def google_play_manage_release(params: GooglePlayReleaseInput) -> str:
    """Manage Google Play release tracks (promote, rollout, halt).

    Supports staged rollouts with percentage and track promotion.

    Args:
        params: Contains package_name, track, rollout_percentage, version_code, and project_dir.
    """
    err = _preflight("google", params.project_dir)
    if err:
        return err

    args = [
        "run", "supply",
        "--json_key", GOOGLE_PLAY_JSON_KEY,
        "--package_name", params.package_name,
        "--track", params.track,
        "--skip_upload_apk", "true",
        "--skip_upload_aab", "true",
        "--skip_upload_metadata", "true",
        "--skip_upload_images", "true",
        "--skip_upload_screenshots", "true",
    ]
    if params.rollout_percentage is not None:
        args += ["--rollout", str(params.rollout_percentage)]
    if params.version_code:
        args += ["--version_code", params.version_code]

    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="google_play_app_status",
    annotations={
        "title": "Google Play App Status",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def google_play_app_status(params: GooglePlayStatusInput) -> str:
    """Query current app status and track information on Google Play.

    Returns version codes and release status for all tracks.

    Args:
        params: Contains package_name and project_dir.
    """
    err = _preflight("google", params.project_dir)
    if err:
        return err

    args = [
        "run", "supply",
        "--json_key", GOOGLE_PLAY_JSON_KEY,
        "--package_name", params.package_name,
        "--track", "production",
        "--skip_upload_apk", "true",
        "--skip_upload_aab", "true",
        "--skip_upload_metadata", "true",
        "--skip_upload_images", "true",
        "--skip_upload_screenshots", "true",
        "--validate_only", "true",
    ]
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="google_play_reviews",
    annotations={
        "title": "Read Google Play Reviews",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def google_play_reviews(params: GooglePlayReviewsInput) -> str:
    """Read recent reviews and ratings from Google Play.

    Args:
        params: Contains package_name and project_dir.
    """
    err = _preflight("google", params.project_dir)
    if err:
        return err

    args = [
        "run", "supply",
        "--json_key", GOOGLE_PLAY_JSON_KEY,
        "--package_name", params.package_name,
    ]
    # TODO: Fastlane supply doesn't natively support review fetching.
    # This uses the Google Play Developer API via a custom action.
    # For now, we attempt to fetch via supply's built-in capabilities.
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


# ---------------------------------------------------------------------------
# Apple App Store tools
# ---------------------------------------------------------------------------


def _apple_auth_args() -> list[str]:
    """Return common Apple API authentication arguments."""
    return [
        "--api_key_path", APPLE_API_KEY_PATH,
        "--api_issuer", APPLE_API_ISSUER_ID,
        "--api_key", APPLE_API_KEY_ID,
    ]


@mcp.tool(
    name="apple_store_upload",
    annotations={
        "title": "Upload to App Store",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
def apple_store_upload(params: AppleUploadInput) -> str:
    """Upload an IPA file to App Store Connect via Fastlane deliver.

    Args:
        params: Contains ipa_path and project_dir.
    """
    err = _preflight("apple", params.project_dir)
    if err:
        return err

    args = ["run", "deliver", "--ipa", params.ipa_path, "--skip_metadata", "true", "--skip_screenshots", "true"] + _apple_auth_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="apple_store_update_metadata",
    annotations={
        "title": "Update App Store Metadata",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def apple_store_update_metadata(params: AppleMetadataInput) -> str:
    """Update App Store listing metadata (title, description, keywords, etc.).

    Reads metadata from the specified directory and uploads it via Fastlane deliver.

    Args:
        params: Contains metadata_path and project_dir.
    """
    err = _preflight("apple", params.project_dir)
    if err:
        return err

    args = [
        "run", "deliver",
        "--metadata_path", params.metadata_path,
        "--skip_binary_upload", "true",
        "--skip_screenshots", "true",
    ] + _apple_auth_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="apple_store_upload_screenshots",
    annotations={
        "title": "Upload App Store Screenshots",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def apple_store_upload_screenshots(params: AppleScreenshotsInput) -> str:
    """Upload screenshots to App Store listing.

    Args:
        params: Contains screenshots_path and project_dir.
    """
    err = _preflight("apple", params.project_dir)
    if err:
        return err

    args = [
        "run", "deliver",
        "--screenshots_path", params.screenshots_path,
        "--skip_binary_upload", "true",
        "--skip_metadata", "true",
    ] + _apple_auth_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="apple_store_manage_release",
    annotations={
        "title": "Manage App Store Release",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
def apple_store_manage_release(params: AppleReleaseInput) -> str:
    """Manage App Store releases: upload to TestFlight, submit for review, or release.

    Args:
        params: Contains action ('testflight', 'submit', 'release'), optional build_number, and project_dir.
    """
    err = _preflight("apple", params.project_dir)
    if err:
        return err

    if params.action == "testflight":
        args = ["run", "pilot", "upload"] + _apple_auth_args()
        if params.build_number:
            args += ["--build_number", params.build_number]
    elif params.action == "submit":
        args = ["run", "deliver", "--submit_for_review", "true", "--skip_binary_upload", "true", "--skip_metadata", "true", "--skip_screenshots", "true"] + _apple_auth_args()
    elif params.action == "release":
        args = ["run", "deliver", "--automatic_release", "true", "--skip_binary_upload", "true"] + _apple_auth_args()
    else:
        return f"Error: Unknown action '{params.action}'. Use 'testflight', 'submit', or 'release'."

    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="apple_store_app_status",
    annotations={
        "title": "App Store App Status",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def apple_store_app_status(params: AppleStatusInput) -> str:
    """Query current app status on App Store Connect.

    Returns build info, review status, and version details.

    Args:
        params: Contains optional app_id and project_dir.
    """
    err = _preflight("apple", params.project_dir)
    if err:
        return err

    args = ["run", "deliver", "--skip_binary_upload", "true", "--skip_metadata", "true", "--skip_screenshots", "true", "--precheck_include_in_app_purchases", "false"] + _apple_auth_args()
    if params.app_id:
        args += ["--app_identifier", params.app_id]

    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="apple_store_reviews",
    annotations={
        "title": "Read App Store Reviews",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def apple_store_reviews(params: AppleReviewsInput) -> str:
    """Read recent reviews and ratings from App Store.

    Args:
        params: Contains optional app_id and project_dir.
    """
    err = _preflight("apple", params.project_dir)
    if err:
        return err

    # TODO: Fastlane doesn't have a built-in review fetching action.
    # Consider using spaceship or App Store Connect API directly.
    args = ["run", "deliver", "--skip_binary_upload", "true"] + _apple_auth_args()
    if params.app_id:
        args += ["--app_identifier", params.app_id]

    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


# ---------------------------------------------------------------------------
# Huawei AppGallery tools
# ---------------------------------------------------------------------------


def _huawei_common_args() -> list[str]:
    """Return common Huawei AppGallery arguments."""
    return [
        "--client_id", HUAWEI_CLIENT_ID,
        "--client_secret", HUAWEI_CLIENT_SECRET,
        "--app_id", HUAWEI_APP_ID,
    ]


@mcp.tool(
    name="huawei_upload",
    annotations={
        "title": "Upload to Huawei AppGallery",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
def huawei_upload(params: HuaweiUploadInput) -> str:
    """Upload an APK or AAB file to Huawei AppGallery.

    Requires fastlane-plugin-huawei_appgallery to be installed.

    Args:
        params: Contains file_path and project_dir.
    """
    err = _preflight("huawei", params.project_dir)
    if err:
        return err

    args = [
        "run", "huawei_appgallery_connect",
        "--apk_path", params.file_path,
        "--is_aab", str(params.file_path.endswith(".aab")).lower(),
    ] + _huawei_common_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="huawei_update_metadata",
    annotations={
        "title": "Update Huawei AppGallery Metadata",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def huawei_update_metadata(params: HuaweiMetadataInput) -> str:
    """Update Huawei AppGallery listing metadata.

    Args:
        params: Contains metadata_path and project_dir.
    """
    err = _preflight("huawei", params.project_dir)
    if err:
        return err

    args = [
        "run", "huawei_appgallery_connect",
        "--metadata_path", params.metadata_path,
        "--skip_upload_apk", "true",
    ] + _huawei_common_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="huawei_upload_screenshots",
    annotations={
        "title": "Upload Huawei AppGallery Screenshots",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def huawei_upload_screenshots(params: HuaweiScreenshotsInput) -> str:
    """Upload screenshots to Huawei AppGallery listing.

    Args:
        params: Contains screenshots_path and project_dir.
    """
    err = _preflight("huawei", params.project_dir)
    if err:
        return err

    args = [
        "run", "huawei_appgallery_connect",
        "--screenshots_path", params.screenshots_path,
        "--skip_upload_apk", "true",
        "--skip_upload_metadata", "true",
    ] + _huawei_common_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="huawei_manage_release",
    annotations={
        "title": "Manage Huawei AppGallery Release",
        "readOnlyHint": False,
        "destructiveHint": False,
        "idempotentHint": False,
        "openWorldHint": True,
    },
)
def huawei_manage_release(params: HuaweiReleaseInput) -> str:
    """Manage Huawei AppGallery release and phased rollout.

    Args:
        params: Contains optional phase_percent and project_dir.
    """
    err = _preflight("huawei", params.project_dir)
    if err:
        return err

    args = [
        "run", "huawei_appgallery_connect",
        "--submit_for_review", "true",
    ] + _huawei_common_args()

    if params.phase_percent is not None:
        args += ["--phase_wise_release", "true", "--phase_release_percent", str(int(params.phase_percent * 100))]

    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="huawei_app_status",
    annotations={
        "title": "Huawei AppGallery App Status",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def huawei_app_status(params: HuaweiStatusInput) -> str:
    """Query current app status on Huawei AppGallery.

    Args:
        params: Contains project_dir.
    """
    err = _preflight("huawei", params.project_dir)
    if err:
        return err

    args = [
        "run", "huawei_appgallery_connect_get_app_info",
    ] + _huawei_common_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


@mcp.tool(
    name="huawei_reviews",
    annotations={
        "title": "Read Huawei AppGallery Reviews",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    },
)
def huawei_reviews(params: HuaweiReviewsInput) -> str:
    """Read recent reviews from Huawei AppGallery.

    Args:
        params: Contains project_dir.
    """
    err = _preflight("huawei", params.project_dir)
    if err:
        return err

    # TODO: huawei_appgallery plugin doesn't natively support review fetching.
    # Consider using Huawei Connect API directly for reviews.
    args = [
        "run", "huawei_appgallery_connect_get_reviews",
    ] + _huawei_common_args()
    result = _run_fastlane(args, cwd=params.project_dir)
    return _format_result(result)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    mcp.run()
