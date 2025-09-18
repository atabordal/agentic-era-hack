### Firebase Firestore Deployment Blueprint for `customers/`

This blueprint provisions Firestore in Google Cloud, deploys security rules and indexes, and seeds the database with the JSON files under `backend/capital_agent/customers`.

Use the included PowerShell and Bash scripts for Windows and Linux/macOS.

---

#### Prerequisites
- Google Cloud project with billing enabled and a user/service account that has Owner (or equivalent) permissions
- Service account key JSON at `backend/credentials/service-key.json` (present in this repo)
- CLIs installed:
  - `gcloud` (`Google Cloud SDK`), authenticated to your project
  - `node` and `npm` (for Firebase CLI)
  - `firebase-tools` (`npm i -g firebase-tools`)
  - `python` 3.10+ (for the seeding script)

---

#### Data model
- Collection: `customers`
- Document ID: value of the `customer_id` field from each JSON file
- Document body: full JSON content plus metadata fields:
  - `source_file`: original filename
  - `ingested_at`: UTC timestamp (ISO-8601)

Security rules default to:
- Read: allowed for authenticated users only
- Write: denied from clients (expect server-side writes)

Adjust rules as needed in `firestore.rules`.

---

#### Quickstart (Windows PowerShell)
```powershell
cd infra/firebase

# 1) One-time project setup (enables APIs, adds Firebase, creates Firestore DB if missing)
./scripts/setup.ps1 -ProjectId "<your-gcp-project-id>" -Region "us-central1" -CredentialsPath "../../backend/credentials/service-key.json"

# 2) Deploy Firestore rules and indexes
./scripts/deploy.ps1 -ProjectId "<your-gcp-project-id>"

# 3) Seed Firestore with customers data
./scripts/seed.ps1 -ProjectId "<your-gcp-project-id>" -CredentialsPath "../../backend/credentials/service-key.json"
```

#### Quickstart (Linux/macOS)
```bash
cd infra/firebase

# 1) One-time project setup
chmod +x scripts/*.sh
./scripts/setup.sh -p "<your-gcp-project-id>" -r "us-central1" -c "../../backend/credentials/service-key.json"

# 2) Deploy Firestore rules and indexes
./scripts/deploy.sh -p "<your-gcp-project-id>"

# 3) Seed Firestore with customers data
./scripts/seed.sh -p "<your-gcp-project-id>" -c "../../backend/credentials/service-key.json"
```

---

#### What the setup does
- Authenticates with the service account (or uses your active `gcloud` session)
- Enables required APIs: `firestore.googleapis.com`, `firebaserules.googleapis.com`, `firebase.googleapis.com`
- Converts your GCP project to a Firebase project (non-interactive): `firebase projects:addfirebase <project>`
- Creates the default Firestore database in the selected region if it does not exist
- Writes `.firebaserc` to bind this directory to your project

---

#### Files
- `firebase.json`: Firebase configuration (rules and indexes)
- `firestore.rules`: Security rules (default: read for authenticated users, write denied)
- `firestore.indexes.json`: Composite/TTL indexes (empty by default)
- `scripts/setup.(ps1|sh)`: Project setup (enable APIs, add Firebase, create Firestore DB, write `.firebaserc`)
- `scripts/deploy.(ps1|sh)`: Deploy rules and indexes
- `scripts/seed.py`: Ingests JSON files into `customers` collection
- `scripts/seed.(ps1|sh)`: Creates venv, installs requirements, runs `seed.py`
- `requirements.txt`: Python dependencies for seeding

---

#### Troubleshooting
- If `firebase` prompts for interactive login, ensure `firebase-tools` is installed and you are logged in (`firebase login`) or run scripts with a terminal that can open a browser. For CI, use a Firebase CI token, or rely on `gcloud auth` + service account for seeding and `firebase projects:addfirebase` beforehand.
- If Firestore creation fails with "already exists", it is safe to ignore.
- Ensure your service account has sufficient roles (e.g., `Owner` or `Firestore Admin`, `Service Usage Admin`).

---

#### Clean up
To remove the data loaded by the seeder:
```bash
gcloud firestore documents delete --project <your-gcp-project-id> --collection-ids=customers --quiet
```


