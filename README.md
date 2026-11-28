# rsiot-lab7-gitops

Working repository for lab 7. `app/` holds the SmartHome service, `infra/` holds the manifests read by Argo CD, and `.github/workflows/ci.yml` builds the image, publishes it to GHCR and bumps the tag in `infra/deployment.yaml`.
