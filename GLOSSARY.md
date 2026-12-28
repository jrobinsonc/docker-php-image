# Docker PHP Image

A general-purpose PHP image, built on the official PHP images, that framework-specific images extend.

## Language

**Upstream image**:
The official PHP image that a base image is built from.
_Avoid_: Original image, parent image

**Base image**:
An image published by this repo, holding only what nearly every PHP application needs.
_Avoid_: PHP image, core image

**Child image**:
A framework-specific image (Drupal, Laravel or WordPress) built from a base image and maintained in its own repo.
_Avoid_: Downstream image, flavor

**Variant**:
The way a base image runs PHP: `apache`, `fpm` or `cli`.
_Avoid_: Flavor, type

**OS family**:
The Linux distribution a base image is built on: Debian or Alpine. Alpine has no `apache` variant.
_Avoid_: Variant, distro

**Supported version**:
A PHP minor version that still receives fixes from the PHP project, including security-only fixes.
_Avoid_: Active version, current version

**Frozen tag**:
A published tag for a PHP version that is no longer supported. It stays available but is never rebuilt.
_Avoid_: Deprecated tag, legacy tag
