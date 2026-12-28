# Docker PHP Image

[![Images](https://github.com/jrobinsonc/docker-php-image/actions/workflows/images.yml/badge.svg?branch=master)](https://github.com/jrobinsonc/docker-php-image/actions/workflows/images.yml)

A general-purpose PHP image, built on the [official PHP images](https://hub.docker.com/_/php) (the upstream images), that adds what nearly every PHP application needs.
<https://hub.docker.com/r/jrobinsonc/php>

Framework-specific child images are built on top of it, each in its own repo:

* [Drupal](https://github.com/jrobinsonc/docker-drupal-image)
* [Laravel](https://github.com/jrobinsonc/docker-laravel-image)
* [WordPress](https://github.com/jrobinsonc/docker-wordpress-image)

## Tags

Every tag is `jrobinsonc/php:<tag>`. The tags in this table are built for `amd64` and `arm64`.

| PHP | Debian `apache` | Debian `fpm` | Debian `cli` | Alpine `fpm` | Alpine `cli` |
|---|---|---|---|---|---|
| 8.6 | `8.6-apache` | `8.6-fpm` | `8.6-cli` | `8.6-fpm-alpine` | `8.6-cli-alpine` |
| 8.5 | `8.5-apache` | `8.5-fpm` | `8.5-cli` | `8.5-fpm-alpine` | `8.5-cli-alpine` |
| 8.4 | `8.4-apache` | `8.4-fpm` | `8.4-cli` | `8.4-fpm-alpine` | `8.4-cli-alpine` |
| 8.3 | `8.3-apache` | `8.3-fpm` | `8.3-cli` | `8.3-fpm-alpine` | `8.3-cli-alpine` |

Tags are rolling: they are rebuilt every week, and only replaced if the new image passes its smoke test on both architectures. There is no `latest` tag and there are no patch-level tags.

### Supported versions

A PHP minor version is supported while the PHP project still fixes it, including security-only fixes. After that it is dropped: its tags are frozen and never rebuilt. See [PHP's supported versions](https://www.php.net/supported-versions.php).

### Frozen tags

These are still available on Docker Hub, but they are unsupported, never rebuilt and `amd64` only:

* `7.2-apache`
* `7.3-apache`
* `7.4-apache`
* `8.0-apache`

## Includes

* PHP extensions: `zip`, `bcmath` and `pdo_mysql`, besides those of the upstream image (OPcache among them)
* Tools: Composer 2, `git`, `unzip` and `curl`
* `apache` variant: the `rewrite`, `expires` and `headers` modules are enabled (`ssl` is not)

Everything else is as upstream: no `php.ini` is chosen, the default user is the same and there is no Xdebug. Install any other extension in your own image; [why the base image is lean](docs/adr/0001-lean-base-image.md).

## How to use

```shell
docker run \
  -p 8080:80 \
  -v "$(pwd):/var/www/html" \
  jrobinsonc/php:8.5-apache
```

### More help

* [How to install more PHP extensions](https://github.com/docker-library/docs/blob/master/php/README.md#how-to-install-more-php-extensions)
* [Choosing a `php.ini`](https://github.com/docker-library/docs/blob/master/php/README.md#configuration)
* [Running as an arbitrary user](https://github.com/docker-library/docs/blob/master/php/README.md#running-as-an-arbitrary-user)

## Development

The images and the list of supported versions are defined in [`docker-bake.hcl`](docker-bake.hcl).

```shell
# Build every image for your own architecture
docker buildx bake --set '*.platform=linux/arm64' --load   # or linux/amd64

# Test one image
test/smoke-test.sh jrobinsonc/php:8.5-apache

# Test the version check
python3 -m unittest discover -s test
```

## License

[MIT](LICENSE)
