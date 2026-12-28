# Every base image published by this repo.
# PHP_VERSIONS is the only list of supported versions: CI reads it from here.

variable "IMAGE" {
  default = "jrobinsonc/php"
}

variable "PHP_VERSIONS" {
  default = ["8.3", "8.4", "8.5", "8.6"]
}

group "default" {
  targets = ["debian", "alpine"]
}

target "base" {
  platforms = ["linux/amd64", "linux/arm64"]
}

target "debian" {
  name     = "php-${replace(version, ".", "-")}-${variant}"
  inherits = ["base"]
  matrix = {
    version = PHP_VERSIONS
    variant = ["apache", "fpm", "cli"]
  }
  dockerfile = "Dockerfile.debian"
  args = {
    PHP_VERSION = version
    PHP_VARIANT = variant
  }
  tags = ["${IMAGE}:${version}-${variant}"]
}

target "alpine" {
  name     = "php-${replace(version, ".", "-")}-${variant}-alpine"
  inherits = ["base"]
  matrix = {
    version = PHP_VERSIONS
    variant = ["fpm", "cli"]
  }
  dockerfile = "Dockerfile.alpine"
  args = {
    PHP_VERSION = version
    PHP_VARIANT = variant
  }
  tags = ["${IMAGE}:${version}-${variant}-alpine"]
}
