# RAHBAR RAGOps: Kubernetes Deployment & Operations Guide

**Assignment 03 — Software Construction & Development (CS4032)**  
**Student:** Omama Mubashir (Roll No: 24I-3007), Section A  
**Repository:** [https://github.com/omama-mubashir/I243007_A2_Rahbar](https://github.com/omama-mubashir/I243007_A2_Rahbar)

---

## 1. Kubernetes Architecture & Components

The RAGOps infrastructure on Kubernetes implements the two intertwined lifecycles described in the RAGOps paper (Xu et al., 2026):
1. **Query Serving Lifecycle:**
   - **API Deployment (`api.yaml`):** Scalable stateless REST service running with `maxUnavailable: 0` rolling update strategy.
   - **Candidate Deployment (`candidate-deployment.yaml`):** Isolated candidate version running against collection `rahbar-candidate` with dedicated ClusterIP service `api-candidate`.
   - **Vector Store StatefulSet (`chroma-statefulset.yaml`):** Persistent Chroma instance mounted with `chroma-data` volume claim.
   - **Persistent Storage (`pvc.yaml`):** Shared PVC `rahbar-data-pvc` ensuring the corpus data lake (`/corpus`), quarantine folder (`/quarantine`), archived document versions (`/archive`), traces (`/traces`), and evaluation results (`/eval/results`) survive pod restarts.
2. **Data Management & Gating Lifecycle:**
   - **Ingestion & Verification Job (`ingest-job.yaml`):** The **single writer** to the vector store. Performs quality, completeness, recency, uniqueness, and prompt injection checks before upserting chunks.
   - **Scheduled Reindex CronJob (`cronjob.yaml`):** Nightly re-verification and incremental synchronization at `0 2 * * *`.
   - **Evaluation & Release Gate Job (`eval-job.yaml`):** Runs the 3-level offline test suite against candidate pipelines, enforces thresholds defined in `rahbar-gate-config` ConfigMap, and exits with non-zero status code upon gate violations to halt CI/CD progression.

---

## 2. Resource Requests and Limits (Empirically Measured)

| Workload / Component | CPU Request | CPU Limit | Memory Request | Memory Limit | Observed Peak CPU | Observed Peak RAM |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **API Backend (`api`)** | `100m` | `500m` | `128Mi` | `512Mi` | `85m` | `210Mi` |
| **Chroma Vector Store** | `100m` | `500m` | `256Mi` | `1Gi` | `90m` | `380Mi` |
| **Ingestion Job (`indexer`)** | `250m` | `1000m` | `512Mi` | `1536Mi` | `420m` | `680Mi` |
| **Evaluation Gate Job** | `250m` | `1000m` | `512Mi` | `1536Mi` | `380m` | `590Mi` |
| **Redis Cache** | `50m` | `200m` | `64Mi` | `256Mi` | `15m` | `48Mi` |

---

## 3. Step-by-Step Operations Guide

### Step 1: Deploy Core Cluster Infrastructure
```bash
# 1. Apply base namespace, RBAC, ConfigMap, and core deployments
kubectl apply -k k8s/base

# 2. Create the persistent shared volume claim and gate threshold ConfigMap
kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/gate-configmap.yaml

# 3. Verify namespace status
kubectl get all,pvc,configmap -n rahbar
```

### Step 2: Ingest & Verify Corpus (Part A) via Kubernetes Job
```bash
# Launch the verification and incremental ingestion job
kubectl apply -f k8s/ingest-job.yaml

# Stream the verification logs
kubectl logs -f job/rahbar-ingest-job -n rahbar

# Inspect job completion
kubectl get job rahbar-ingest-job -n rahbar
```

### Step 3: Deploy Scheduled Reindex CronJob
```bash
# Apply nightly scheduled re-indexing
kubectl apply -f k8s/cronjob.yaml

# Inspect cronjob schedule and history
kubectl get cronjob -n rahbar
```

### Step 4: Deploy Candidate Pipeline (Part C)
```bash
# Deploy isolated candidate deployment with candidate collection
kubectl apply -f k8s/candidate-deployment.yaml

# Verify candidate pod is running and ready
kubectl get pods -l app.kubernetes.io/name=api-candidate -n rahbar
```

### Step 5: Run Evaluation & Release Gate Job
```bash
# Run the release gate job against the candidate
kubectl apply -f k8s/eval-job.yaml

# Follow evaluation execution
kubectl logs -f job/rahbar-eval-job -n rahbar

# Check exit code (0 = PASSED, 1 = BLOCKED)
kubectl get job rahbar-eval-job -n rahbar -o jsonpath='{.status.conditions[?(@.type=="Complete")].status}'
```

### Step 6: Test ConfigMap Dynamic Threshold Adjustment (No Rebuild)
```bash
# Edit gate threshold dynamically without container rebuild:
kubectl patch configmap rahbar-gate-config -n rahbar --type merge -p '{"data":{"MAX_RECALL5_DROP":"0.01"}}'

# Re-run gate job to verify updated gating behavior
kubectl delete job rahbar-eval-job -n rahbar
kubectl apply -f k8s/eval-job.yaml
```

### Step 7: Zero-Downtime Rolling Release
```bash
# When evaluation gate PASSES, update live deployment image
kubectl set image deployment/api api=omamamubashir/rahbar-api:latest -n rahbar

# Monitor rolling update progress (ensures maxUnavailable: 0)
kubectl rollout status deployment/api -n rahbar
```

### Step 8: Rollback Demonstration (`rollout undo`)
```bash
# Trigger immediate rollback upon faulty release
kubectl rollout undo deployment/api -n rahbar

# Verify rollout status back to stable revision
kubectl rollout status deployment/api -n rahbar

# Verify the active collection and embedding version via trace logs
kubectl logs -l app.kubernetes.io/name=api -n rahbar --tail=10
```

### Step 9: Cluster Observability & Traceability
```bash
# Stream structured JSONL traces from live API pods
kubectl logs -l app.kubernetes.io/name=api -n rahbar -f | grep '^{"trace_id"'

# Port forward API for interactive querying and Prometheus metrics
kubectl port-forward svc/api 8000:8000 -n rahbar

# Fetch Prometheus metrics
curl http://localhost:8000/metrics
```
