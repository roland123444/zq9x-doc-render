#!/bin/bash
# delivery-loop-18.sh — delivery retry loop for the 18 quota-blocked documentary shorts.
# 51/51 shorts built and verified; 33 in goal files; 18 blocked by EDQUOT.
# Downloads artifacts ONE AT A TIME (gh run download, curl fallback via artifacts API),
# verifies md5+size at staging, after copy, and after a 60s re-check; removes partials.
# Durable copy of this script + item table: roland123444/zq9x-doc-render, projects/delivery-loop/
set -u
GOAL="$HOME/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts"
FINAL_DIR="$HOME/workspace/long-form-videos/doc-shorts/boudica-s1/final"
REPO="roland123444/zq9x-doc-render"
STAGE="/tmp/dl-stage-18"
LOG="/tmp/delivery-loop-18.log"
MAX_ATTEMPTS=16
SLEEP_BETWEEN=1800

log(){ echo "[$(date -u '+%Y-%m-%d %H:%M:%S UTC')] $*" | tee -a "$LOG"; }

ITEMS='great-pyramid|great-pyramid-short.mp4|5020514|187a41483b10889bdf4e030335940762|shorts-great-pyramid-final|47719705109
hatton-garden|hatton-garden-short.mp4|7690488|74496ab32b39804d0783953e00f8cef5|shorts-hatton-garden-final|47720500306
boudica|boudica-short.mp4|5705813|656167b85c2b7083566e647574e9dc6a|shorts-boudica-final|47717999876
mike-tyson|mike-tyson-short.mp4|4790729|4f14a68e6f4af150bc860641fc84d9c8|shorts-mike-tyson-final|47750525224
charles-ponzi|charles-ponzi-short.mp4|5287873|e8f22391398874de8d07a82c36a8d147|shorts-charles-ponzi-final|47750761014
caligula|caligula-short.mp4|4418596|364f9226cb8533b53902e233d76cf7fb|shorts-caligula-final|47752073854
michael-jordan|michael-jordan-short.mp4|5069164|4ab47d4645c60ab27d169a66819d0383|shorts-michael-jordan-final|47750863744
menendez-brothers|menendez-brothers-short.mp4|4720299|7848bd410704f24f093368d98781d211|shorts-menendez-brothers-final|47751844109
nero|nero-short.mp4|4919432|ee007d4e3cf642d4e0443df2ad0fc4e1|shorts-nero-final|47956914649
tiger-woods|tiger-woods-short.mp4|4523165|3996cfb0b4e6c4daabee49ccc4671076|shorts-tiger-woods-final|47972515363
onecoin|onecoin-short.mp4|6183497|5be0ad99cbaee72e5f683fbd2177cfda|shorts-onecoin-final|47964325664
hatshepsut|hatshepsut-short.mp4|6142232|f89b8ec8fa366a1b3d6ad5230565d5a2|shorts-hatshepsut-final|47966678302
bernard-arnault|bernard-arnault-short.mp4|5176432|fa731358b0ffeec45d88fb8c56153af6|shorts-bernard-arnault-final|47957851628
carlton-cannes|carlton-cannes-short.mp4|4941856|179a5a1ffaaf10551e05487483d2ef1d|shorts-carlton-cannes-final|47992375902
ramesses|ramesses-short.mp4|5500658|97694ff0d8258658a4938001872ab78f|shorts-ramesses-final|47987402868
rupert-murdoch|rupert-murdoch-short.mp4|5649167|baee559ab7eee1d4397e03cafeddda0d|shorts-rupert-murdoch-final|47990155192
billion-heist|billion-heist-short.mp4|4161750|efa5fe0f0cf58f9d3b89003804d26f26|shorts-billion-heist-final|47986381499
machu-picchu|machu-picchu-short.mp4|6420596|5e8276e599fcee808ae5b3e52a9a61b9|shorts-machu-picchu-final|47986990399'

verify_file(){
  # verify_file path size md5 -> 0 if exact match
  local f="$1" sz="$2" md="$3"
  [ -f "$f" ] || return 1
  [ "$(stat -c%s "$f")" = "$sz" ] || return 1
  [ "$(md5sum "$f" | cut -d' ' -f1)" = "$md" ] || return 1
  return 0
}

download_artifact(){
  # download_artifact run artifact destdir -> 0 on success
  local run="$1" art="$2" dest="$3"
  mkdir -p "$dest"
  log "  downloading $art (run $run) via gh run download"
  if timeout 900 gh run download "$run" -R "$REPO" -n "$art" -D "$dest" >>"$LOG" 2>&1; then
    return 0
  fi
  log "  gh run download failed/timed out; trying curl fallback via artifacts API"
  local aid
  aid=$(gh api "repos/$REPO/actions/runs/$run/artifacts" --jq ".artifacts[] | select(.name==\"$art\") | .id" 2>>"$LOG" | head -1)
  if [ -z "$aid" ]; then log "  curl fallback: could not resolve artifact id for $art"; return 1; fi
  local token
  token=$(gh auth token 2>/dev/null)
  if curl -sSL --max-time 900 -H "Authorization: Bearer $token" -H "Accept: application/vnd.github+json" "https://api.github.com/repos/$REPO/actions/artifacts/$aid/zip" -o "$dest/$art.zip" >>"$LOG" 2>&1; then
    return 0
  fi
  return 1
}

process_item(){
  local slug="$1" target="$2" size="$3" md5="$4" art="$5" run="$6"
  if verify_file "$GOAL/$target" "$size" "$md5"; then
    log "  SKIP $slug already landed and verified"
    return 0
  fi
  log "  $slug: not landed; fetching $art"
  rm -rf "$STAGE"; mkdir -p "$STAGE"
  if ! download_artifact "$run" "$art" "$STAGE"; then
    log "  $slug: DOWNLOAD FAILED (both methods)"
    rm -rf "$STAGE"
    return 1
  fi
  if [ -f "$STAGE/$art.zip" ]; then
    if ! unzip -o -q "$STAGE/$art.zip" -d "$STAGE/unzipped" >>"$LOG" 2>&1; then
      log "  $slug: UNZIP FAILED"; rm -rf "$STAGE"; return 1
    fi
  else
    mkdir -p "$STAGE/unzipped"
    cp "$STAGE"/* "$STAGE/unzipped/" 2>/dev/null
  fi
  local src
  src=$(find "$STAGE/unzipped" -name '*.mp4' | head -1)
  if [ -z "$src" ]; then log "  $slug: no mp4 in artifact"; rm -rf "$STAGE"; return 1; fi
  if ! verify_file "$src" "$size" "$md5"; then
    log "  $slug: STAGED FILE FAILED md5/size check (got $(stat -c%s "$src" 2>/dev/null) B, md5 $(md5sum "$src" 2>/dev/null | cut -d' ' -f1))"; rm -rf "$STAGE"; return 1
  fi
  log "  $slug: staged file verified; copying to goal files"
  if ! cp "$src" "$GOAL/$target" 2>>"$LOG"; then
    log "  $slug: COPY FAILED (quota?)"
    rm -f "$GOAL/$target"
    rm -rf "$STAGE"
    return 1
  fi
  if ! verify_file "$GOAL/$target" "$size" "$md5"; then
    log "  $slug: POST-COPY CHECK FAILED; removing partial"
    rm -f "$GOAL/$target"
    rm -rf "$STAGE"
    return 1
  fi
  sleep 60
  if ! verify_file "$GOAL/$target" "$size" "$md5"; then
    log "  $slug: 60s RE-CHECK FAILED; removing"
    rm -f "$GOAL/$target"
    rm -rf "$STAGE"
    return 1
  fi
  log "  $slug: LANDED $target ($size B, md5 $md5)"
  # Boudica: replace final/ v2 with v3 once v3 is in goal files (copy via .tmp so v2 survives a failed copy)
  if [ "$slug" = "boudica" ]; then
    rm -f "$FINAL_DIR/.boudica-v3.tmp"
    if cp "$GOAL/$target" "$FINAL_DIR/.boudica-v3.tmp" 2>>"$LOG" && verify_file "$FINAL_DIR/.boudica-v3.tmp" "$size" "$md5" && mv "$FINAL_DIR/.boudica-v3.tmp" "$FINAL_DIR/boudica-short.mp4" && verify_file "$FINAL_DIR/boudica-short.mp4" "$size" "$md5"; then
      log "  boudica: final/ replaced with v3"
    else
      rm -f "$FINAL_DIR/.boudica-v3.tmp"
      log "  boudica: final/ replacement failed (quota?) — will retry next attempt"
    fi
  fi
  rm -rf "$STAGE"
  return 0
}

log "=== delivery-loop-18 started (PID $$), 18 files, $MAX_ATTEMPTS attempts x ${SLEEP_BETWEEN}s ==="
attempt=1
while [ "$attempt" -le "$MAX_ATTEMPTS" ]; do
  log "--- attempt $attempt/$MAX_ATTEMPTS ---"
  landed=0
  while IFS='|' read -r slug target size md5 art run <&3; do
    [ -z "$slug" ] && continue
    if process_item "$slug" "$target" "$size" "$md5" "$art" "$run" </dev/null; then
      verify_file "$GOAL/$target" "$size" "$md5" && landed=$((landed+1))
    fi
  done 3<<<"$ITEMS"
  log "--- attempt $attempt done: $landed/18 landed in goal files ---"
  if [ "$landed" -eq 18 ]; then
    log "=== ALL 18 LANDED — loop complete ==="
    exit 0
  fi
  if [ "$attempt" -lt "$MAX_ATTEMPTS" ]; then
    log "sleeping ${SLEEP_BETWEEN}s until attempt $((attempt+1))"
    sleep "$SLEEP_BETWEEN"
  fi
  attempt=$((attempt+1))
done
log "=== delivery-loop-18 exhausted $MAX_ATTEMPTS attempts ==="
exit 1
