#!/usr/bin/env bash
set -euo pipefail

CMS_URL="https://basil-cms.zaadcore.cloud"
CMS_EMAIL="editor@basilretail.com"
CMS_PASSWORD="KsQpUfbtHOHtFnEt3MaAu-ij-SSafbfr"

ACCESS=$(curl -sS -X POST "$CMS_URL/auth/login" -H "Content-Type: application/json" -d "{\"email\":\"$CMS_EMAIL\",\"password\":\"$CMS_PASSWORD\"}" | jq -r .data.access_token)
if [[ -z "$ACCESS" || "$ACCESS" == "null" ]]; then
  echo "Failed to authenticate to Directus" >&2
  exit 1
fi

api_get() { curl -sS -H "Authorization: Bearer $ACCESS" "$1"; }
api_post() { curl -sS -X POST -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" -d "$2" "$1"; }
api_patch() { curl -sS -X PATCH -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json" -d "$2" "$1"; }
api_delete() { curl -sS -X DELETE -H "Authorization: Bearer $ACCESS" "$1"; }

ensure_collection() {
  local name="$1"; local singleton="$2"; local note="$3"
  local resp schema
  resp=$(curl -sS -H "Authorization: Bearer $ACCESS" "$CMS_URL/collections/$name")
  schema=$(echo "$resp" | jq -r '.data.schema.name // empty' 2>/dev/null || true)

  if [[ -z "$schema" ]]; then
    if echo "$resp" | jq -e '.data.collection != null' >/dev/null 2>&1; then
      api_delete "$CMS_URL/collections/$name" >/dev/null || true
    fi
    api_post "$CMS_URL/collections" "{\"collection\":\"$name\",\"meta\":{\"singleton\":$singleton,\"note\":\"$note\"},\"schema\":{\"name\":\"$name\"}}" >/dev/null
  fi
}

ensure_field() {
  local collection="$1"; local field="$2"; local type="$3"; local schema_json="$4"
  local exists
  exists=$(api_get "$CMS_URL/fields/$collection" | jq -r --arg f "$field" '[.data[] | select(.field==$f)] | length')

  if [[ "$exists" == "0" ]]; then
    api_post "$CMS_URL/fields/$collection" "{\"field\":\"$field\",\"type\":\"$type\",\"schema\":$schema_json}" >/dev/null
  fi
}

ensure_collection "site_settings" true "Website global content"
ensure_collection "navigation_items" false "Header and footer links"
ensure_collection "pages" false "Website pages"

ensure_field "site_settings" "store_name" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "site_settings" "support_email" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "site_settings" "support_phone" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "site_settings" "hero_title" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "site_settings" "hero_copy" "text" '{"is_nullable":true}'
ensure_field "site_settings" "featured_collection_title" "string" '{"max_length":255,"is_nullable":true}'

ensure_field "navigation_items" "label" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "navigation_items" "url" "string" '{"max_length":500,"is_nullable":true}'
ensure_field "navigation_items" "location" "string" '{"max_length":100,"is_nullable":true}'
ensure_field "navigation_items" "sort_order" "integer" '{"is_nullable":true}'

ensure_field "pages" "title" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "pages" "slug" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "pages" "summary" "text" '{"is_nullable":true}'
ensure_field "pages" "hero_title" "string" '{"max_length":255,"is_nullable":true}'
ensure_field "pages" "hero_body" "text" '{"is_nullable":true}'
ensure_field "pages" "body" "text" '{"is_nullable":true}'
ensure_field "pages" "published" "boolean" '{"is_nullable":true,"default_value":true}'

SITE_ID=$(api_get "$CMS_URL/items/site_settings" | jq -r '.data.id // empty')
if [[ -z "$SITE_ID" || "$SITE_ID" == "null" ]]; then
  api_patch "$CMS_URL/items/site_settings" '{"store_name":"BIAS RETAIL","support_email":"contact@biasretail.com","support_phone":"+971 4 000 0000","hero_title":"Shaping the Future of|Experiential Retail","hero_copy":"From cutting-edge fashion and revolutionary beauty to world-class culinary experiences, we bring legendary concepts directly to you.","featured_collection_title":"The Portfolio"}' >/dev/null
fi

NAV_COUNT=$(api_get "$CMS_URL/items/navigation_items?limit=1" | jq -r '.data | length')
if [[ "$NAV_COUNT" == "0" ]]; then
  api_post "$CMS_URL/items/navigation_items" '{"label":"Home","url":"/","location":"header","sort_order":10}' >/dev/null
  api_post "$CMS_URL/items/navigation_items" '{"label":"Brands","url":"/brands","location":"header","sort_order":20}' >/dev/null
  api_post "$CMS_URL/items/navigation_items" '{"label":"Events","url":"/events","location":"header","sort_order":30}' >/dev/null
  api_post "$CMS_URL/items/navigation_items" '{"label":"Careers","url":"/careers","location":"header","sort_order":40}' >/dev/null
  api_post "$CMS_URL/items/navigation_items" '{"label":"Contact","url":"/contact","location":"header","sort_order":50}' >/dev/null
fi

PAGES_COUNT=$(api_get "$CMS_URL/items/pages?limit=1" | jq -r '.data | length')
if [[ "$PAGES_COUNT" == "0" ]]; then
  api_post "$CMS_URL/items/pages" '{"title":"Home","slug":"home","hero_title":"Shaping the Future of|Experiential Retail","hero_body":"From cutting-edge fashion and revolutionary beauty to world-class culinary experiences, we bring legendary concepts directly to you.","published":true}' >/dev/null
  api_post "$CMS_URL/items/pages" '{"title":"Brands","slug":"brands","hero_title":"Global|Curations","hero_body":"We manage a select portfolio of world-class brands, bridging global heritage and regional market dominance.","published":true}' >/dev/null
  api_post "$CMS_URL/items/pages" '{"title":"Contact","slug":"contact","hero_title":"Elevating|Retail Engagement","hero_body":"Connect with our team for brand partnership or operations inquiries.","published":true}' >/dev/null
  api_post "$CMS_URL/items/pages" '{"title":"Careers","slug":"careers","hero_title":"Powering|Retail Excellence","hero_body":"Join a dynamic retail franchise organization committed to growth and innovation.","published":true}' >/dev/null
  api_post "$CMS_URL/items/pages" '{"title":"Events","slug":"events","hero_title":"Curating|Premium Experiences","hero_body":"Explore our curated calendar of activations and seasonal previews.","published":true}' >/dev/null
fi

cd /opt/biasretail
if grep -q "^DIRECTUS_URL=" .env; then sed -i "s|^DIRECTUS_URL=.*|DIRECTUS_URL=$CMS_URL|" .env; else printf "\nDIRECTUS_URL=$CMS_URL\n" >> .env; fi
if grep -q "^DIRECTUS_EMAIL=" .env; then sed -i "s|^DIRECTUS_EMAIL=.*|DIRECTUS_EMAIL=$CMS_EMAIL|" .env; else printf "DIRECTUS_EMAIL=$CMS_EMAIL\n" >> .env; fi
if grep -q "^DIRECTUS_PASSWORD=" .env; then sed -i "s|^DIRECTUS_PASSWORD=.*|DIRECTUS_PASSWORD=$CMS_PASSWORD|" .env; else printf "DIRECTUS_PASSWORD=$CMS_PASSWORD\n" >> .env; fi
if grep -q "^DIRECTUS_TOKEN=" .env; then sed -i "s|^DIRECTUS_TOKEN=.*|DIRECTUS_TOKEN=|" .env; else printf "DIRECTUS_TOKEN=\n" >> .env; fi

docker compose -f docker-compose.hostinger.yml --env-file .env up -d --build >/dev/null

echo "Collections:"
api_get "$CMS_URL/collections/site_settings" | jq -r '.data.collection + " schema=" + (.data.schema.name // "null")'
api_get "$CMS_URL/collections/navigation_items" | jq -r '.data.collection + " schema=" + (.data.schema.name // "null")'
api_get "$CMS_URL/collections/pages" | jq -r '.data.collection + " schema=" + (.data.schema.name // "null")'

echo "Sample content:"
api_get "$CMS_URL/items/site_settings" | jq -c '.data'
api_get "$CMS_URL/items/navigation_items?limit=3&sort=sort_order" | jq -c '.data'
