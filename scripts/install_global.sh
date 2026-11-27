#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SRC_SKILLS="${PROJECT_ROOT}/.agents/skills"
DST_SKILLS="${HOME}/.gemini/config/skills"

mkdir -p "${DST_SKILLS}"

for skill_dir in "${SRC_SKILLS}"/*; do
  if [ -d "${skill_dir}" ]; then
    skill_name="$(basename "${skill_dir}")"
    ln -sfn "${skill_dir}" "${DST_SKILLS}/${skill_name}"
    echo "Linked ${skill_name} -> ${DST_SKILLS}/${skill_name}"
  fi
done

echo "Done! All kids-english-animation-skills are now installed globally."
