#!/bin/bash
# Static IP reputation check
# Usage: ./check_ip_reputation.sh ips.txt
# ips.txt: one IP per line
#
# Output: IP, country, ASN, blacklist hits, reputation score

set -e

if [ -z "$1" ]; then
  echo "Usage: $0 <ips.txt>"
  echo "  ips.txt should contain one IP per line"
  exit 1
fi

IPS_FILE="$1"
OUT="/tmp/ip_reputation_$(date +%s).csv"

echo "ip,country,asn,org,blacklists_hit,abuseipdb_score,recommendation" > "$OUT"

while IFS= read -r ip; do
  [ -z "$ip" ] && continue
  echo "checking $ip ..." >&2

  # ipinfo.io free tier - basic info
  info=$(curl -s "https://ipinfo.io/$ip/json")
  country=$(echo "$info" | grep -o '"country":"[^"]*"' | cut -d'"' -f4)
  org=$(echo "$info" | grep -o '"org":"[^"]*"' | cut -d'"' -f4)
  asn=$(echo "$org" | awk '{print $1}')

  # check Spamhaus DROP (free)
  spamhaus=$(dig +short "${ip}.zen.spamhaus.org" | wc -l | tr -d ' ')

  # check Barracuda
  barracuda=$(dig +short "${ip}.b.barracudacentral.org" | wc -l | tr -d ' ')

  blacklists=$((spamhaus + barracuda))

  # AbuseIPDB (free 1000 req/day, requires API key)
  # if [ -n "$ABUSEIPDB_KEY" ]; then
  #   score=$(curl -s -G https://api.abuseipdb.com/api/v2/check \
  #     -H "Key: $ABUSEIPDB_KEY" -H "Accept: application/json" \
  #     --data-urlencode "ipAddress=$ip" | grep -o '"abuseConfidenceScore":[0-9]*' | cut -d: -f2)
  # else
  score="n/a"
  # fi

  # recommendation
  if [ "$blacklists" -gt 0 ]; then
    rec="REJECT"
  else
    rec="OK"
  fi

  echo "$ip,$country,$asn,\"$org\",$blacklists,$score,$rec" >> "$OUT"
done < "$IPS_FILE"

echo ""
echo "=== Done. Report: $OUT ==="
cat "$OUT" | column -t -s,
echo ""
echo "Recommendations:"
echo "  REJECT = 在黑名单 → 不要用于矩阵"
echo "  OK     = 干净 → 可以用"
echo ""
echo "下一步：对 REJECT 的 IP 联系供应商更换；OK 的 IP 分配到 AdsPower profile"
