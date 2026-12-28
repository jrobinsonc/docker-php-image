#!/usr/bin/env bash
# Smoke test for one base image.
# Usage: test/smoke-test.sh <image>, e.g. test/smoke-test.sh jrobinsonc/php:8.5-fpm-alpine
# What to check is worked out from the tag: <version>-<variant>[-alpine].
set -euo pipefail

usage() {
  echo "Usage: $0 <name>:<version>-<apache|fpm|cli>[-alpine]" >&2
  exit 2
}

[ $# -eq 1 ] || usage
image=$1
[[ ${image##*:} =~ ^([0-9]+\.[0-9]+)-(apache|fpm|cli)(-alpine)?$ ]] || usage
version=${BASH_REMATCH[1]}
variant=${BASH_REMATCH[2]}

container="smoke-test-$$-$RANDOM"
trap 'docker rm --force --volumes "$container" >/dev/null 2>&1 || true' EXIT
trap 'exit 130' INT TERM

fail() {
  echo "FAIL $image: $1" >&2
  exit 1
}

inside() {
  docker exec "$container" "$@"
}

# The apache variant runs its own command so that the real server is tested.
command=()
[ "$variant" = apache ] || command=(sleep 3600)
docker run --detach --name "$container" "$image" ${command[@]+"${command[@]}"} >/dev/null \
  || fail "container does not start"

actual=$(inside php -r 'echo PHP_MAJOR_VERSION, ".", PHP_MINOR_VERSION;') || fail "php does not run"
[ "$actual" = "$version" ] || fail "PHP version is $actual, the tag says $version"

for extension in zip bcmath pdo_mysql 'Zend OPcache'; do
  # shellcheck disable=SC2016 # $argv belongs to PHP, not to the shell.
  inside php -r 'exit(extension_loaded($argv[1]) ? 0 : 1);' -- "$extension" \
    || fail "extension $extension is not loaded"
done
inside php -r 'exit(ini_get("opcache.enable") ? 0 : 1);' || fail "OPcache is disabled"

composer=$(inside composer --version --no-ansi 2>/dev/null) || fail "composer does not run"
[[ $composer == *"Composer version 2."* ]] || fail "composer is not version 2: $composer"

inside git --version >/dev/null || fail "git does not run"
inside unzip -v >/dev/null || fail "unzip does not run"
inside curl --version >/dev/null || fail "curl does not run"

case $variant in
  apache)
    modules=$(inside apache2ctl -M 2>/dev/null) || fail "cannot list Apache modules"
    for module in rewrite expires headers; do
      [[ $modules == *" ${module}_module "* ]] || fail "Apache module $module is not enabled"
    done

    inside sh -c 'echo "<?php echo 6 * 7;" > /var/www/html/smoke-test.php'
    body=$(inside curl --silent --show-error --fail --retry 10 --retry-delay 1 \
      --retry-connrefused http://localhost/smoke-test.php) || fail "Apache does not serve the PHP page"
    [ "$body" = 42 ] || fail "PHP page was not executed, got: $body"
    ;;
  fpm)
    inside php-fpm --test >/dev/null 2>&1 || fail "php-fpm configuration is not valid"
    ;;
esac

echo "PASS $image"
