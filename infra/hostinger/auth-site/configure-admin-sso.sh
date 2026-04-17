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

require_command curl
require_command jq

AUTHENTIK_URL="${AUTHENTIK_URL:-https://auth.zaadcore.cloud}"
AUTHENTIK_TOKEN="${AUTHENTIK_TOKEN:-${AUTHENTIK_BOOTSTRAP_TOKEN:-}}"

ADMIN_PROVIDER_NAME="${ADMIN_PROVIDER_NAME:-Zaadcore Admin Proxy}"
ADMIN_APP_NAME="${ADMIN_APP_NAME:-Zaadcore Admin}"
ADMIN_APP_SLUG="${ADMIN_APP_SLUG:-zaadcore-admin}"
ADMIN_EXTERNAL_HOST="${ADMIN_EXTERNAL_HOST:-https://admin.zaadcore.cloud}"
ADMIN_APP_GROUP="${ADMIN_APP_GROUP:-zaadcore.cloud}"
ADMIN_APP_DESCRIPTION="${ADMIN_APP_DESCRIPTION:-Internal control room for Zaadcore}"
ADMIN_APP_PUBLISHER="${ADMIN_APP_PUBLISHER:-Zaadcore}"

AUTHENTICATION_FLOW_SLUG="${AUTHENTICATION_FLOW_SLUG:-default-authentication-flow}"
AUTHORIZATION_FLOW_SLUG="${AUTHORIZATION_FLOW_SLUG:-default-provider-authorization-implicit-consent}"
INVALIDATION_FLOW_SLUG="${INVALIDATION_FLOW_SLUG:-default-provider-invalidation-flow}"
EMBEDDED_OUTPOST_MANAGED_KEY="${EMBEDDED_OUTPOST_MANAGED_KEY:-goauthentik.io/outposts/embedded}"

if [[ -z "$AUTHENTIK_TOKEN" ]]; then
    echo "Set AUTHENTIK_TOKEN or AUTHENTIK_BOOTSTRAP_TOKEN before running this script." >&2
    exit 1
fi

echo "Resolving Authentik flows..."
authentication_flow_id="$(resolve_flow_id "$AUTHENTICATION_FLOW_SLUG")"
authorization_flow_id="$(resolve_flow_id "$AUTHORIZATION_FLOW_SLUG")"
invalidation_flow_id="$(resolve_flow_id "$INVALIDATION_FLOW_SLUG")"

echo "Ensuring admin proxy provider exists..."
provider_lookup="$(api_get "/api/v3/providers/proxy/?external_host__iexact=$(urlencode "$ADMIN_EXTERNAL_HOST")")"
provider_id="$(printf '%s' "$provider_lookup" | jq -r '.results[0].pk // empty')"

provider_payload="$({
    jq -nc \
        --arg name "$ADMIN_PROVIDER_NAME" \
        --arg authentication_flow "$authentication_flow_id" \
        --arg authorization_flow "$authorization_flow_id" \
        --arg invalidation_flow "$invalidation_flow_id" \
        --arg external_host "$ADMIN_EXTERNAL_HOST" \
        '{
            name: $name,
            authentication_flow: $authentication_flow,
            authorization_flow: $authorization_flow,
            invalidation_flow: $invalidation_flow,
            external_host: $external_host,
            mode: "forward_single",
            intercept_header_auth: true
        }'
})"

if [[ -n "$provider_id" ]]; then
    provider_response="$(api_patch "/api/v3/providers/proxy/${provider_id}/" "$provider_payload")"
    provider_action="updated"
else
    provider_response="$(api_post "/api/v3/providers/proxy/" "$provider_payload")"
    provider_action="created"
fi

provider_id="$(printf '%s' "$provider_response" | jq -r '.pk')"

echo "Ensuring admin application exists..."
app_lookup="$(api_get "/api/v3/core/applications/?slug=$(urlencode "$ADMIN_APP_SLUG")")"
app_exists="$(printf '%s' "$app_lookup" | jq -r '.results[0].slug // empty')"

app_payload="$({
    jq -nc \
        --arg name "$ADMIN_APP_NAME" \
        --arg slug "$ADMIN_APP_SLUG" \
        --arg group "$ADMIN_APP_GROUP" \
        --arg meta_description "$ADMIN_APP_DESCRIPTION" \
        --arg meta_publisher "$ADMIN_APP_PUBLISHER" \
        --argjson provider "$provider_id" \
        '{
            name: $name,
            slug: $slug,
            provider: $provider,
            group: $group,
            meta_description: $meta_description,
            meta_publisher: $meta_publisher
        }'
})"

if [[ -n "$app_exists" ]]; then
    api_patch "/api/v3/core/applications/${ADMIN_APP_SLUG}/" "$app_payload" >/dev/null
    app_action="updated"
else
    api_post "/api/v3/core/applications/" "$app_payload" >/dev/null
    app_action="created"
fi

echo "Ensuring the embedded outpost serves the admin provider..."
outpost_lookup="$(api_get "/api/v3/outposts/instances/?managed__iexact=$(urlencode "$EMBEDDED_OUTPOST_MANAGED_KEY")")"
outpost_uuid="$(printf '%s' "$outpost_lookup" | jq -r '.results[0].pk // empty')"

if [[ -z "$outpost_uuid" ]]; then
    echo "Could not find the embedded outpost: $EMBEDDED_OUTPOST_MANAGED_KEY" >&2
    exit 1
fi

current_provider_ids="$(printf '%s' "$outpost_lookup" | jq -c '.results[0].providers // []')"

if printf '%s' "$current_provider_ids" | jq -e --argjson provider "$provider_id" 'index($provider) != null' >/dev/null; then
    outpost_action="already attached"
else
    updated_provider_ids="$({
        printf '%s' "$current_provider_ids" | jq -c --argjson provider "$provider_id" '. + [$provider] | unique'
    })"
    outpost_payload="$({
        jq -nc --argjson providers "$updated_provider_ids" '{providers: $providers}'
    })"
    api_patch "/api/v3/outposts/instances/${outpost_uuid}/" "$outpost_payload" >/dev/null
    outpost_action="attached"
fi

cat <<EOF
Admin SSO bootstrap complete.

- Provider: ${ADMIN_PROVIDER_NAME} (${provider_action}, id ${provider_id})
- Application: ${ADMIN_APP_SLUG} (${app_action})
- Embedded outpost: ${outpost_uuid} (${outpost_action})

Next step: enable the authenticated admin route in infra/hostinger/reverse-proxy/Caddyfile and reload the Caddy stack.
EOF