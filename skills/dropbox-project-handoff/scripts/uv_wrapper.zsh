#!/bin/zsh
# Dropbox-safe uv shim: keeps Python virtual environments outside ~/Dropbox
# without cross-project collisions.
# Documentation: references/uv-wrapper.md in the dropbox-project-handoff skill

set -o pipefail

# ~/.local/shims/uv -> ~/.local/bin/uv, found from this file so that it also works when HOME is changed.
real_uv="${0:A:h:h}/bin/uv"

if [[ -z "${UV_PROJECT_ENVIRONMENT:-}" ]]; then
  target_dir="${PWD:A}"

  # Respect uv --project / --directory / -C when pointing to a Python project
  i=1
  argc=$#
  seen_subcommand=0
  while (( i <= argc )); do
    arg="${argv[i]}"
    case "$arg" in
      --)
        break
        ;;
      --project|--directory)
        if (( i < argc )); then
          cand="${argv[i+1]}"
          if [[ -f "$cand" && "${cand:t}" == "pyproject.toml" ]]; then
            target_dir="${cand:A:h}"
          elif [[ -d "$cand" && -f "${cand}/pyproject.toml" ]]; then
            target_dir="${cand:A}"
          fi
          (( i += 2 ))
          continue
        fi
        ;;
      -C)
        if (( seen_subcommand == 0 && i < argc )); then
          cand="${argv[i+1]}"
          if [[ -d "$cand" ]]; then
            target_dir="${cand:A}"
          fi
          (( i += 2 ))
          continue
        fi
        ;;
      --project=*|--directory=*)
        cand="${arg#*=}"
        if [[ -f "$cand" && "${cand:t}" == "pyproject.toml" ]]; then
          target_dir="${cand:A:h}"
        elif [[ -d "$cand" && -f "${cand}/pyproject.toml" ]]; then
          target_dir="${cand:A}"
        fi
        ;;
      -*)
        ;;
      *)
        seen_subcommand=1
        ;;
    esac
    (( i += 1 ))
  done

  dropbox_root="${HOME:A}/Dropbox"
  if [[ "$target_dir" == "${dropbox_root}" || "$target_dir" == "${dropbox_root}/"* ]]; then
    search_dir="$target_dir"
    project_root=""
    while [[ "$search_dir" == "${dropbox_root}/"* ]]; do
      if [[ -f "${search_dir}/pyproject.toml" ]]; then
        project_root="$search_dir"
        break
      fi
      search_dir="${search_dir:h}"
    done

    if [[ -n "$project_root" ]]; then
      if [[ -f "${project_root}/.uv-venv" ]]; then
        custom_path=""
        while IFS= read -r line || [[ -n "$line" ]]; do
          line="${line#"${line%%[![:space:]]*}"}"
          line="${line%"${line##*[![:space:]]}"}"
          if [[ -n "$line" && "$line" != \#* ]]; then
            custom_path="$line"
            break
          fi
        done < "${project_root}/.uv-venv"
        if [[ -n "$custom_path" ]]; then
          custom_path="${custom_path/#\~/$HOME}"
          custom_path="${custom_path//\$HOME/$HOME}"
          export UV_PROJECT_ENVIRONMENT="$custom_path"
        fi
      elif [[ ! -e "${project_root}/.venv" ]]; then
        # Find the outermost project above this one. A uv workspace shares the environment of
        # its root; any other nested project gets a sibling environment, never one inside another.
        outer_root="$project_root"
        search_dir="${project_root:h}"
        while [[ "$search_dir" == "${dropbox_root}/"* ]]; do
          if [[ -f "${search_dir}/pyproject.toml" ]]; then
            outer_root="$search_dir"
            if grep -q '^\[tool\.uv\.workspace\]' "${search_dir}/pyproject.toml"; then
              project_root="$search_dir"
            fi
          fi
          search_dir="${search_dir:h}"
        done

        # ~/Dropbox/work/project/<key> maps to <key>; anything else keeps its path under dropbox/.
        if [[ "$outer_root" == "${dropbox_root}/work/project/"* ]]; then
          project_key="${outer_root#${dropbox_root}/work/project/}"
        else
          project_key="dropbox/${outer_root#${dropbox_root}/}"
        fi
        if [[ "$project_root" != "$outer_root" ]]; then
          nested_path="${project_root#${outer_root}/}"
          project_key="${project_key}-${nested_path//\//-}"
        fi

        build_dir="${HOME}/Development/build/${project_key}"
        export UV_PROJECT_ENVIRONMENT="${HOME}/Development/venvs/${project_key}"
        export RUFF_CACHE_DIR="${RUFF_CACHE_DIR:-${build_dir}/ruff}"
        export PYTHONPYCACHEPREFIX="${PYTHONPYCACHEPREFIX:-${build_dir}/pycache}"
        export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-${build_dir}/cargo}"
        if [[ "${PYTEST_ADDOPTS:-}" != *cache_dir=* ]]; then
          export PYTEST_ADDOPTS="${PYTEST_ADDOPTS:+${PYTEST_ADDOPTS} }-o 'cache_dir=${build_dir}/pytest'"
        fi
      fi
    fi
  fi
fi

exec "$real_uv" "$@"
