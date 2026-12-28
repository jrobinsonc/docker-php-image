# Keep the base image lean

Base images are extended by the Drupal, Laravel and WordPress child images, and anything added here is inherited by all of them. A PHP extension belongs in the base only if at least two of the three child images need it and it adds no extra system libraries. Everything else is installed by the child image that needs it.

`zip` is the one exception: it needs libzip, but it was already part of the base and Composer benefits from it.

## Considered Options

- **Include `gd`**: Drupal and WordPress both need it, but it brings in several image libraries that other applications would carry for nothing.
- **Include `imagick`**: the README used to promise it, but no image ever installed it. It has heavy dependencies, and third-party extensions can lag behind new PHP releases, which would delay base images for those versions.

## Consequences

- Child images repeat some work, such as installing `gd`.
- Removing an extension from the base breaks child images that rely on it, so additions should be treated as permanent for a given PHP version.
