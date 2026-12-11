# Book API

## What it does

A small REST API for a collection of Kazakh books. Enter a book's title and it tells you the author and the year the book was published. It can also list all books and find a book by its ID.

## Features

The API provides the following endpoints:

* `GET /` — returns a welcome message
* `GET /healthz` — checks whether the service is running
* `GET /books` — returns a list of all books
* `GET /books/<id>` — returns information about one book
* `GET /books?title=<name>` — returns the author and publication year of a book by its title
* `GET /metrics` — Prometheus metrics (request counts and durations)

Example:

```bash
curl -G http://localhost:8080/books --data-urlencode "title=Абай жолы"
```

```text
This book is "Абай жолы" and its author is Мұхтар Әуезов. The book was published in 1942
```

The title search ignores upper and lower case. An unknown title returns `404`.

## Requirements

* Python 3
* Packages from `requirements.txt` (Flask, prometheus-client, pytest)

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

## Running the application

Run:

```bash
./scripts/run.sh
```

The default port is `8080`.

A different port can be specified using the `PORT` environment variable:

```bash
PORT=5000 ./scripts/run.sh
```

## Testing

Run:

```bash
./scripts/test.sh
```

The tests use Flask's test client, so no server needs to be running. They check every endpoint, including the title search and `/metrics`.

## Docker

```bash
docker build -t book-api .
docker run -p 8080:8080 book-api
```

## CI/CD

GitHub Actions (`.github/workflows/ci.yml`) runs the tests on every push and pull request.
On a push to `main`, it builds the image, smoke-tests `/healthz`, scans it with Trivy, and
publishes it to `ghcr.io/zhunus-a/book-api`, tagged with the full commit SHA.

## Kubernetes

`k8s/` holds the Deployment (2 replicas, probes on `/healthz`), the Service (port 80)
and the ConfigMap. The Deployment reads `API_KEY` from a Secret named `app-secret`:

```bash
kubectl create secret generic app-secret --from-literal=API_KEY=<value>
kubectl apply -f k8s/
```

## GitOps with Argo CD

`argocd/application.yaml` makes Argo CD deploy `k8s/` from the `main` branch,
with automatic sync, prune and self-heal.

## Rollback

Argo CD deploys from the `k8s/` folder on the `main` branch.
Find the commit that changed the image and revert it.

```bash
git switch main
git pull --ff-only
git log --oneline -- k8s/deployment.yaml
git revert -m 1 <merge-commit>
git push origin main
```

For a squash merge, use `git revert <squash-commit>`. Argo CD picks up
the revert on its next refresh and deploys the previous image.

## Infrastructure as code

`infra/` runs the image as a Docker container with Terraform:

```bash
cd infra
terraform init
terraform apply
```

`ansible/` prepares a machine for the service. Run it twice; the second run reports `changed=0`:

```bash
ansible-playbook -i ansible/inventory.ini ansible/site.yml
```

## Monitoring

The app serves Prometheus metrics on `/metrics` and logs one JSON line per request.
Start the app, Prometheus and Grafana locally:

```bash
docker compose -f monitoring/compose.yaml up -d --build
```

* App: http://localhost:8080/metrics
* Prometheus: http://localhost:9090
* Grafana: http://localhost:3000 (dashboard from `dashboards/book-api-red.json`)

Add `--profile logs` to also start Loki and Alloy for logs.
