#!/usr/bin/env bash

set -euo pipefail

require_command() {
    if ! command -v "$1" >/dev/null 2>&1; then
        echo "Missing required command: $1" >&2
        exit 1
    fi
}

urlencode() {
    jq -rn --arg value "$1" '$value | @uri'
}

bool_json() {
    case "${1,,}" in
        1|true|yes|on) printf 'true\n' ;;
        0|false|no|off) printf 'false\n' ;;
        *)
            echo "Expected boolean value, got: $1" >&2
            exit 1
            ;;
    esac
}

api_request() {
    local method="$1"
    local path="$2"
    local payload="${3-}"
    local url="${AUTHENTIK_URL%/}${path}"
    local curl_args=(
        -fsS
        -X "$method"
        -H "Accept: application/json"
        -H "Authorization: Bearer $AUTHENTIK_TOKEN"
    )

    if [[ -n "$payload" ]]; then
        curl_args+=(
            -H "Content-Type: application/json"
            --data "$payload"
        )
    fi

    curl "${curl_args[@]}" "$url"
}

api_get() {
    api_request GET "$1"
}

api_post() {
    api_request POST "$1" "$2"
}

api_patch() {
    api_request PATCH "$1" "$2"
}

resolve_flow_id() {
    local flow_slug="$1"
    local flow_id

    flow_id="$({
        api_get "/api/v3/flows/instances/?slug=$(urlencode "$flow_slug")"
    } | jq -r '.results[0].pk // empty')"

    if [[ -z "$flow_id" ]]; then
        echo "Could not resolve flow slug: $flow_slug" >&2
        exit 1
    fi

    printf '%s\n' "$flow_id"
}

resolve_identification_stage() {
    local stage_name="$1"
    local stage_lookup

    stage_lookup="$(api_get "/api/v3/stages/identification/?search=$(urlencode "$stage_name")")"

    if ! printf '%s' "$stage_lookup" | jq -e --arg name "$stage_name" '.results[] | select(.name == $name)' >/dev/null; then
        echo "Could not resolve identification stage: $stage_name" >&2
        exit 1
    fi

    printf '%s\n' "$stage_lookup"
}

require_command curl
require_command jq

AUTHENTIK_URL="${AUTHENTIK_URL:-https://auth.zaadcore.cloud}"
AUTHENTIK_TOKEN="${AUTHENTIK_TOKEN:-${AUTHENTIK_BOOTSTRAP_TOKEN:-}}"

AUTHENTIK_GOOGLE_CLIENT_ID="${AUTHENTIK_GOOGLE_CLIENT_ID:-}"
AUTHENTIK_GOOGLE_CLIENT_SECRET="${AUTHENTIK_GOOGLE_CLIENT_SECRET:-}"

GOOGLE_SOURCE_NAME="${GOOGLE_SOURCE_NAME:-Google}"
GOOGLE_SOURCE_SLUG="${GOOGLE_SOURCE_SLUG:-google}"
GOOGLE_SOURCE_PROMOTED="${GOOGLE_SOURCE_PROMOTED:-true}"
GOOGLE_SOURCE_SHOW_LABELS="${GOOGLE_SOURCE_SHOW_LABELS:-true}"
GOOGLE_SOURCE_ADDITIONAL_SCOPES="${GOOGLE_SOURCE_ADDITIONAL_SCOPES:-}"
GOOGLE_IDENTIFICATION_STAGE_NAME="${GOOGLE_IDENTIFICATION_STAGE_NAME:-default-authentication-identification}"
GOOGLE_AUTHENTICATION_FLOW_SLUG="${GOOGLE_AUTHENTICATION_FLOW_SLUG:-default-source-authentication}"
GOOGLE_ENROLLMENT_FLOW_SLUG="${GOOGLE_ENROLLMENT_FLOW_SLUG:-default-source-enrollment}"

if [[ -z "$AUTHENTIK_TOKEN" ]]; then
    echo "Set AUTHENTIK_TOKEN or AUTHENTIK_BOOTSTRAP_TOKEN before running this script." >&2
    exit 1
fi

if [[ -z "$AUTHENTIK_GOOGLE_CLIENT_ID" || -z "$AUTHENTIK_GOOGLE_CLIENT_SECRET" ]]; then
    echo "Set AUTHENTIK_GOOGLE_CLIENT_ID and AUTHENTIK_GOOGLE_CLIENT_SECRET before running this script." >&2
    exit 1
fi

echo "Resolving source flows..."
authentication_flow_id="$(resolve_flow_id "$GOOGLE_AUTHENTICATION_FLOW_SLUG")"
enrollment_flow_id="$(resolve_flow_id "$GOOGLE_ENROLLMENT_FLOW_SLUG")"

echo "Ensuring Google OAuth source exists..."
source_lookup="$(api_get "/api/v3/sources/oauth/?search=$(urlencode "$GOOGLE_SOURCE_SLUG")")"
source_exists="$(printf '%s' "$source_lookup" | jq -r --arg slug "$GOOGLE_SOURCE_SLUG" '.results[] | select(.slug == $slug) | .slug' | head -n 1)"

source_payload="$({
    jq -nc \
        --arg name "$GOOGLE_SOURCE_NAME" \
        --arg slug "$GOOGLE_SOURCE_SLUG" \
        --arg authentication_flow "$authentication_flow_id" \
        --arg enrollment_flow "$enrollment_flow_id" \
        --arg consumer_key "$AUTHENTIK_GOOGLE_CLIENT_ID" \
        --arg consumer_secret "$AUTHENTIK_GOOGLE_CLIENT_SECRET" \
        --arg provider_type "google" \
        --arg additional_scopes "$GOOGLE_SOURCE_ADDITIONAL_SCOPES" \
        --argjson enabled true \
        --argjson promoted "$(bool_json "$GOOGLE_SOURCE_PROMOTED")" \
        '{
            name: $name,
            slug: $slug,
            enabled: $enabled,
            promoted: $promoted,
            authentication_flow: $authentication_flow,
            enrollment_flow: $enrollment_flow,
            provider_type: $provider_type,
            consumer_key: $consumer_key,
            consumer_secret: $consumer_secret,
            additional_scopes: $additional_scopes
        }'
})"

if [[ -n "$source_exists" ]]; then
    source_response="$(api_patch "/api/v3/sources/oauth/${GOOGLE_SOURCE_SLUG}/" "$source_payload")"
    source_action="updated"
else
    source_response="$(api_post "/api/v3/sources/oauth/" "$source_payload")"
    source_action="created"
fi

source_pk="$(printf '%s' "$source_response" | jq -r '.pk')"

echo "Attaching Google source to the default identification stage..."
stage_lookup="$(resolve_identification_stage "$GOOGLE_IDENTIFICATION_STAGE_NAME")"
stage_pk="$(printf '%s' "$stage_lookup" | jq -r --arg name "$GOOGLE_IDENTIFICATION_STAGE_NAME" '.results[] | select(.name == $name) | .pk' | head -n 1)"
current_sources="$(printf '%s' "$stage_lookup" | jq -c --arg name "$GOOGLE_IDENTIFICATION_STAGE_NAME" '.results[] | select(.name == $name) | (.sources // [])' | head -n 1)"
updated_sources="$({
    printf '%s' "$current_sources" | jq -c --arg source "$source_pk" '. + [$source] | unique'
})"
stage_payload="$({
    jq -nc \
        --argjson sources "$updated_sources" \
        --argjson show_source_labels "$(bool_json "$GOOGLE_SOURCE_SHOW_LABELS")" \
        '{
            sources: $sources,
            show_source_labels: $show_source_labels
        }'
})"

api_patch "/api/v3/stages/identification/${stage_pk}/" "$stage_payload" >/dev/null

cat <<EOF
Google SSO bootstrap complete.

- Source: ${GOOGLE_SOURCE_NAME} (${source_action}, slug ${GOOGLE_SOURCE_SLUG}, pk ${source_pk})
- Identification stage: ${GOOGLE_IDENTIFICATION_STAGE_NAME} (updated)
- Google callback URL: ${AUTHENTIK_URL%/}/source/oauth/callback/${GOOGLE_SOURCE_SLUG}/

Next step: open ${AUTHENTIK_URL%/}/if/flow/default-authentication-flow/ and confirm the Google login button appears.
EOF
